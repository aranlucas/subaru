"""Console tunnel, CVT quadrant, storage wells and hinged armrest."""
from geometry import *
from cockpit import rectangle, stroke, label, plate

PIVOT=spec.CONSOLE_PIN


def console():
    section('Center console','body',(0,0,251))
    # Below the top flanges the tunnel is hollow. The walls roll toward
    # the transmission hump without filling the bottle wells or bin.
    block('Tray lining',(2130,0,492),(978,237,128),43,segs=5)
    for s in [-1,1]:
        rows=[]
        for x,h,w in [(1656,813,153),(1764,796,144),(1825,742,132),
                  (1884,687,120),(1956,673,117),(2102,668,116),
                  (2203,651,117),(2271,648,118),(2317,674,120),
                  (2357,723,122),(2398,732,121),(2525,734,120),
                  (2570,742,115),(2606,716,108),(2624,578,102)]:
            rows.append([V((x,s*(w+dw),z)) for dw,z in
              [(-21,489),(-7,497),(-1,h-29),(0,h-12),(-2,h-3),(-8,h),(-16,h-1),(-23,h-9),(-23,530)]])
        grid('Tray lining',rows,True)
        tube('Garnish',[r[4] for r in rows],1.9,8)
        # Two silver cheeks flare outward where the centre stack rises.
        cover=[]
        for x,z,w,depth in [(1820,777,148,105),(1830,759,143,107),(1864,719,130,112),
                           (1913,687,118,105),(1960,677,116,93),(2057,672,114,81),
                           (2111,669,113,67),(2188,653,112,47),(2207,644,111,22)]:
            cover.append([V((x,(w+dy)*s,z+h)) for dy,h in
                         [(1,-depth),(3,-depth+10),(4,-14),(2,-4),(-3,0),(-12,1),(-17,-4)]])
        grid('Interior silver',cover)
        block('Interior silver',(1801,141*s,761),(42,29,35),8,rot=(s*.198,-.244,0))
    # Power outlet, twin USB panel and the dark cubby ahead of the lever.
    block('Instrument',(1772,0,723),(58,260,91),19)
    block('Vent black',(1820,0,625),(182,207,24),10)
    block('Rubber',(1820,0,640),(161,184,11),4)
    disc('Garnish',(1806,54,726),BACK,26,19,32,3)
    disc('Vent black',(1814,54,726),BACK,22,9,32,2)
    for y in [-74,-36]:
        block('Steel',(1805,y,723),(7,25,12),2)
        block('Liner',(1808,y,723),(4,20,7),1)
    quadrant()
    cups()
    storage()


def quadrant():
    def p(x,y,h):return V((x,y,655+h-(x-1943)*.033))
    tray=rounded([(1882,-104),(2055,-104),(2119,-47),(2119,47),
                  (2055,104),(1882,104),(1861,78),(1861,-78)],13)
    plate(p,'Piano black',tray,5,23)
    plate(p,'Interior silver',tray,8,4)
    stroke(p,'Garnish',tray,9,2,True)
    rim=rounded([(1891,-92),(2051,-92),(2098,-51),(2098,51),(2051,92),(1891,92)],12)
    stroke(p,'Dash grain',rim,9,1.6,True)
    slot=rounded([(1904,-53),(2012,-53),(2034,-72),(2050,-72),
                  (2050,-53),(2081,-53),(2081,37),(1904,37)],5)
    plate(p,'Instrument',slot,10,1)
    stroke(p,'Interior silver',slot,11,1.4,True)
    plate(p,'Garnish',rectangle(1994,-9,154,22,9),10.5,1)
    for j,ch in enumerate('PRNDL'):
        x=1924+29*j
        def legend(a,b,d):return p(x-b,-42+a,d)
        label(legend,ch,0,0,7,9,11.3,'Ice Blue' if not j else 'Printed ink')
    # Chromed lever stem, release trigger and padded one-piece grip.
    c=V((1948,-7,665))
    block('Garnish',c+UP*7,(64,49,16),7)
    block('Interior silver',c+UP*28,(28,25,55),6,rot=(0,.064,0))
    block('Piano black',c+UP*48,(43,37,26),10)
    loops=[]
    for x,z,w,l in [(0,37,14,17),(-2,45,17,20),(-3,54,18,21),
            (-4,74,20,25),(-6,93,24,32),(-4,120,26,39),(0,139,25,40),
            (2,148,24,36),(3,153,18,29),(4,155,10,17),(4,155.4,4,7)]:
        loops.append([c+V((x+u,v,z-.146*u)) for u,v in circle(l,30,w)])
    grid('Wheel skin',loops,True)
    face('Wheel skin',loops[-1],UP)
    block('Garnish',c+V((-33,0,112)),(19,37,46),8,(0,-.045,0))
    for s in [-1,1]:
        pipe('Garnish',[c+V((x,s*w,z)) for x,w,z in
             [(-26,21,145),(-8,24,137),(15,21,124),(20,17,96),(13,14,72)]],1.2,6)
    # Parking brake rocker, hill control and lockout switch.
    plate(p,'Dash grain',rectangle(2152,0,110,201,8),1,51)
    plate(p,'Interior silver',rectangle(2151,0,102,84,7),5,6)
    plate(p,'Vent black',rectangle(2151,0,84,61,3),7)
    for s in [-1,1]:
        y=s*73
        plate(p,'Piano black',rectangle(2162,y,80,44,7),6,5)
        for x in (2146,2182):
            plate(p,'Dash grain',rectangle(x,y,31,33,4),10,5)
    block('Garnish',(2162,0,663),(38,53,21),4,(0,-.209,0))
    block('Interior silver',(2145,0,668),(4,49,9),1.6)
    for i in range(4):
        for j in range(-1,2):disc('Garnish',p(2121+4*i,j*13,8),UP,1.2,1,6)
    def switch(u,v,d):return p(2182-v,-73+u,d)
    label(switch,'AVH',0,-6,15,4.2,10.4)
    stroke(switch,'Printed ink',[(6*a,5+5*b) for a,b in circle(1,20)],10.4,.61,True)


def cups():
    # Joined, transverse wells, with an actual air gap below the rim.
    def contour(r,z):
        pts=[]
        for sign in [-1,1]:
            for a in seq(26,0,pi):
                pts.append(V((2256+sign*r*cos(a),sign*(51+r*sin(a)),z)))
        return pts
    rows=[contour(r,z) for r,z in [(56,621),(55,645),(53,649),(49,650),(46,646),
                                      (45,637),(43,565),(39,552),(31,550)]]
    grid('Garnish',rows[:5],True)
    grid('Instrument',rows[4:],True)
    face('Rubber',rows[-1],UP)
    tube('Garnish',contour(44,636),1.8,7,True)
    block('Garnish',(2256,0,581),(85,13,56),5)
    for y in [-10,10]:
        block('Satin',(2256,y,584),(42,13,53),5)
        block('Garnish',(2256,y,603),(38,17,18),6)
    for x in [2201,2311]:
        block('Garnish',(x,0,586),(13,202,116),6)


def storage():
    # Side rails around the ramp to the covered box. A thin upper
    # organiser tray leaves the forward part of the deep bin open.
    block('Instrument',(2452,0,549),(254,207,28),12)
    for s in [-1,1]:
        block('Tray lining',(2456,102*s,638),(230,16,175),6)
        block('Satin',(2452,91*s,638),(224,9,165),4)
        block('Garnish',(2336,86*s,690),(85,18,29),8,(0,-.818,0))
    block('Satin',(2573,0,635),(47,209,159),19)
    block('Garnish',(2357,0,649),(24,204,137),9)
    block('Garnish',(2339,0,682),(26,208,105),9,(0,-.62,0))
    block('Carpet',(2348,0,687),(6,169,89),2,(0,-.62,0))
    block('Garnish',(2361,0,721),(31,219,23),6)
    block('Liner',(2367,0,731),(14,87,6),2)
    block('Trim',(2372,0,734),(9,69,5),2)
    block('Tray lining',(2483,0,682),(141,166,15),5)
    block('Tray lining',(2496,0,690),(98,138,4),1.5)
    for dy in range(-60,61,6):
        block('Dash grain',(2493,dy,693),(89,2.3,2),.8,segs=1)
    for x,y,w,h in [(2484,0,141,165),(2490,0,103,141)]:
        tube('Garnish',[(a,b,694 if w<110 else 728)
                  for a,b in rectangle(x,y,w,h,6)],1.8,7,True)
    for s in [-1,1]:
        block('Tray lining',(2480,s*82,701),(147,13,53),5)
        block('Tray lining',(2482+s*67,0,701),(12,156,51),5)
        block('Satin',(2483,s*76,714),(133,3,5),1)
    for y in range(-65,76,26):block('Trim',(2430,y,699),(26,3,26),1)
    block('Garnish',(2442,0,699),(3,141,28),1.4)
    # Fixed clevis, moving knuckles and latch land on the same pin.
    disc('Trim',PIVOT,RIGHT,24,177,29,4)
    for s in [-1,1]:
        disc('Garnish',V(PIVOT)+RIGHT*s*94,RIGHT,18,23,22,2)
        disc('Steel',V(PIVOT)+RIGHT*s*105,RIGHT,8,4,18,1)
    section('Console lid','body',(0,0,399))
    disc('Garnish',PIVOT,RIGHT,25,124,31,4)
    q=V((2462,0,740))
    block('Key surround',q,(235,146,29),14,segs=5)
    block('Instrument',q-UP*13,(218,138,9),4)
    block('Tray lining',q-UP*18,(211,131,7),3)
    tube('Instrument',[q+V((x,y,-21.8)) for x,y in rectangle(0,0,198,116,12)],1.21,7,True)
    for s in [-1,1]:
        block('Instrument',q+V((-13,68*s,-16)),(181,4,13),2)
        disc('Liner',q+V((-72,s*58,-23)),UP,4,3,12,1)
        for x in (13,77):
            disc('Instrument',q+V((x,s*53,-22)),UP,4.1,3,15,1)
            disc('Gunmetal',q+V((x,s*53,-23.6)),UP,2.6,2,12,.7)
    block('Piano black',q+V((-75,0,-24)),(48,88,14),5)
    block('Tray lining',q+V((-87,0,-29)),(17,79,14),4)
    block('Garnish',q+V((-61,0,-34)),(12,76,20),3)
    block('Trim',q+V((-55,0,-44)),(22,23,8),3)
    for s in (-1,1):
        block('Instrument',q+V((-57,40*s,-29)),(53,6,12),3)
        block('Garnish',q+V((-53,33*s,-34)),(16,12,14),3)
        block('Gunmetal',q+V((-60,41*s,-36)),(6,7,5),2)
    block('Gunmetal',q+V((-90,0,-37)),(3,72,5),1.35)
    # Continuous stitched cushion with radiused nose.
    rows=[]
    for z,w,l in [(730,101,117),(736,107,121),(752,110,126),(771,110,121),
                  (783,109,114),(791,104,105),(797,94,87),(800,65,62)]:
        # The padded top rolls rearward from the latch. Keep the leading
        # edge low enough to clear the switch panel in the driver's view.
        rows.append([V((2462+x,y,z-3*(y/110)**2)) for x,y in rectangle(0,0,2*l,2*w,min(34,w*.61))])
    grid('Padded cloth',rows,True)
    face('Padded cloth',rows[0],-UP)
    face('Padded cloth',rows[-1],UP)
    tube('Thread',rows[4],.94,7,True)
