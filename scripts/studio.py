"""Offline cartoon builder. Run 'python scripts/studio.py --help'."""
import argparse
import hashlib
import importlib.util
import json
import re
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw
from stage import Stage, Sound

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "assets" / "short.py"


def load(path):
    sys.path.insert(0, str(path.parent))
    spec = importlib.util.spec_from_file_location("scene", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def shots(m):
    end = 0
    names = set()
    for name, first, last in m.SHOTS:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", name) or name in names:
            raise ValueError(f"Bad or repeated shot name: {name}")
        if first != end or last <= first or not isinstance(last, int):
            raise ValueError(f"Gap/overlap: {name} [{first},{last}), expected {end}")
        names.add(name)
        end = last
    if end <= 0 or not isinstance(m.FPS, int) or m.FPS < 1:
        raise ValueError("Check duration and FPS")
    return end


def sheet(items, path, cols=4):
    items = list(items)
    w = 300 if items[0][1].width >= items[0][1].height else 162
    h = round(w * items[0][1].height / items[0][1].width)
    cols = min(cols, len(items))
    dst = Image.new("RGB", ((w+6)*cols, (h+24)*((len(items)+cols-1)//cols)), "#101c2a")
    pen = ImageDraw.Draw(dst)
    for i, (n, img) in enumerate(items):
        x,y = (i%cols)*(w+6)+3, (i//cols)*(h+24)
        dst.paste(img.resize((w,h), Image.Resampling.LANCZOS), (x,y))
        pen.text((x+4,y+h+3), str(n), fill="#f3c374")
    dst.save(path, quality=94)


def render(m, opt, work, total):
    size = m.VERTICAL if opt.portrait else m.SIZE
    if any(v < 2 or v%2 for v in size):
        raise ValueError("Use positive even dimensions")
    if opt.shot and opt.shot not in {s[0] for s in m.SHOTS}:
        raise ValueError("Unknown shot")
    cache = work / "cache"
    cache.mkdir(exist_ok=True)
    (work / "qa").mkdir(exist_ok=True)
    if opt.cels:
        (work / "cels").mkdir(exist_ok=True)
    timeline = []
    cuts = {}
    cards = []
    for name,first,last in m.SHOTS:
        meta = cache / (name+".json")
        signature = [name,first,last,m.FPS,*size,opt.aa,opt.cels,opt.portrait]
        if opt.shot and name != opt.shot:
            if not meta.exists():
                raise ValueError("Render the full project first")
            saved = json.loads(meta.read_text(encoding="utf-8"))
            if saved["signature"] != signature:
                raise ValueError("Shot layout changed. Render all shots.")
            timeline.extend(saved["rows"])
            continue
        meta.unlink(missing_ok=True)
        print(f"{name} [{first}, {last})", flush=True)
        rows = []
        for n in range(first,last):
            st = Stage(size, n, name, opt.aa)
            m.draw(st, opt.portrait)
            img = st.resolve()
            img.save(cache / f"{n:06}.png", compress_level=1)
            row = dict(frame=n, shot=name, layers=list(st.layers), parts=st.parts, checks=st.checks)
            if opt.cels:
                row["png"] = {}
                for key,layer in st.layers.items():
                    digest = hashlib.sha256(layer.tobytes()).hexdigest()[:24]
                    p = work / "cels" / f"{st.canvas[0]}x{st.canvas[1]}-{digest}.png"
                    if not p.exists():
                        tmp = p.with_suffix(".tmp.png")
                        layer.save(tmp, compress_level=1)
                        tmp.replace(p)
                    row["png"][key] = p.relative_to(work).as_posix()
            rows.append(row)
        meta.write_text(json.dumps(dict(signature=signature, rows=rows)), encoding="utf-8")
        timeline.extend(rows)
    if [r["frame"] for r in timeline] != list(range(total)):
        raise ValueError("Exposure sheet is incomplete")
    for name,a,b in m.SHOTS:
        cuts[name] = [a,b]
        for n in sorted({a,(a+b)//2,b-1}):
            with Image.open(cache / f"{n:06}.png") as im:
                cards.append((f"{name} / {n}",im.copy()))
    sheet(cards, work / "qa" / "board.jpg", 3)
    data = dict(size=size, aa=opt.aa, fps=m.FPS, shots=cuts, frames=timeline)
    (work/"exposure.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    sound = Sound(m.FPS, total)
    m.sound(sound)
    sound.save(work/"mix.wav")
    events = list(getattr(m,"EVENTS",[]))
    for n in events:
        if not 0 <= n < total:
            raise ValueError(f"Event {n} outside timeline")
    return events


def probe(file):
    return json.loads(sp.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(file)]))["streams"]


def validate(file, total, fps, size, subtitles=False):
    from fractions import Fraction
    streams = probe(file)
    v = next(s for s in streams if s["codec_type"] == "video")
    a = next(s for s in streams if s["codec_type"] == "audio")
    if (int(v["nb_frames"]) != total or Fraction(v["avg_frame_rate"]) != fps or
        [v["width"],v["height"]] != list(size) or v["pix_fmt"] != "yuv420p" or
        abs(float(a["duration"])-total/fps) > max(.05,1/fps)):
        raise ValueError("Unexpected frame count, size, format or audio duration")
    if subtitles and not any(s["codec_type"]=="subtitle" for s in streams):
        raise ValueError("Subtitle track missing")
    sp.run(["ffmpeg","-v","error","-xerror","-i",str(file),"-map","0:v","-map","0:a","-f","null","-"],check=True)
    return dict(frames=total,fps=fps,size=size,seconds=total/fps,audio=a["codec_name"])


def strip(file, event, out, length=12):
    v = next(s for s in probe(file) if s["codec_type"] == "video")
    total = int(v["nb_frames"])
    if not 0 <= event < total:
        raise ValueError(f"Frame {event} outside video")
    start = max(0,min(total-length,event-length//2))
    stop = min(total,start+length)
    with tempfile.TemporaryDirectory() as temp:
        sp.run(["ffmpeg","-v","error","-i",str(file),"-vf",
                f"trim=start_frame={start}:end_frame={stop},setpts=PTS-STARTPTS",
                "-start_number",str(start),str(Path(temp)/"%06d.png")],check=True)
        samples = []
        for n in range(start,stop):
            with Image.open(Path(temp)/f"{n:06d}.png") as im:
                samples.append((n, im.copy()))
        sheet(samples, out)


def encode(work, total, fps, size, events, subs=None):
    cmd = ["ffmpeg","-v","error","-y","-framerate",str(fps),"-start_number","0",
           "-i",str(work/"cache"/"%06d.png"),"-i",str(work/"mix.wav")]
    if subs:
        cmd += ["-i",str(subs)]
    cmd += ["-map","0:v","-map","1:a"]
    if subs:
        cmd += ["-map","2:s","-c:s","mov_text","-disposition:s","0"]
    dest = work/"check.mp4"
    cmd += ["-t",str(total/fps),"-c:v","libx264","-preset","veryfast","-crf","16",
            "-pix_fmt","yuv420p","-c:a","aac","-b:a","160k","-movflags","+faststart",str(dest)]
    sp.run(cmd, check=True)
    report = validate(dest,total,fps,size,subs is not None)
    for n in events:
        strip(dest,n,work/"qa"/f"event-{n:06d}.jpg")
    result = sp.run(["ffmpeg","-hide_banner","-nostats","-i",str(dest),"-vn","-af",
                     "ebur128=peak=true:framelog=verbose","-f","null","-"],capture_output=True,check=True)
    report["levels"] = result.stderr.decode(errors="replace").split("Summary:")[-1].split("[out#")[0].strip()
    report["review"] = "Automatic checks only. Inspect the event strips and play the film with sound."
    (work/"qa"/"report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    dest.replace(work/"film.mp4")
    print(work/"film.mp4")


def main():
    parser = argparse.ArgumentParser(description="Build a film locally from a trusted Python scene.")
    parser.add_argument("scene", nargs="?", type=Path, default=DEMO)
    parser.add_argument("--out",type=Path, default=Path("build"))
    parser.add_argument("--shot",help="Repaint one shot and reuse the other frames in this build")
    parser.add_argument("--portrait",action="store_true")
    parser.add_argument("--aa",type=int,choices=(1,2,3),default=2)
    parser.add_argument("--cels",action="store_true")
    parser.add_argument("--subs",type=Path)
    parser.add_argument("--init",type=Path,help="Copy the working scene to a new Python file and exit")
    parser.add_argument("--still",type=int,help="Draw a single frame from the scene")
    parser.add_argument("--strip",type=int,help="Inspect a frame of an existing film.mp4")
    args = parser.parse_args()
    if args.init:
        args.init.parent.mkdir(parents=True,exist_ok=True)
        with args.init.open("xb") as dst:
            dst.write(DEMO.read_bytes())
        return
    for program in ("ffmpeg","ffprobe"):
        if not shutil.which(program):
            parser.error(f"{program} missing from PATH")
    work = args.out.resolve()
    if args.strip is not None:
        strip(work/"film.mp4",args.strip,work/f"strip-{args.strip}.jpg")
        return
    m = load(args.scene.resolve())
    total = shots(m)
    work.mkdir(parents=True, exist_ok=True)
    if args.still is not None:
        n = args.still
        if not 0 <= n < total:
            parser.error("Frame outside timeline")
        shot = next(k for k,a,b in m.SHOTS if a <= n < b)
        st = Stage(m.VERTICAL if args.portrait else m.SIZE,n,shot,args.aa)
        m.draw(st,args.portrait)
        st.resolve().save(work/f"still-{n}.png")
        return
    events = render(m,args,work,total)
    encode(work,total,m.FPS,m.VERTICAL if args.portrait else m.SIZE,events,args.subs)


if __name__ == "__main__":
    main()
