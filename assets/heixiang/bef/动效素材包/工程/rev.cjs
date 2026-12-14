const {createCanvas,loadImage,ImageData}=require('@napi-rs/canvas'),ort=require('onnxruntime-node'),fs=require('fs')
const {sin,cos,PI}=Math,rad=PI/180
const Tensor=(a,d)=>new ort.Tensor('float32',Float32Array.from(a),d)
function angles(x){let w=x.map(f=>Math.exp(f-Math.max(...x)));return w.reduce((sum,y,j)=>sum+j*y,0)*3/w.reduce((a,b)=>a+b)-97.5}
function pose(data,ax=0,ay=0,az=0){
 let [a,b,c]=[angles(data.pitch)+ax,angles(data.yaw)+ay,angles(data.roll)+az].map(f=>f*rad)
 let out=[]
 for(let i=0;i<63;i+=3){
 let [x,y,z]=data.kp.slice(i,i+3)
 let yy=y*cos(a)-z*sin(a),zz=y*sin(a)+z*cos(a),xx=x*cos(b)+zz*sin(b)
 let p=[xx*cos(c)-yy*sin(c),xx*sin(c)+yy*cos(c),zz*cos(b)-x*sin(b)]
 for(let j=0;j<3;j++)out.push((p[j]+data.exp[i+j])*data.scale[0]+(j<2?data.t[j]:0))
 }return out
}
async function init(){
 const modelNames=['motion_extractor','appearance_feature_extractor','stitching_retargeting_eye','stitching_retargeting','warping','spade_generator']
 let nets=[]
 for(let m of modelNames)nets.push(await ort.InferenceSession.create('models/'+m+'.onnx',{executionProviders:m==='spade_generator'?['coreml','cpu']:['cpu'],intraOpNumThreads:5,interOpNumThreads:1,graphOptimizationLevel:'all'}))
 const run=async(i,x)=>(await nets[i].run(x))
 return async function actor(file,rect,eye=.26){
 const img=await loadImage(file),[x,y,w]=rect
 const cv=createCanvas(256,256),c=cv.getContext('2d');c.imageSmoothingQuality='high';c.drawImage(img,-x*256/w,-y*256/w,img.width*256/w,img.height*256/w)
 let raw=cv.data(),px=new Float32Array(3*65536)
 for(let i=0;i<px.length;i++)px[i]=raw[(i%65536)*4+(i>>16)]/255
 const input={img:Tensor(px,[1,3,256,256])},data=Object.fromEntries(Object.entries(await run(0,input)).map(([k,v])=>[k,Array.from(v.data)])),feat=(await run(1,input)).output
 const source=pose(data)
 console.log(file,data.scale,data.t,[data.pitch,data.yaw,data.roll].map(angles))
 let closed=(await run(2,{input:Tensor([...source,eye,eye,0],[1,66])})).output.data
 return async function frame(a,b,d,blink){
 let p=pose(data,a,b,d).map((y,j)=>y+closed[j]*blink)
 const adjust=(await run(3,{input:Tensor([...source,...p],[1,126])})).output.data
 p=p.map((f,j)=>f+adjust[j]+(j%3===2?0:adjust[63+j%3]))
 const latent=await run(4,{feature_3d:feat,kp_source:Tensor(p,[1,21,3]),kp_driving:Tensor(source,[1,21,3])})
 let tt=Date.now();const rgb=(await run(5,{input:latent['879']})).output.data
 console.log('spade',Date.now()-tt);let bytes=new Uint8ClampedArray(512*512*4)
 for(let i=0;i<262144;i++){bytes[4*i]=rgb[i]*255;bytes[4*i+1]=rgb[i+262144]*255;bytes[4*i+2]=rgb[i+524288]*255;bytes[4*i+3]=255}
 let t=createCanvas(512,512);t.getContext('2d').putImageData(new ImageData(bytes,512,512),0,0)
 return t
 }
 }
}
const setup=require('./setup.cjs')
module.exports={init,setup}
