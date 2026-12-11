"""Recompose a frame from archived cels, compare to the lossless cache, show stack."""
import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw
from studio import sheet


def replay(work, n):
    work = work.resolve()
    data = json.loads((work / "exposure.json").read_text(encoding="utf-8"))
    if not 0 <= n < len(data["frames"]):
        raise ValueError("Frame outside timeline")
    row = data["frames"][n]
    if "png" not in row:
        raise ValueError("Render with --cels first")
    size = tuple(data["size"])
    canvas = tuple(d * data["aa"] for d in size)
    dst = Image.new("RGBA", canvas)
    bg = Image.new("RGBA", canvas, "#54647e")
    brush = ImageDraw.Draw(bg)
    step = max(4, min(canvas)//14)
    for y in range(0,canvas[1],step):
        for x in range(step*((y//step)%2),canvas[0],2*step):
            brush.rectangle((x,y,x+step-1,y+step-1), fill="#687794")
    panels = []
    for key in row["layers"]:
        path = (work / row["png"][key]).resolve()
        if path.parent != work / "cels":
            raise ValueError("Unexpected cel path")
        with Image.open(path) as im:
            if im.size != canvas or im.mode != "RGBA":
                raise ValueError(f"Bad cel: {key}")
            digest = hashlib.sha256(im.tobytes()).hexdigest()[:24]
            if not path.stem.endswith("-"+digest):
                raise ValueError(f"Changed cel: {key}")
            dst.alpha_composite(im)
            card = Image.alpha_composite(bg,im).convert("RGB")
            card.thumbnail((440,440))
            panels.append((key,card))
    frame = dst.convert("RGB").resize(size,Image.Resampling.LANCZOS)
    with Image.open(work / "cache" / f"{n:06}.png") as cached:
        if cached.size != size or ImageChops.difference(frame,cached).getbbox():
            raise ValueError("Layer reconstruction differs from lossless frame")
    out = work/"qa"/f"layers-{n}.jpg"
    sheet(panels+[(f"{row['shot']} / {n}",frame)], out, cols=3)
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("frame",type=int)
    cli.add_argument("--out",type=Path,default=Path("build"))
    a = cli.parse_args()
    print(replay(a.out,a.frame))
