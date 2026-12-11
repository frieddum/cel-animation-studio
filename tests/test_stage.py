import math
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from stage import Stage, Sound, DrawingError, elbow, outside_diff, mouth_levels
from studio import DEMO, load, shots


def scene():
    st = Stage((20,20),37,"give",1)
    st.layer("bg").paste("white",(0,0,20,20))
    return st


class Faults(unittest.TestCase):
    def test_double_arm(self):
        st = scene()
        st.layer("sleeve",part="R.arm")
        with self.assertRaisesRegex(DrawingError,"duplicate part"):
            st.layer("resting",part="R.arm")

    def test_stack_order(self):
        st = scene()
        st.layer("table")
        st.layer("knees")
        with self.assertRaisesRegex(DrawingError,"wrong order"):
            st.order("knees","table")

    def test_hole_through_rim(self):
        st = scene()
        st.layer("clock").paste("red",(2,2,18,18))
        rim = st.layer("rim")
        rim.paste("blue",(0,5,20,18))
        st.order("clock","rim")
        st.probe((10,7),"rim","clock")
        st.resolve()
        rim.putpixel((10,7),(0,0,0,0))
        with self.assertRaisesRegex(DrawingError,"expected rim"):
            st.resolve()

    def test_gap_and_reach(self):
        st = scene()
        with self.assertRaisesRegex(DrawingError,"gap"):
            st.contact("handle",(10,5),(10,9))
        pt = elbow((0,0),(7,0),4,5)
        self.assertAlmostEqual(math.dist(pt,(7,0)),5)
        self.assertAlmostEqual(math.hypot(*pt),4)
        with self.assertRaises(DrawingError):
            elbow((0,0),(10,0),4,5)

    def test_silhouette(self):
        st = scene()
        st.layer("hand").paste("red",(2,2,5,5))
        with self.assertRaises(DrawingError):
            st.bounds("hand",(3,3,6,6))
        with self.assertRaises(DrawingError):
            st.bounds("hand",(0,0,20,20),10)

    def test_change_only_mouth(self):
        im = Image.new("RGBA",(20,20),"red")
        alt = im.copy()
        alt.putpixel((9,13),(0,0,0,255))
        outside_diff(im,alt,(8,12,12,14))
        alt.putpixel((9,7),(0,0,0,255))
        with self.assertRaises(DrawingError):
            outside_diff(im,alt,(8,12,12,14))

    def test_mask_and_anchor(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d)/"arm.png"
            matte = Path(d)/"mask.png"
            Image.new("RGBA",(4,4),"blue").save(src)
            mask = Image.new("L",(4,4),0)
            ImageDraw.Draw(mask).rectangle((0,0,1,3),255)
            mask.save(matte)
            st = scene()
            st.place("arm",src,(10,10),anchor=(2,2),scale=2,flip=True,mask=matte,pixel=True)
            st.probe((9,10),"bg")
            st.probe((10,10),"arm","bg")
            st.resolve()
            with self.assertRaises(DrawingError):
                st.place("head",src,registered=True)

    def test_hole(self):
        with self.assertRaisesRegex(DrawingError,"hole"):
            Stage((20,20),0,"empty").resolve()

    def test_cut(self):
        with self.assertRaisesRegex(ValueError,"Gap"):
            shots(SimpleNamespace(SHOTS=[("a",0,6),("b",7,8)],FPS=24))

    def test_audio(self):
        s = Sound(24,3)
        s.add(1,np.ones(2000)*.5)
        self.assertEqual(mouth_levels(s.samples,s.rate,24,3),[0,3,0])
        with self.assertRaises(ValueError):
            s.tone(2,440,.10)
        s.add(1,np.ones(2000))
        with self.assertRaisesRegex(ValueError,"clipping"):
            s.save(None)

    def test_press_in_both_formats(self):
        m = load(DEMO.with_name("press.py"))
        for portrait in (False,True):
            for n in (0,22,25,36,49,60,74,95):
                st = Stage(m.VERTICAL if portrait else m.SIZE,n,"button",1)
                m.draw(st,portrait)
                st.resolve()

    def test_demo_witnesses(self):
        m = load(DEMO)
        self.assertEqual(shots(m),192)
        for portrait in (False,True):
            for n in (73,91,104,107,108,116,120,157,191):
                name = next(k for k,a,b in m.SHOTS if a <= n < b)
                st = Stage(m.VERTICAL if portrait else m.SIZE,n,name,1)
                m.draw(st,portrait)
                st.resolve()
                if n == 91:
                    st.layers["tips"].paste((0,0,0,0),(0,0,*st.canvas))
                    with self.assertRaisesRegex(DrawingError,"expected tips"):
                        st.resolve()


if __name__ == "__main__":
    unittest.main()
