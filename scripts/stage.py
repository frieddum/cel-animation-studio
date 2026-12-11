"""Frame-based 2D stage. Units are pixels in the final shot; y grows down."""
from __future__ import annotations

import math
from pathlib import Path
from functools import lru_cache

from PIL import Image, ImageChops, ImageDraw
import numpy as np


class DrawingError(ValueError):
    pass


def ease(n, a, b):
    if b <= a:
        raise ValueError("empty interval")
    u = min(1., max(0., (n-a)/(b-a)))
    return u*u*(3-2*u)


def keys(n, *points):
    """Eased scalar keyframes [(frame, value), ...]."""
    for (a, v), (b, w) in zip(points, points[1:]):
        if n <= b:
            return v + ease(n, a, b)*(w-v)
    return points[-1][1]


def elbow(shoulder, wrist, upper, lower, side=1):
    """Two-bone IK in world space. Fail rather than silently lengthen the arm."""
    x, y = shoulder
    dx, dy = wrist[0]-x, wrist[1]-y
    dist = math.hypot(dx, dy)
    if not (abs(upper-lower) <= dist <= upper+lower and dist and side in (-1, 1)):
        raise DrawingError("Unreachable wrist. Move torso or change blocking.")
    along = (upper**2-lower**2+dist**2)/(2*dist)
    h = side*math.sqrt(max(0., upper**2-along**2))
    return (x + (along*dx-h*dy)/dist, y + (along*dy+h*dx)/dist)


@lru_cache(maxsize=24)
def _load(path, stamp):
    with Image.open(path) as src:
        src.load()
        return src.convert("RGBA")


class Stage:
    """Registered RGBA cels. Layers are declared back to front, once per frame."""

    def __init__(self, size, n, shot, aa=2):
        self.size, self.n, self.shot = size, n, shot
        self.aa = aa
        self.canvas = tuple(c*aa for c in size)
        self.layers = {}
        self.parts = {}
        self.checks = []
        self.probes = []

    def fail(self, reason):
        raise DrawingError(f"Frame {self.n}, {self.shot}: {reason}")

    def layer(self, name, *, part=None):
        if name in self.layers:
            self.fail(f"duplicate layer {name}")
        if part is not None:
            if part in self.parts:
                self.fail(f"duplicate part {part}: {name} and {self.parts[part]}")
            self.parts[part] = name
        self.layers[name] = Image.new("RGBA", self.canvas)
        return self.layers[name]

    def place(self, name, path, xy=(0, 0), *, anchor=(0, 0), scale=1, part=None,
              mask=None, registered=False, flip=False, pixel=False):
        """Composite a sprite by anchor, transforming artwork and alpha together."""
        def load(p):
            p = Path(p).resolve()
            return _load(p, p.stat().st_mtime_ns)
        src = load(path)
        if registered and (src.size != self.size or scale != 1 or xy != anchor or flip):
            self.fail(f"{name}: registration mismatch")
        if mask is not None:
            alpha = load(mask)
            if alpha.size != src.size:
                self.fail(f"{name}: mask size mismatch")
            src = src.copy()
            src.putalpha(ImageChops.multiply(src.getchannel("A"), alpha.convert("L")))
        if scale <= 0 or (pixel and (scale % 1 or any(v % 1 for v in (*xy, *anchor)))):
            self.fail(f"{name}: invalid sprite transform")
        ax, ay = anchor
        if flip:
            ax = src.width-ax
            src = src.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        w, h = (max(1, round(d*scale*self.aa)) for d in src.size)
        pos = (round(xy[0]*self.aa - ax*w/src.width), round(xy[1]*self.aa - ay*h/src.height))
        interpolation = Image.Resampling.NEAREST if pixel else Image.Resampling.LANCZOS
        self.layer(name, part=part).alpha_composite(src.resize((w, h), interpolation), pos)

    def order(self, *names):
        stack = list(self.layers)
        if any(name not in stack for name in names):
            self.fail(f"missing layer in {names}")
        ids = [stack.index(name) for name in names]
        if any(i >= j for i, j in zip(ids, ids[1:])):
            self.fail(f"wrong order: {names}")
        self.checks.append(["order", *names])

    def contact(self, label, a, b, tol=2):
        d = math.dist(a, b)
        if not math.isfinite(d) or d > tol:
            self.fail(f"{label}: gap {d:.2f} px exceeds {tol}")
        self.checks.append(["contact", label, list(a), list(b), tol])

    def bounds(self, name, rect, min_area=1):
        alpha = self.layers[name].getchannel("A").point(lambda x: 255 if x >= 96 else 0)
        box = alpha.getbbox()
        a, b, c, d = (v*self.aa for v in rect)
        if not box or box[0]<a or box[1]<b or box[2]>c or box[3]>d:
            self.fail(f"{name}: silhouette missing or outside {rect}, got {box} at {self.aa}x")
        if alpha.histogram()[255] < min_area*self.aa**2:
            self.fail(f"{name}: insufficient painted area")
        self.checks.append(["bounds", name, list(rect)])

    def probe(self, xy, top, under=None):
        """Assert the actual top opaque paint and optionally an object behind it."""
        self.probes.append((tuple(xy), top, under))

    def resolve(self):
        for (x, y), top, under in self.probes:
            if not (0 <= x < self.size[0] and 0 <= y < self.size[1]):
                self.fail(f"probe off screen at {(x,y)}")
            pt = (int(x*self.aa), int(y*self.aa))
            hits = [k for k, im in self.layers.items() if im.getpixel(pt)[3] >= 128]
            if not hits or hits[-1] != top or (under and under not in hits[:-1]):
                self.fail(f"at {(x,y)} expected {top} over {under}, found {hits}")
            self.checks.append(["probe", [x, y], top, under])
        dst = Image.new("RGBA", self.canvas)
        for im in self.layers.values():
            dst.alpha_composite(im)
        if dst.getchannel("A").getextrema()[0] < 255:
            self.fail("hole in background")
        return dst.convert("RGB").resize(self.size, Image.Resampling.LANCZOS)


def mouth_levels(pcm, rate, fps, frames):
    """Mouth levels 0..3 from the isolated voice (mono float). Review consonants by ear."""
    if len(pcm) == 0:
        return [0]*frames
    env = []
    for i in range(frames):
        a = pcm[round(rate*i/fps):round(rate*(i+1)/fps)]
        env.append(float(np.sqrt(np.mean(a.astype(float)**2))) if len(a) else 0.)
    floor = max(.003, max(env)*.035)
    return [0 if a < floor else 1 + int(a > .37*m) + int(a > .76*m)
            for i,a in enumerate(env) for m in [max(env[max(0,i-4):i+5])]]


def outside_diff(base, variant, region, tolerance=0):
    """Reject changes to a registered drawing outside the allowed rectangle."""
    if base.size != variant.size:
        raise DrawingError("different canvases")
    diff = ImageChops.difference(base.convert("RGBA"), variant.convert("RGBA"))
    l,t,r,b = region
    ImageDraw.Draw(diff).rectangle((l,t,r-1,b-1), fill=(0,0,0,0))
    if any(hi > tolerance for lo,hi in diff.getextrema()):
        raise DrawingError("paint changed outside the allowed region")


class Sound:
    def __init__(self, fps, frames, rate=48000):
        self.fps, self.rate = fps, rate
        self.samples = np.zeros(round(frames*rate/fps), dtype=np.float32)

    def add(self, frame, pcm, gain=1.):
        i = round(frame*self.rate/self.fps)
        if i < 0 or i + len(pcm) > len(self.samples):
            raise ValueError(f"Sound out of timeline at frame {frame}")
        self.samples[i:i+len(pcm)] += np.asarray(pcm, dtype=np.float32)*gain

    def tone(self, frame, hz, seconds, gain=.25, decay=5.):
        t = np.arange(round(seconds*self.rate))/self.rate
        env = np.minimum(1, t*400)*np.exp(-decay*t/seconds)
        env *= np.clip((seconds-t)*200, 0, 1)
        self.add(frame, env*np.sin(2*np.pi*hz*t), gain)

    def read(self, path):
        import subprocess
        raw = subprocess.check_output(["ffmpeg","-v","error","-nostdin","-i",str(path),
            "-ac","1","-ar",str(self.rate),"-f","f32le","-"])
        return np.frombuffer(raw, "<f4")

    def save(self, path):
        import wave
        if not np.isfinite(self.samples).all() or abs(self.samples).max() > 1:
            raise ValueError("Invalid or clipping mix. Lower the overlapping cues.")
        with wave.open(str(path), "wb") as w:
            w.setparams((1,2,self.rate,0,"NONE",""))
            w.writeframes((self.samples*32767).astype("<i2").tobytes())
