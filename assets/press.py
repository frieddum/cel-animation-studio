"""Human arm study. The button moves one station away each time it gets pressed."""
import math
from PIL import ImageDraw
from stage import elbow, keys

SIZE = (800,450)
VERTICAL = (450,800)
FPS = 24
SHOTS = [("button",0,96)]
EVENTS = [23,48,74]
INK, PAPER, RED, LIT = "#241f3b","#f8eabf","#df424d","#ffe18b"
SKIN, COAT, SEAM = "#cc7757","#356984","#214968"


def draw(st,portrait):
    n = st.n
    z = .72 if portrait else 1
    k = z*st.aa
    def screen(pt):
        x,y = pt
        return ((x-385)*z+st.size[0]/2,(y-225)*z+st.size[1]/2)
    def pt(xy):
        return tuple(round(v*st.aa) for v in screen(xy))
    def path(points, color=INK, width=3):
        d.line([pt(v) for v in points],color,max(1,round(width*k)),joint="curve")
    def solid(points,color):
        d.polygon([pt(v) for v in points],color)
        path(points+[points[0]])
    def oval(x,y,r,h,fill,edge=INK):
        d.ellipse([pt((x-r,y-h)),pt((x+r,y+h))],fill,edge,max(1,round(3*k)))
    def rect(x,y,r,b,fill,radius=5):
        d.rounded_rectangle([pt((x,y)),pt((r,b))],round(radius*k),fill,INK,max(1,round(3*k)))

    d = ImageDraw.Draw(st.layer("wall"))
    d.rectangle((0,0,*st.canvas), "#e8ac69")
    for x in range(-400,1300,85):
        path([(x,-500),(x,900)],"#d9985c",3)
    rect(551,-600,1100,900,"#344662")
    rect(530,36,662,410,"#87b6af",19)
    for y in (121,218,315):
        rect(522,y-45,633,y+45,SEAM,10)
        oval(606,y,8,8,INK)
        path([(602,y+3),(610,y-3)],PAPER,2)

    by = keys(n,(0,218),(29,218),(34,121),(54,121),(60,315),(80,315),(85,218))
    press = sum(keys(n,(f-1,0),(f+2,12),(f+4,12),(f+6,0)) for f in EVENTS)
    face = 482+press
    d = ImageDraw.Draw(st.layer("switch",part="button"))
    rect(face,by-25,564,by+25,RED,12)
    oval(face,by,14,25,LIT if press else RED)
    path([(face+19,by-15),(face+57,by-15)],"#ff9781",4)

    # Target of the finger pad. Between hits it overshoots the old height.
    x = keys(n,(0,325),(9,325),(13,302),(22,470),(29,470),(34,385),
             (39,380),(47,470),(54,470),(60,367),(66,360),(73,470),
             (80,470),(87,382),(95,382))+press
    y = keys(n,(0,266),(12,266),(22,218),(33,218),(42,115),(47,121),
             (57,121),(69,320),(73,315),(90,315),(95,302))
    # Shoulder belongs to the torso. It moves to support the reach.
    lean = keys(n,(0,0),(13,0),(24,38),(33,19),(46,58),(51,58),
                (61,18),(73,53),(79,53),(91,0))
    sx,sy = 158+lean,183
    d = ImageDraw.Draw(st.layer("coat"))
    rect(-150,-490,sx-29,120,SKIN,14)
    rect(-120,-490,sx+13,61,SKIN,36)
    path([(sx-29,61),(sx-4,56)],INK,3)
    path([(sx-5,20),(sx+12,16)],INK,3)
    rect(-140,126,sx+17,650,COAT,55)
    rect(-125,94,sx-12,156,PAPER,25)
    for j in range(3):
        oval(sx-40,235+58*j,8,8,LIT)
    wrist = (x-90,y+17)
    joint = elbow((sx,sy),wrist,143,141,1)
    st.contact("upper length",(math.dist((sx,sy),joint),0),(143,0),.01)
    st.contact("lower length",(math.dist(wrist,joint),0),(141,0),.01)
    def along(a,b):
        dx,dy = b[0]-a[0],b[1]-a[1]
        r = math.hypot(dx,dy)
        return lambda u,h: (a[0]+u*dx-h*dy/r,a[1]+u*dy+h*dx/r)
    upper = along((sx,sy),joint)
    fore = along(joint,wrist)
    d = ImageDraw.Draw(st.layer("sleeve",part="arm.R"))
    # Fill the bent sleeve as a union, then ink the outside exactly once.
    def tapered(t,r1,r2):
        points = [t(0,-r1),t(1,-r2),t(1,r2),t(0,r1)]
        d.polygon([pt(v) for v in points],paint)
        for u,r in [(0,r1),(1,r2)]:
            oval(*t(u,0),r,r,paint,None)
    for paint,pad in [(INK,3),(COAT,0)]:
        tapered(upper,38+pad,33+pad)
        tapered(lambda u,h: fore(.89*u,h),33+pad,21+pad)
    path([fore(.01,-18),fore(.21,-14),fore(.26,-22)],SEAM,3)
    path([fore(.04,22),fore(.37,20),fore(.68,15)],"#5996a0",4)

    d = ImageDraw.Draw(st.layer("finger",part="hand.R"))
    # Profile pointing pose, bent fingers under the index, thumb on the near side.
    def hand(a,b):
        return (x+a,y+b)
    solid([hand(a,b) for a,b in [(-104,5),(-78,1),(-62,-9),(-4,-9),(2,-6),
          (5,-1),(4,5),(-1,9),(-40,10),(-27,16),(-27,28),(-35,38),
          (-45,43),(-66,42),(-83,33),(-102,33)]],SKIN)
    for a,b in [(-29,21),(-33,31),(-40,38)]:
        path([hand(a,b),hand(a-11,b-6)],INK,2)
    path([hand(-69,14),hand(-47,8),hand(-39,12),hand(-41,19),hand(-57,23)],INK,3)
    path([hand(-13,-4),hand(-5,-4)],PAPER,2)
    d = ImageDraw.Draw(st.layer("cuff"))
    solid([fore(.73,-26),fore(.97,-24),fore(.97,24),fore(.73,26)],PAPER)
    oval(*fore(.85,13),5,5,LIT)
    if n in range(22,30) or n in range(47,55) or n in range(73,81):
        st.contact("pad",screen((x,y)),screen((face-12,by)),.2)
        st.probe(screen((x+1,y)),"finger","switch")
    st.order("switch","sleeve","finger","cuff")
    st.probe(screen(wrist),"finger")
    st.bounds("finger",(0,0,*st.size),min_area=400)


def sound(s):
    for frame,hz in zip(EVENTS,[392,587,262]):
        s.tone(frame,140,.07,.5)
        s.tone(frame+2,hz,.24,.3)
        s.tone(frame+7,890,.09,.18)
        s.tone(frame+9,1050,.085,.14)
