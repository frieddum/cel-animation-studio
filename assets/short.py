"""Five More Minutes. Edit SHOTS, choreography, art and sound together."""
from math import sin, cos, pi
from random import Random

from PIL import ImageDraw
import numpy as np
from stage import ease, keys

SIZE = (960, 540)
VERTICAL = (540, 960)
FPS = 24
SHOTS = [("ring",0,30), ("look",30,58), ("reach",58,104),
         ("drop",104,128), ("again",128,192)]
GRAB, RELEASE, LAND, AGAIN = 73, 108, 120, 157
EVENTS = [GRAB, RELEASE, LAND, AGAIN]
NIGHT = "#101b35"
OUTLINE = "#10182f"
INK = "#263353"
PLUM = "#50486b"
GOLD = "#ffb14b"
MILK = "#fff1cd"
RED = "#f55544"
SEA = "#349b9e"


class Pen:
    """Map all layers, including masks and witnesses, through the same camera."""
    def __init__(self, st, camera):
        self.st = st
        self.cx, self.cy, self.z = camera
        self.s = st.aa * self.z

    def point(self, x, y):
        return ((x-self.cx)*self.z+self.st.size[0]/2,
                (y-self.cy)*self.z+self.st.size[1]/2)

    def xy(self, p):
        return tuple(round(v*self.st.aa) for v in self.point(*p))

    def layer(self, name, part=None):
        self.pen = ImageDraw.Draw(self.st.layer(name, part=part))

    def oval(self, x, y, rx, ry, fill, edge=OUTLINE, w=3):
        self.pen.ellipse([self.xy((x-rx,y-ry)),self.xy((x+rx,y+ry))],
                         fill, edge, max(1,round(w*self.s)))

    def rect(self,x,y,r,b,fill,edge=OUTLINE,radius=0,w=3):
        self.pen.rounded_rectangle([self.xy((x,y)),self.xy((r,b))],
            round(radius*self.s),fill,edge,max(1,round(w*self.s)))

    def line(self, pts, color=OUTLINE, w=3):
        self.pen.line([self.xy(a) for a in pts], color, max(1,round(w*self.s)), joint="curve")

    def shape(self, pts, fill, edge=OUTLINE, w=3):
        self.pen.polygon([self.xy(a) for a in pts],fill)
        if edge:
            self.line(pts+[pts[0]],edge,w)

    def arc(self,x,y,rx,ry,a,b,color,w):
        self.line([(x+rx*cos(a+(b-a)*i/28),y+ry*sin(a+(b-a)*i/28)) for i in range(29)],color,w)


def camera(name, portrait):
    # The insert cuts on the same downward motion, preserving screen direction.
    wide = (482,266,1) if not portrait else (490,264,.78)
    return dict(ring=(508,347,2.38 if not portrait else 2.12),
                look=(309,224,1.93 if not portrait else 1.65), reach=wide,
                drop=(679,257,1.78 if not portrait else 1.72),again=wide)[name]


def room(p):
    p.layer("bedroom")
    p.rect(-900,-900,1700,1800,NIGHT,None)
    for i in range(-10,22):
        p.rect(i*70,-550,i*70+67,475,"#232e50",None)
        p.line([(i*70+5,-600),(i*70+5,420)],"#303958",2)
    p.rect(370,-319,861,335,"#405678",OUTLINE,170,7)
    p.rect(387,-302,844,320,"#112445",OUTLINE,156,5)
    for i in range(10):
        p.rect(391,26*i-155,840,26*i-129,["#122444","#142647","#162849","#192c50",
            "#1c2f54","#1f3259","#223660","#263c65","#2a416a","#2f466e"][i],None)
    r = Random(21)
    for _ in range(52):
        x,y = r.randint(420,820),r.randint(-133,149)
        p.oval(x,y,1.6,1.6,"#d4e4e6",None)
    for x,y in [(463,31),(710,-42),(643,133),(791,63),(554,-74)]:
        p.shape([(x-2,y-2),(x,y-11),(x+2,y-2),(x+8,y),(x+2,y+2),(x,y+11),(x-2,y+2),(x-8,y)],MILK,None)
    p.oval(562,48,47,47,"#ffdda0",None)
    p.oval(577,34,41,41,"#243960",None)
    for i in range(12):
        x = i*37+400
        y = r.randint(119,204)
        p.rect(x,y,x+41,260,"#152747",None)
        for j in range(3):
            p.rect(x+10+8*j,y+11,x+13+8*j,y+18,"#ffc673" if i%3==j else "#304164",None)
    p.rect(382,211,854,237,"#56658a",OUTLINE,7)
    p.rect(44,162,325,465,"#945245",OUTLINE,62,7)
    p.rect(64,178,303,463,"#bc7261",OUTLINE,51)
    p.oval(161,289,136,118,"#618aa4",OUTLINE,5)
    for i in range(9):
        p.arc(175,264,111-i*7,72-i*5,3.54,4.35,"#8cb0b0",2)
    p.rect(-900,454,1700,1250,"#293655",None)
    p.rect(198,397,901,833,"#6e3944",OUTLINE,35,6)
    for x in [316,492,668,844]:
        p.rect(x-71,447,x+71,624,"#9c5348",OUTLINE,12)
        p.oval(x,501,13,9,GOLD)
    p.rect(177,395,921,440,"#af5b47",OUTLINE,14,5)
    p.rect(178,387,920,418,"#f09a61",OUTLINE,14,4)
    for x in [207,531,623,837]:
        p.line([(x,409),(x+49,409)],"#c8704a",2)


def bell(p,x,y,r,side,shake):
    with_angle = -.42*side+shake
    def at(a,b):
        return (x+r*(a*cos(with_angle)-b*sin(with_angle)), y+r*(b*cos(with_angle)+a*sin(with_angle)))
    p.line([at(0,.68),at(0,-.8)],OUTLINE,5)
    p.oval(*at(0,-.81),r*.16,r*.16,GOLD,OUTLINE,2)
    p.shape([at(cos(i*pi/20),-.72*sin(i*pi/20)) for i in range(21)],GOLD)
    p.line([at(-1.09,0),at(1.09,0)],OUTLINE,4)
    p.line([at(-.59,-.34),at(-.29,-.53)],MILK,3)


def clock(p,x,y,v):
    # The handle is centred 59 px above the dial. Paint it before the fingertips.
    for side in (-1,1):
        p.line([(x+side*22,y+26),(x+side*31,y+46)],OUTLINE,7)
        bell(p,x+side*33,y-32,21,side,.14*v)
    p.arc(x,y-41,15,18,pi,2*pi,OUTLINE,8)
    p.arc(x,y-41,15,18,pi,2*pi,GOLD,4)
    p.oval(x,y,46,46,RED,OUTLINE,4)
    p.oval(x,y,36,36,MILK,OUTLINE,3)
    for j in range(12):
        a = j*pi/6
        p.line([(x+cos(a)*25,y+sin(a)*25),(x+cos(a)*31,y+sin(a)*31)],INK,3)
    p.line([(x+1,y-26),(x,y),(x-15,y-9)],INK,4)
    p.oval(x,y,4,4,RED,None)


def owl(p,n,lean,closed):
    x = 299+lean*115
    y = 225+lean*16+keys(n,(0,7),(30,7),(41,-8),(46,0),(131,0),(145,14),
                       (158,14),(161,-25),(167,-12),(183,-6))
    p.layer("owl", "owl.body")
    p.oval(300+lean*67,367,128,127,PLUM,OUTLINE,5)
    p.oval(306+lean*67,372,89,101,"#cc8263")
    for a in range(5):
        p.line([(271+a*17+lean*67,347),(279+a*17+lean*67,354),
                (285+a*17+lean*67,347)],MILK,2)
    for side in (-1,1):
        p.shape([(x+side*43,y-75),(x+side*132,y-107),(x+side*111,y+12)],INK)
    p.oval(x,y,130,103,PLUM,OUTLINE,5)
    for side in (-1,1):
        ex = x+side*48
        p.oval(ex,y+8,61,65,"#f2c08a",OUTLINE,3)
        p.oval(ex,y+8,51,54,MILK,None)
        eye = (1-closed)*(1 if n>=158 else .68)
        if eye>.09:
            p.oval(ex,y+10,35,43*eye,OUTLINE,None)
            off = 12 if n<158 else 5
            p.oval(ex+off,y+10+10*eye,14,17*eye,GOLD,None)
            p.oval(ex+off+2,y+10+10*eye,7,12*eye,OUTLINE,None)
            p.oval(ex+off-2,y+8+7*eye,3,4*eye,MILK,None)
        else:
            p.arc(ex,y,31,16,.21,pi-.21,OUTLINE,5)
        for j in (-1,0,1):
            p.line([(ex+side*29+j*7,y+44),(ex+side*33+j*7,y+36)],"#c36d5f",2)
    p.shape([(x-15,y+25),(x,y+16),(x+17,y+25),(x,y+49)],GOLD)
    # A bent nightcap trails the head during the final double take.
    tip = keys(n,(0,0),(42,0),(46,-16),(52,0),(159,0),(164,23),(170,-15),(180,0))
    p.shape([(x-105,y-67),(x-66,y-137),(x-28,y-147),(x+31,y-138),
             (x+90,y-108),(x+142,y-70+tip),(x+46,y-85),(x+56,y-59)],RED,OUTLINE,4)
    p.line([(x-62,y-130),(x-13,y-116),(x+10,y-86)],"#bd3941",5)
    p.oval(x+139,y-68+tip,19,19,MILK)
    p.rect(x-117,y-85,x+75,y-55,MILK,OUTLINE,13,4)
    for j in range(12):
        p.line([(x-99+14*j,y-80),(x-105+14*j,y-63)],"#d9ac8a",2)
    p.oval(216+58*lean,347,58,43,INK)
    p.layer("quilt")
    p.oval(93,556,309,207,"#246577",OUTLINE,5)
    for j in range(14):
        p.arc(99,561,264-6*j,179-6*j,4.32,6.11,"#36858b",3)
    p.arc(92,548,283,184,4.33,5.95,OUTLINE,35)
    p.arc(92,548,283,184,4.33,5.95,"#73c3b2",27)
    for j in range(7):
        a = 4.45+j*.24
        p.oval(92+282*cos(a),548+184*sin(a),4,4,MILK,None)


def wing(p,root,tip):
    # Tapered feather fan. The rear surface and gripping tips straddle the handle.
    sx,sy = root
    tx,ty = tip
    dx,dy = tx-sx,ty-sy
    dist = max(1,(dx*dx+dy*dy)**.5)
    def q(u,h):
        return (sx+dx*u-h*dy/dist,sy+dy*u+h*dx/dist)
    spread = min(1,dist/265)
    p.shape([q(-.09,-9),q(-.04,-24),q(.12,-33),q(.29,-36),q(.54,-32),q(.94,-17),q(1,0),
             q(.94,14),q(.76,23),q(.54,32+19*spread),q(.36,41+21*spread),q(.19,42+11*spread),q(.04,33),q(-.07,15)],INK,OUTLINE,4)
    for i in range(3):
        p.line([q(.12,2+14*i),q(.28,6+17*i),q(.43,3+15*i),q(.7,1+7*i)],PLUM,4)
    p.oval(tx-7,ty-6,21,17,INK)


def draw(st,portrait):
    n = st.n
    p = Pen(st,camera(st.shot,portrait))
    room(p)
    lean = keys(n,(0,0),(57,0),(74,.50),(89,.94),(108,1),(130,0))
    closed = keys(n,(0,1),(33,1),(39,0),(46,0),(48,1),(51,0),
                  (133,0),(143,1),(158,1),(161,0),(190,0))
    owl(p,n,lean,closed)
    vibration = sin(n*2.15) if n < GRAB else 0
    cx = 505 + 4*vibration + 179*ease(n,77,101)
    cy = keys(n,(0,349),(74,349),(78,352),(94,187),(104,199),(108,200))
    if n < GRAB:
        cy -= abs(vibration)*5
    if n >= RELEASE:
        cy = 200 + 158*min(1,(n-RELEASE)/(LAND-RELEASE))**2
        if n>LAND:
            cy -= 14*sin(pi*min(1,(n-LAND)/6))
    # Foreground lip hides the dial. At rest the clock still exists in the pot.
    shake = sin((n-AGAIN)*2.29) if n>=AGAIN else 0
    jx,jy = 684+5*shake, 282-abs(5*shake)
    p.layer("pot_back","pot")
    p.oval(jx,402,122,10,"#653744",None)
    p.oval(jx,jy,104,23,"#112440",OUTLINE,5)
    reach = ease(n,58,GRAB)
    retreat = ease(n,RELEASE,131)
    hx = 389+(cx-389)*reach
    hy = 339+(cy-59-339)*reach-26*sin(pi*reach)
    if n >= RELEASE:
        hx = 684-295*retreat+32*sin(pi*retreat)
        hy = 141+198*retreat+22*sin(pi*retreat)
    p.layer("wing_back","owl.right")
    wing(p,(315+160*lean,328+23*lean),(hx,hy))
    p.layer("clock","clock")
    clock(p,cx,cy,vibration)
    if n >= RELEASE:
        bottom = max(0, min(st.canvas[1], p.xy((0,jy+92))[1]))
        st.layers["clock"].paste((0,0,0,0), (0,bottom,*st.canvas))
    if n < GRAB:
        for i in [-1,1]:
            for j in range(2):
                p.arc(cx,cy-26,65+9*j,42+6*j,(-.7 if i==1 else pi-.17),
                      (.17 if i==1 else pi+.7),MILK,3)
    p.layer("tips","owl.right.tips")
    opened = ease(n,61,69)-ease(n,70,GRAB)+ease(n,106,111)-ease(n,116,127)
    for j in [-1,0,1]:
        p.oval(hx+j*(10+6*opened),hy-2-3*abs(j)-opened*5,8,13-2*abs(j)+4*opened,PLUM,OUTLINE,2)
    p.layer("pot_front")
    p.shape([(jx-99,jy),(jx+99,jy),(jx+86,jy+85),(jx+70,jy+109),
             (jx+41,jy+118),(jx-51,jy+118),(jx-77,jy+103),(jx-92,jy+75)],SEA,OUTLINE,4)
    p.arc(jx,jy+38,89,20,.14,pi-.14,"#85d5bd",5)
    p.arc(jx,jy+48,88,20,.14,pi-.14,MILK,2)
    p.oval(jx,jy+74,13,13,GOLD)
    p.rect(jx-106,jy-4,jx+106,jy+17,"#77caae",OUTLINE,7,4)
    p.line([(jx-77,jy+28),(jx-70,jy+74)],"#b2e6c8",5)
    if n>=AGAIN-7:
        rise = ease(n,AGAIN-7,AGAIN)
        for side in (-1,1):
            x = jx+side*65
            y = jy-3-31*rise
            mount = [(x-side*14*rise,jy+2),(x,y)]
            p.line(mount,OUTLINE,10)
            p.line(mount,GOLD,4)
            bell(p,x,y,39*rise+.1,side,.24*shake)
            if n>=AGAIN:
                p.arc(jx,jy-23,128+9*shake,65,(-.66 if side==1 else pi-.22),
                      (.22 if side==1 else pi+.66),GOLD,5)
        hammer = (jx+17*shake,jy-38*rise)
        p.line([(jx,jy+3),hammer],OUTLINE,9)
        p.line([(jx,jy+3),hammer],GOLD,3)
        p.oval(*hammer,9*rise,9*rise,RED)
    st.order("pot_back","wing_back","clock","tips","pot_front")
    if st.shot in ("reach","again","look"):
        st.probe(p.point(299+lean*115+48,236+lean*16),"owl")
    if GRAB<=n<RELEASE:
        st.contact("grip",(hx,hy),(cx,cy-59),1)
        st.probe(p.point(hx,hy),"tips","clock")
    if n>=LAND:
        st.probe(p.point(jx,350),"pot_front","clock")
    if st.shot in ("reach","again"):
        x,y = p.point(500+230,380)
        st.bounds("tips",(0,0,x,y),min_area=70)


def sound(s):
    for start, freq, count in [(0,1130,15),(AGAIN,446,7)]:
        for i in range(count):
            frame = start+5*i
            f = freq*(1 if i%2 else 1.24)
            for ratio,level in [(1,.25),(2.03,.095),(3.23,.045)]:
                s.tone(frame, f*ratio, .19, level)
    for f,hz in [(GRAB,330),(RELEASE,570),(LAND,172),(LAND+3,245),(151,336),(154,465)]:
        s.tone(f,hz,.16,.28)
        s.tone(f,hz*2.6,.15,.11)
    rng = np.random.default_rng(42)
    for frame in [61,80,113,134]:
        t = np.arange(round(.34*s.rate))/s.rate
        air = np.convolve(rng.normal(size=len(t)),np.ones(25)/25,"same")
        s.add(frame,air*np.sin(pi*t/.34)**2,.18)
    s.samples *= 1.8
