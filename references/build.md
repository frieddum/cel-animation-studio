# Build a film on your computer

The skill includes two standalone examples. `assets/short.py` stages five shots, including a grip and a prop disappearing from view. `assets/press.py` shows how to pose a human arm by setting the fingertip position. Scene code runs with your user account's permissions. Review downloaded scenes before running them. Keep working files outside the installed skill folder.

## Set up the environment

From the root of the downloaded folder, run `python --version`, `ffmpeg -version`, and `ffprobe -version`. On Windows you can use `py -3`. On macOS and Linux you can use `python3`. You'll need Python 3.10 or later and an FFmpeg build with libx264, AAC, and the ebur128 filter. Both `ffmpeg` and `ffprobe` must work in the current shell. Installing the Python packages won't install these programs.

### Windows PowerShell

Use the virtual environment directly to keep your current execution policy.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/studio.py --out build/demo --aa 1
```

### macOS or Linux

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/studio.py --out build/demo --aa 1
```

In the rest of this guide, `python` means the interpreter in that environment. You'll need an internet connection to download dependencies. After that, the demos run locally without APIs, keys, or models. To make a new story, you or your agent write a new scene.

## Build step by step

```sh
python scripts/studio.py --init work/film.py
python scripts/studio.py work/film.py --out build/wide --still 82
python scripts/studio.py work/film.py --out build/wide --cels
python scripts/replay.py 82 --out build/wide
python scripts/studio.py work/film.py --out build/wide --cels --shot drop
python scripts/studio.py --out build/wide --strip 116
python scripts/studio.py work/film.py --out build/tall --portrait
python scripts/studio.py assets/press.py --out build/arm --cels
```

- `--init` makes an editable copy of the owl scene and leaves any existing file intact. To start from the finger study, copy `assets/press.py` separately. When changing the story, update the drawings, action beats, shots, events, checks, and sound together.
- `--still N` checks and draws one frame without building a movie. `--strip N` reads an existing MP4 and produces a strip of up to 12 frames around that point. Frame numbers start at zero. The time in seconds is `N / FPS`.
- `--aa 1` speeds up test renders. By default, the renderer draws at twice the output width and height, then downsamples. Use `--aa 3` for fine lines if you have enough memory. For pixel art, use `--aa 1` and `pixel=True`.
- `--cels` archives the RGBA layers before downsampling. It stores each distinct drawing once. This can take up considerable space. For long episodes, keep a separate build for each scene. `replay.py` checks the hashes, rebuilds a frame, compares every RGB pixel against the original PNG, then saves a visual breakdown of the layers.
- `--shot` redraws one shot after a full build in the same folder with the same settings. It rebuilds the audio and MP4. The engine checks shot ranges and render settings, but it can't detect every dependency between drawings. If you change a shared function, replace artwork, alter the shot count, or adjust the timing, run a full build in a new folder. Always start the final release with a clean build.
- `--subs work/ru.srt` adds a selectable `mov_text` subtitle track. To burn in subtitles, draw them on a separate top layer or make a dedicated export. Give each version its own name. Reserve the `--out` folder for generated files.

## A minimal scene of your own

Save this as `work/hop.py`. Run `python scripts/studio.py work/hop.py --out build/hop --aa 1`. This example uses no artwork from the demos. The ball hits the floor on frame 18. Drawing coordinates are in render-canvas pixels, so the code accounts for `st.aa`.

```python
from PIL import ImageDraw

SIZE, VERTICAL = (640,360), (360,640)
FPS = 24
SHOTS = [("hop",0,36)]
EVENTS = [18]

def draw(st,portrait):
    w,h = st.size
    k = st.aa
    floor = h-55
    st.layer("paper").paste("#f9e3b2",(0,0,*st.canvas))
    d = ImageDraw.Draw(st.layer("ground"))
    d.rectangle((0,floor*k,w*k,h*k),"#195365")
    n = st.n
    t = min(n,18)/18
    gap = 160*(1-t*t)
    if 18 < n < 30:
        u = (n-18)/12
        gap = 4*42*u*(1-u)
    x,y = w//2,floor-gap
    rx,ry = (30,19) if n in (18,30) else (24,24)
    d = ImageDraw.Draw(st.layer("ball",part="ball"))
    d.ellipse(tuple(round(a*k) for a in (x-rx,y-2*ry,x+rx,y)), "#d24336")
    st.order("ground","ball")
    if n in (18,30):
        st.probe((x,floor),"ball","ground")

def sound(s):
    s.tone(18,156,.12,.4)
    s.tone(30,203,.09,.18)
```

## Scene API

- `SHOTS` contains contiguous `[first,last)` intervals with unique names made of ASCII letters, digits, hyphens, and underscores. `FPS` must be a positive integer. Use even dimensions. `EVENTS` lists the global frame numbers that need close inspection. Calling `draw(st, portrait)` for any frame must give the same result whether you seek to it or play through the scene. Use `st.n`, `st.shot`, `st.size`, and fixed random seeds.
- `st.layer(name, part=...)` returns a blank RGBA image the size of `st.canvas`. Registering the same name or part twice in a frame raises an error. Give each segment of an arm its own role. Use the same part ID for all replacement drawings of a given hand. Fill the entire background.
- For external artwork, import `from pathlib import Path` and set `root = Path(__file__).resolve().parent`. For example, use `st.place("hand", root/"grip.png", (324,210), anchor=(18,38), part="R.hand", mask=root/"grip-mask.png")`. Here `xy` is the screen position at final output size. Measure `anchor` from the top left of the original artwork. The mask must match the artwork's dimensions. White keeps the image visible and black hides it. `flip=True` mirrors the artwork and mask together. For full-frame cels at output size, use `registered=True` without shifting or scaling.
- `keys(n,(0,0),(8,1),(14,.8))` from `stage` eases between scalar keyframes. Write a custom curve for physical motion. `outside_diff(base, variant, (l,t,r,b))` compares two aligned PIL images outside the rectangle where changes are allowed.
- `sound(s)` fills a 48 kHz mono track. `s.tone(frame,hz,seconds,gain)` generates a short tone. `s.add(frame,s.read(root/"line.wav"),.8)` decodes and places a line of dialogue. Sounds that extend beyond the film and mixes that clip will raise an error.
- Keep the same workflow in Raea, Canvas, Remotion, or the project's own engine. Find the command the project actually uses. Compare a frame from the middle rendered directly and after a sequential run. Keep layer order fixed for each frame, synchronize all elements to one frame number, and wait for fonts and images to load. The bundled Python renderer accepts Python scenes only.
