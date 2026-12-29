"""Forester 17-inch pressed wheel and clip-on face.

The five fold lines, different inner and outer radii, air openings, valve
notch and inset centre medallion follow the 28811SJ000 cover. The five lugs
remain on the metal wheel when the trim is pulled off.
"""
from math import asin
from geometry import *
from rolling import radial, flange, barrel, WHEEL_SEAT, STUD_ANGLES, PITCH_RADIUS

VALVE_RADIUS = 204
VALVE_ANGLE = .248
FACE_SCALE = 1.092


def steel(c,n):
    barrel(c,n)
    ring('Gunmetal',c+n*98,n,221,1.4,96,6)
    flange('Wheel Black',c,n,85,WHEEL_SEAT,77,28.05,9.7)
    lathe('Wheel Black',c,n,[(70,71),(85,75),(104,91),(126,95),(139,91),
                             (143,87),(128,85),(110,83),(90,65),(75,63)],72)
    lathe('Wheel Black',c,n,[(175,68),(188,52),(199,48),(199,30),(190,38),(172,59)],72)
    for a in STUD_ANGLES:
        p=c+radial(a,PITCH_RADIUS)
        ring('Gunmetal',p+n*77,n,15.2,2.5,24,7)
    for k in range(15):
        b=k*tau/15-pi/2
        def arch(a,r,depth):
            return c+n*depth+radial(a+b,r)
        edge=[]
        for a,r in rounded([(-.079,138),(-.074,148),(-.063,165),(-.047,176),
                            (.047,176),(.063,165),(.074,148),(.079,138)],.009,3):
            edge.append(arch(a,r,92-.585*(r-131)))
        tube('Wheel Black',edge,3.2,7)
        rows=[]
        for r,d,w in [(131,94,.083),(140,90,.078),(150,84,.072),(164,75,.063),(178,65,.045),(190,49,.041)]:
            rows.append([arch(a,r,d) for a in seq(6,w,tau/15-w)])
        grid('Wheel Black',rows,outside=n)
        for j in [0,-1]:
            path=[row[j] for row in rows]
            grid('Gunmetal',[path,[p-n*4 for p in path]])
    # Valve stem faces the access hole in the trim.
    a=-pi/2+n.y*VALVE_ANGLE
    p=c+radial(a,VALVE_RADIUS)
    cylinder('Rubber',p+n*66,p+n*118,5,12)
    disc('Rubber',p+n*115,n,6.1,9,16,1.4)
    for d in [112,114,116]:
        ring('Trim',p+n*d,n,6,1,16,6)


def wheel_cover(c,n):
    # Front surface, radius and relief measured from the plane of the
    # wheel. Each opening has a folded edge with a 4 mm moulded return.
    def at(a,r,depth):
        # The plastic face laps over the rolled steel flange. The bead
        # seat and brake/hub geometry keep the 17-inch wheel diameter.
        return c+radial(a,r*FACE_SCALE)+n*depth
    plate='Wheel cover'
    lathe(plate,c,n,[(221,98),(231,103),(239,105),(241.4,107),(240,109),
                    (236,110),(232,111),(218,112),(216,109),(220,103)],144)
    lathe(plate,c,n,[(16,105),(29,106),(31,114),(26,113),(23.5,111),(21,109)],64)
    # The pattern alternates deep triangular pockets and wide polished
    # spokes. Each spoke has its own ridge tapering from the centre.
    for k in range(5):
        a=k*tau/5-pi/2+n.y*VALVE_ANGLE
        for sign in [-1,1]:
            def f(r,deg,h):
                return at(a+sign*deg*pi/180,r,h)
            def line(row):
                return [f(*p) for p in row]
            pocket=[(88,0,103),(91,6.3,102),(103,11.8,101),(131,15.2,98),
                    (149,16.6,94),(158,15.3,92),(164,11.4,92),(163,5,91),(162,0,91)]
            ridge=[(41,0,120),(48,12,119),(78,16.2,117),(114,19,118),
                   (172,22.4,120),(202,21.6,118),(203,14,117),(168,6.4,113),(168,0,113)]
            reveal=[(32,0,117),(37,14,117),(72,19,114),(108,22.6,114),
                    (178,25.5,115),(208,23.6,113),(210,13,112),(174,6.1,108),(174,0,107)]
            margin=[(27,0,112),(29,16,111),(69,20,112),(107,23.6,111),
                    (180,26.6,111),(211,24.3,111),(212,12,111),(177,5.9,109),(177,0,108)]
            lip=line(pocket)
            shadows=[p-n*5 for p in lip]
            grid('Brushed',[lip,shadows])
            grid('Alloy',[lip,line(ridge)],smooth=False,outside=n)
            grid(plate,[line(ridge),line(reveal)],smooth=False,outside=n)
            grid('Brushed',[line(reveal),line(margin)],smooth=False,outside=n)
            tube('Machined',line(ridge)[1:7],1.2,6)
            tube('Wheel Black',shadows,1.5,6)
            # Sweep to the middle of the adjacent spoke. The matching
            # halves meet on the same radial and form a rounded arris.
            middle=[(27,0,112),(27,36,113),(77,36,118),(122,36,118),
                    (182,36,116),(209,36,111),(214,12,110),(214,5.8,110),(214,0,110)]
            piece=line(margin[:6])
            ridge_tip=line(middle[:6])
            grid(plate,[piece,[mix(u,v,.27)+n*3 for u,v in zip(piece,ridge_tip)],ridge_tip],outside=n)
            # One aperture for the dust cap at the bottom of the wheel.
            edge=[(211,24.3,111),(212,12,111),(177,5.9,109),(177,0,108)]
            bound=[(214,24.3,111),(214,12,111),(214,5.9,111),(214,0,111)]
            if k:
                grid(plate,[line(edge),line(bound)],outside=n)
            else:
                # Cut a semicircle in each half. The rubber stem stays
                # with the wheel when the cover moves away.
                cutout=10.0
                end=asin(cutout/VALVE_RADIUS)
                lower,upper=[],[]
                for t in seq(10,0,pi/2):
                    angle=end*sin(t)
                    center=VALVE_RADIUS*cos(angle)
                    half=sqrt(max(0,cutout**2-(VALVE_RADIUS*sin(angle))**2))
                    lower.append((angle*180/pi,center-half))
                    upper.append((angle*180/pi,center+half))
                inside=line([(177,d,109) for d,_ in lower])
                outside=line([(214,d,111) for d,_ in upper])
                low=line([(r/FACE_SCALE,d,109) for d,r in lower])
                high=line([(r/FACE_SCALE,d,109) for d,r in upper])
                grid(plate,[inside,low],outside=n)
                grid(plate,[high,outside],outside=n)
                grid(plate,[line(edge[:3])+[inside[-1]],
                            line(bound[:3])+[outside[-1]]],outside=n)
                path=low+high[-2::-1]
                grid('Wheel Black',[path,[p-n*5 for p in path]])
        for sg in [-1,1]:
            tube('Steel',[at(a+sg*.44,r,100) for r in [184,193,209]],2.5,5)
    # Lower valve recess. The black rubber cap projects through the well.
    hole=c+radial(-pi/2+n.y*VALVE_ANGLE,VALVE_RADIUS)
    ring('Brushed',hole+n*110,n,10.7,.8,32,6)
    ring(plate,hole+n*111,n,12.2,1.05,32,7)
    disc(plate,c+n*109,n,22.9,7,48,2)
    ring('Brushed',c+n*112,n,22.1,1.25,48,7)
    tube('Machined',[c+n*113+V((x,0,z)) for x,z in circle(17,38,9)],1,6,True)
    for x,z,s in [(-6,2,6),(6,4,3),(10,.5,3),(3,-1,3),(-3,-4,3),(8,-4,3)]:
        p=c+n*113+V((x,0,z))
        face('Brushed',[p+V((-n.y*dx*s,0,dz*s)) for dx,dz in [(1,0),(.17,.18),(0,.77),(-.17,.18),
                (-1,0),(-.17,-.18),(0,-.77),(.17,-.18)]],n)
