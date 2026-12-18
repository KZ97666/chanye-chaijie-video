"""Re-encode from Blender frames or remux the nine locked shots, without TTS."""

import argparse, subprocess as sp, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from timeline import N, starts
from common import digest, read, require


def encode(folder, start, end, target):
    from overlay import composite

    cmd = [
        "ffmpeg",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1080x1920",
        "-r",
        "24",
        "-i",
        "-",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "3",
        "-crf",
        "15",
        "-g",
        "48",
        str(target),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as enc:
        for i in range(start, end):
            enc.stdin.write(composite(i, folder / f"{i:05}.png").tobytes())
        enc.stdin.close()
        if enc.wait():
            raise RuntimeError("video encoder failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--shots", type=Path)
    src.add_argument("--frames", type=Path)
    args = parser.parse_args()
    if args.shots:
        pin = read(Path(__file__).with_name("lock.json"))["shots"]
        for a in starts:
            name = f"shot{a}.mp4"
            require(digest(args.shots / name) == pin[name], f"镜头与定稿不同 {name}")
    inputs = ["head.mp4"]
    for a, b in zip(starts, starts[1:] + [N]):
        file = Path(f"shot{a}.mp4")
        if args.frames:
            encode(args.frames, a, b, file)
        else:
            file.symlink_to((args.shots / file).resolve(strict=True))
        inputs.append(file.name)
    with open("inputs.txt", "x") as out:
        for f in inputs:
            out.write(f"file '{f}'\n")
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-n",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            "inputs.txt",
            "-i",
            "mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-af",
            "volume=2.15dB,alimiter=limit=0.8:attack=5:release=70:level=false:latency=true",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-ar",
            "48000",
            "-movflags",
            "+faststart",
            "-metadata",
            "title=指标老掌柜 01｜红K线怎么还跌了2.36%？",
            "final.mp4",
        ],
        check=True,
    )


if __name__ == "__main__":
    main()
