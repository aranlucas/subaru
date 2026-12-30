"""Left-hand-drive cloth interior, folding seatbacks and service access."""
from geometry import *


def legend(center,text,w,h,mat='White'):
    # Dashboard faces towards the driver, so text grows towards +Y.
    p=V(center)
    lettering(mat,text,lambda x,z,t:p+V((t*.27,x*w,z*h)),.006)


def armrests(sg,hand):
    from door_card import door
    for front in [True,False]:
        door(sg,hand,front)
    section('Cabin')
    # Belt hardware is attached to the fixed B and C pillars in coachwork.
    for x,w in [(2083,713),(2965,665)]:
        block('Gunmetal',(x,sg*678,455),(w,66,23),10)
        for j in range(3):block('Steel',(x,sg*(658+j*15),468),(w-36,5,3))
    block('Machined',(2064,sg*678,472),(255,45,5),2)
    lettering('Satin','FORESTER',lambda u,v,h:(2064+u*171*sg,sg*(678+v*21),475+h*.5))


def dash():
    from cockpit import panel
    panel()
    # HVAC frame, serviceable cabin filter and two hinge cheeks under the lid.
    section('HVAC housing','filters',(41,224,144),'cabinFilter')
    block('Trim',(1441,427,804),(153,358,172),23)
    block('Liner',(1525,427,819),(41,284,109),15)
    for s in [-1,1]:
        block('Trim',(1572,427+s*132,816),(108,18,79),8)
        block('Satin',(1578,427,816+s*33),(108,261,12),4)
    section('Cabin filter','filters',(367,368,438),'cabinFilter')
    for s in [-1,1]:
        block('Filter',(1575,427+s*122,816),(123,9,48))
        block('Filter',(1575+s*58,427,816),(9,253,48))
    grid('Filter',[[V((x,307+j*4,793+46*(j%2))) for x in [1519,1630]] for j in range(61)],smooth=False)
    block('Porcelain',(1634,427,816),(9,258,45),4,segs=2)
    legend((1640,427,816),'UP     AIR FILTER',109,12,'Gunmetal')
    section('Glove box','body',(179,372,157))
    from cockpit import glove_door
    glove_door()
    block('Trim',(1667,409,712),(109,485,26),12)
    disc('Cast',(1709,375,715),RIGHT,12,423,12)
    for s in [-1,1]:
        block('Trim',(1665,409+s*231,759),(109,26,116),9,(0,-.147,0))
    section('Cabin fuse cover','electrical',(-53,-253,158),'fuses')
    block('Satin',(1741,-605,776),(43,151,95),12)
    block('Trim',(1765,-605,804),(9,63,16),4)
    section('Dashboard')
    # Continuous toe board and wheel-house returns inside the footwells.
    # The sides turn down into the carpet before the pedal brackets.
    for s in [-1,1]:
        rows=[]
        for x,z in [(1840,452),(1662,455),(1554,469),(1505,509),(1484,569),
                    (1473,645),(1460,711),(1458,771)]:
            rows.append([V((x+a,s*y,z+b)) for y,a,b in
                    [(62,131,102),(106,87,75),(134,36,37),(181,0,1),
                     (505,0,1),(543,19,7),(590,66,23),(628,178,38),(655,327,67)]])
        grid('Carpet',rows,outside=BACK+UP)
        # The bulkhead must remain on the engine side of the carpet.
        block('Vent black',(1421,s*395,624),(54,502,400),21)
        block('Dash grain',(1580,s*645,623),(306,66,347),26)
        block('Carpet',(1697,s*614,547),(195,48,175),20)
        block('Garnish',(1575,s*106,618),(266,108,289),31)
    # Foot pedals and anti-slip rubber ribs.
    for j in [-1,1]:
        y=-416+j*89
        cylinder('Steel',(1541,y,766),(1587,y,561),10,10)
        block('Rubber',(1591,y,573),(27,117 if j<0 else 55,85 if j<0 else 134),12,(0,.28,0))
        for i in range(-3,4):
            block('Satin',(1607+i*3,y,573+i*10),(5,79 if j<0 else 39,4))
    # Steel mounting plate below the front roof crossmember.
    plate=V(spec.CAMERA_BACK)
    block('Steel',plate+V((33,0,5)),(153,253,7),3,rot=(0,-.08,0))
    for mount in (spec.CAMERA_FRONT,spec.handed(spec.CAMERA_FRONT,-1),spec.CAMERA_BACK):
        disc('Trim',mount,UP,13,7,19,2)
        bolt(mount,-UP,5)
    # A continuous tapered shroud rises into the roof console behind
    # each clear aperture. Keep the stereo pair on the common carrier.
    for s in [-1,1]:
        rows=[]
        for x,w,top,low,r in [(1888,31,1544,1499,9),(1893,36,1551,1495,10),
                (1921,42,1575,1494,12),(1978,56,1606,1500,15),
                (2051,59,1610,1526,18),(2099,51,1606,1550,16)]:
            rows.append([V((x,s*166+y,z)) for y,z in rounded(
                [(-w,low),(w,low),(w,top),(-w,top)],r,5)])
        grid('Satin',rows,True)
        face('Trim',rows[0],-BACK)
        face('Trim',rows[-1],BACK)
        # The camera looks out through a rectangular opening with a
        # light-coloured, radiused rim and a black inner baffle.
        socket=[]
        for x,w,h,r in [(1894,36,24,13),(1884,36,24,13),(1879,34,23,11),
                        (1877,30,21,10),(1877,25,17,8),(1879,23,15,6),
                        (1886,22,14,6)]:
            socket.append([V((x,s*166+y,1522+z)) for y,z in rounded(
                     [(-w+3,-h),(w-3,-h),(w+2,h),(-w-2,h)],r,6)])
        grid('Roof felt',socket[:3],True)
        grid('Upper quarter trim',socket[2:6],True)
        grid('Blackout',socket[5:],True)
        face('Satin',socket[-1],-BACK)
        disc('Gloss',(1884,s*166,1522),BACK,13.2,4,28,1)
        ring('Steel',(1881,s*166,1522),BACK,11.3,.86,24,6)
        disc('Dark Glass',(1880,s*166,1522),BACK,10,3,23,1)
    from headlining import overhead
    overhead()
    block('Satin',(1824,0,1519),(39,62,47),12,(0,-.51,0))
    pipe('Trim',[(1829,0,1518),(1864,0,1445),(1884,-6,1405)],10.6,12)
    rear_view_mirror()


def rear_view_mirror():
    # The top edge has a gentle crown. Roll the casing around the
    # glass, leaving a thin lip on the driver's side and a swivel socket
    # on the windshield side. The two small angles aim it at the driver.
    pivot=V((1888,-7,1400))
    oval('Trim',pivot,(18,15,15))
    edge=rounded([(-111,-15),(-109,15),(-100,25),(-60,29),(16,30),
                  (92,28),(108,23),(111,13),(110,-17),(104,-25),
                  (79,-28),(-78,-28),(-103,-25)],
                 [7,7,12,28,32,15,9,8,7,6,20,19,8],5)
    def lip(depth,a,b):
        return [V((1920+depth-.066*y+.064*z,-10+y*a,1398+z*b)) for y,z in edge]
    rings=[lip(d,a,b) for d,a,b in [
           (-34,.68,.42),(-30,.864,.842),(-24,.96,1.016),(-12,1.01,1.08),
           (-2,1.021,1.088),(1,1.014,1.069),(2,.998,1.003),(1,.994,.998)]]
    grid('Gloss',rings,True)
    face('Satin',rings[0],-BACK)
    face('Mirror glass',rings[-1],BACK)
    block('Trim',(1901,-10,1369),(23,27,6),2.4,(0,.2,0))


def luggage():
    from cargo import reveal
    reveal()
    section('Luggage tub','body',(0,0,0))
    block('Gunmetal',(3910,0,466),(941,1199,83),39)
    block('Carpet',(3926,0,502),(996,1080,35),14)
    block('Trim',(3461,0,614),(146,1046,221),27)
    block('Liner',(3949,0,477),(832,1088,96),46)
    for s in [-1,1]:
        # The sides of the spare-wheel well wrap around the rear
        # spring seats and rise just below the hinged carpet board.
        tower=spec.tower(False,s)[0]
        rows=[]
        for x in [3447,3544]+seq(14,tower-170,tower+170)+[4140,4371]:
            y=497-51*ease((162-abs(x-tower))/94)
            rows.append([V((x,s*w,z)) for w,z in [
                (y+17,511),(y+7,519),(y+1,529),(y,542),(y,646),
                (y+2,661),(y+8,671),(y+17,678),(y+29,681),
                (539,682),(550,684),(554,690),(555,701),(558,711),
                (568,716),(597,717),(614,699),(630,679),
                (641,667),(645,645),(645,520),(634,511)]])
        grid('Trim',list(zip(*rows)),outside=UP)
        for row,side in [(rows[0],-BACK),(rows[-1],BACK)]:face('Trim',row,side)
        disc('Cast',(3540,421*s,701),RIGHT,15,111,15)
    section('Temporary spare','body',(245,0,141))
    c=V((3937,0,593))
    lathe('Tire',c,UP,[(192,-60),(231,-68),(284,-59),(320,-48),(327,-35),
          (327,40),(322,48),(303,57),(255,66),(217,68),(192,57)],65)
    for r in [217,229,253,286,306]:
        ring('Tire flank',c+UP*(66 if r<272 else 57),UP,r,2,57,6)
    lathe('Steel',c,UP,[(211,61),(210,74),(196,72),(183,51),(173,-32),
          (146,-32),(118,31),(69,39),(66,33),(49,29),(49,-9),(196,-61),(199,-61)],40)
    for a,b in circle(165,14):
        disc('Liner',c+V((a,b,-17)),UP,16,16,12,2)
    for a,b in circle(55,5):disc('Rubber',c+V((a,b,32)),UP,9,12,12)
    disc('Trim',c,UP,48,123,21,6)
    disc('Polymer',c+UP*72,UP,42,28,27,5)
    block('Trim',c+UP*86,(32,91,16),6)
    for y in [-377,377]:
        block('Satin',(3930,y,624),(646,99,112),28)
        block('Liner',(3930,y,676),(584,51,23),9)
    tube('Brushed',[(3721,-377,678),(4050,-377,678),(4146,-377,660)],12,9)
    # Scissor jack and screw sit in the foam next to the spare.
    v=V((3986,377,666))
    for s in [-1,1]:
        tube('Steel',[v-BACK*157,v+RIGHT*28*s,v+BACK*157],10)
        disc('Cast',v+RIGHT*28*s,UP,15,27,13)
    disc('Gunmetal',v,BACK,7,411,13)
    for i in range(-22,23):disc('Cast',v+BACK*(7*i),BACK,8,2,9)
    section('Cargo cover','body',(122,0,560))
    center=3520+spec.LOAD_LENGTH/2
    half=spec.LOAD_WIDTH/2-9
    block('Cargo carpet',(center,0,705),(spec.LOAD_LENGTH,half*2,32),13)
    block('Liner',(center,0,689),(spec.LOAD_LENGTH-13,half*2-8,8),3,segs=2)
    disc('Trim',(3520,0,705),RIGHT,14,998,19)
    for s in [-1,1]:
        tube('Trim',[(3526,s*(half-4),720),(4411,s*(half-4),720)],2.2)
        pipe('Thread',[(3538,s*(half-7),721),(4398,s*(half-7),721),(4415,s*465,721)],.74,6)
    block('Trim',(4325,0,721),(76,148,8),4)
    block('Liner',(4324,0,726),(49,108,5),2)
    block('Garnish',(4335,0,728),(15,117,6),2)
    section('Liftgate')
    block('Trim',(4477,0,1076),(69,1112,126),33,(0,-.15,0))
    block('Liner',(4455,0,909),(32,1011,174),15)
    for y in [-453,-182,182,453]:
        disc('Polymer',(4434,y,942),BACK,12,19,12,4)
    for s in [-1,1]:
        block('Trim',(4465,s*416,691),(51,168,54),17)
        block('Liner',(4430,s*416,694),(35,124,38),14)
        tube('Cast',[(4433,s*268,679),(4419,s*274,704),(4423,s*308,704)],6)
    block('Trim',(4428,0,652),(71,97,38),9)
    disc('Chrome',(4391,0,659),RIGHT,9,47,12)


def interior():
    section('Cabin','body')
    block('Carpet',(2387,0,432),(2021,1381,43),18)
    block('Leather',(2862,0,486),(718,263,113),49)
    block('Carpet',(3099,0,529),(534,1229,184),47)
    from seating import chair
    for s,hand in [(-1,'L'),(1,'R')]:
        section('Cabin')
        for x,w in [(1799,526),(2723,445)]:
            block('Rubber',(x,s*387,458),(w,409,12),6)
            block('Carpet',(x,s*387,465),(w-22,387,6),3)
            tube('Vent black',[(x+dx,387*s+dy,468) for dx,dy in rounded(
                [(-w/2+9,-192),(-w/2+9,192),(w/2-9,192),(w/2-9,-192)],35,5)],4.4,6,True)
        # The assist grips follow the molded cantrail in headlining.py.
        armrests(s,hand)
        for row in [0,1]:chair(row,s)
    from center_console import console
    console()
    dash()
    from cockpit import wheel
    wheel()
    luggage()
