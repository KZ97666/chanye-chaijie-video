"""Analyse rendered pixels, independent of the renderer and file extension."""
import json
import subprocess
import sys

import cv2 as cv
import numpy as np

HZ = 4
cv.setNumThreads(1)


def samples(path):
    # Preserve equal x/y scale for camera fitting. Ignore the subtitle and logo bands.
    command = ["ffmpeg","-nostdin","-v","error","-xerror","-i",path,"-map","0:V:0",
               "-vf",f"fps={HZ},scale=384:384:force_original_aspect_ratio=decrease,"
               "pad=384:384:(ow-iw)/2:(oh-ih)/2,format=gray","-f","rawvideo","-"]
    dims = subprocess.check_output(["ffprobe","-v","error","-select_streams","V:0",
        "-show_entries","stream=width,height","-of","csv=s=x:p=0",path])
    w,h = map(int,dims.decode().strip().split("x")[:2])
    s = 384/max(w,h)
    dx,dy = int(w*s*.46), int(h*s*.35)
    with subprocess.Popen(command,stdout=subprocess.PIPE) as pipe:
        while True:
            buf = pipe.stdout.read(384**2)
            if not buf:
                break
            frame = np.frombuffer(buf,dtype=np.uint8).reshape(384,384)
            yield frame[192-dy:192+dy,192-dx:192+dx]
        if pipe.wait():
            raise RuntimeError("视频解码失败")


def classify(a,b):
    diff = cv.absdiff(a,b)
    if np.mean(diff>9)<.002 and np.mean(diff)<1.0:
        return "still"
    pts = cv.goodFeaturesToTrack(a,240,.009,7)
    if pts is None or len(pts)<12:
        return "unknown"
    nxt,ok,err = cv.calcOpticalFlowPyrLK(a,b,pts,None,winSize=(19,19),maxLevel=3)
    good = (ok.ravel()==1) & (err.ravel()<20)
    if good.sum()<max(12,.60*len(pts)):
        return "change"
    x,y = pts[good,0],nxt[good,0]
    M,_ = cv.estimateAffinePartial2D(x,y,method=cv.RANSAC,ransacReprojThreshold=.9)
    if M is None:
        return "unknown"
    predicted = x @ M[:,:2].T + M[:,2]
    residual = np.linalg.norm(predicted-y,axis=1)
    # Repeated patterns on an otherwise rigid image can mislead a few tracks.
    outliers = (residual>1.05).sum()
    if outliers >= max(4,.12*len(x)):
        return "change"
    # Confirm that the same transform accounts for the image beyond tracked corners.
    valid = cv.warpAffine(np.ones_like(a),M,b.shape[::-1],flags=cv.INTER_NEAREST)>0
    if valid.mean()<.77:
        return "change"
    aligned = cv.warpAffine(a,M,b.shape[::-1])
    error = cv.absdiff(cv.GaussianBlur(aligned,(5,5),0),cv.GaussianBlur(b,(5,5),0))[valid]
    if np.mean(error>14)>.012 or error.mean()>3.0:
        return "change"
    if outliers >= max(3,.04*len(x)) and (error.mean()>.70 or np.mean(error>14)>.006):
        return "change"
    delta = np.median(np.linalg.norm(predicted-x,axis=1))
    return "camera" if delta>.16 else "still"


def layout(frame):
    # A small spatial histogram of edge density. Text and colours are not keys.
    edges = cv.Canny(frame,58,135)
    grid = cv.resize(edges,(12,8),interpolation=cv.INTER_AREA).astype(float)
    return grid.ravel()


def weak_structure(a,b):
    # Compensate for global exposure. Ask how much of the hardware changes
    # position, ignoring most digits, logos and subtitle animation.
    x,y=[f[int(.20*f.shape[0]):int(.96*f.shape[0])] for f in (a,b)]
    def edges(img):
        lo,hi=np.percentile(img,[2,98])
        scaled=cv.convertScaleAbs(np.maximum(img.astype(float)-lo,0),alpha=220/max(24,hi-lo))
        return cv.Canny(cv.GaussianBlur(scaled,(3,3),0),45,100)
    e1,e2=edges(x),edges(y)
    if cv.countNonZero(e1)+cv.countNonZero(e2)<60:
        return True
    kernel=np.ones((3,3),np.uint8)
    moved=sum(cv.countNonZero(cv.bitwise_and(a,cv.bitwise_not(cv.dilate(b,kernel))))
              for a,b in ((e1,e2),(e2,e1)))
    return moved < max(45,.045*(cv.countNonZero(e1)+cv.countNonZero(e2)))


def scan(path, strict=False):
    prev = None
    grids, states, flags = [], [], []
    for n,frame in enumerate(samples(path)):
        grids.append(layout(frame))
        if prev is not None:
            state=classify(prev,frame)
            if strict and state not in ("camera","still") and weak_structure(prev,frame):
                state="light"
            states.append(state)
        prev = frame
    if not grids:
        raise ValueError("视频中没有可分析的帧")
    # Permit one transient outlier inside a suspicious run (e.g. a small label).
    stable = [v in (("camera","still","light") if strict else ("camera","still")) for v in states]
    for i in range(2,len(states)-2):
        if all(stable[i-2:i]+stable[i+1:i+3]) and (states[i]=="unknown" or (strict and states[i]=="change")):
            stable[i] = True
    begin = 0
    for end,value in enumerate(stable+[False]):
        if value:
            continue
        if end-begin>=HZ*(1 if strict else 3):
            camera = states[begin:end].count("camera")
            flags.append(dict(start=begin/HZ,end=end/HZ,
                              reason="整幅平移或缩放" if camera>=3 else
                              ("轮廓几乎未变，查明暗、扫光和局部标字" if "light" in states[begin:end] else "主体近乎静止")))
        begin = end+1
    # Store only a coarse signature, never images or speech.
    signature = []
    for part in np.array_split(np.array(grids),min(48,len(grids))):
        g = part.mean(axis=0)
        signature.append(np.rint(100*g/max(1,np.linalg.norm(g))).astype(int).tolist())
    return dict(seconds=len(grids)/HZ,flags=flags,layout=signature,
                unknown_pairs=states.count("unknown"),pairs=len(states))


if __name__ == "__main__":
    print(json.dumps(scan(sys.argv[1],"--feimao" in sys.argv[2:]),ensure_ascii=False))
