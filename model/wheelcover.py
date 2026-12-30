"""Forester 17-inch pressed wheel and clip-on face.

The five flat blades, stepped pocket borders, notched rim, vents, valve hole
and plain centre cap follow the 28811SJ000 cover. The five lugs
remain on the metal wheel when the trim is pulled off.
"""
from math import asin
from geometry import *
from rolling import radial, flange, barrel, WHEEL_SEAT, STUD_ANGLES, PITCH_RADIUS

VALVE_RADIUS = 204
VALVE_ANGLE = .248


def steel(c,n):
    barrel(c,n)
    ring('Gunmetal',c+n*98,n,221,1.4,96,6)
    flange('Wheel Black',c,n,85,WHEEL_SEAT,77,28.05,9.7)
    # A single pressed disc turns outwards to a rolled crown under
    # the trim, then drops into the barrel. Sixteen oval vents pierce
    # the sloped land, each with a narrow pressed-in return.
    lathe('Wheel Black',c,n,[(70,71),(79,74),(84,78),(90,83),(101,88),
          (114,92),(122,92.5),(129,91),(134,88),(137,83),(139,81),
          (142,80),(144,78),(141,76),(134,78),(128,86),(110,86),(91,79),(75,66)],96)
    lathe('Wheel Black',c,n,[(182,61),(188,55),(194,51),(199,48),(199,37),(188,43),(179,57)],96)
    for a in STUD_ANGLES:
        p=c+radial(a,PITCH_RADIUS)
        ring('Gunmetal',p+n*77,n,15.2,2.5,24,7)
    count=16
    step=tau/count
    profile=[(141,78),(147,74),(156,68),(165,65),(177,63),(183,60)]
    # Place the valve midway between successive cutouts.
    start=-pi/2+n.y*VALVE_ANGLE-step/2
    for k in range(count):
        a=start+step*k
        def press(theta,r,offset=0):
            return c+radial(a+theta,r)+n*(curve(profile,r)+offset)
        rows=[]
        edge=[]
        section_rows=[(141,0),(146,0)]+[(156+9.5*sin(q),asin(11.8*cos(q)/156))
                  for q in seq(12,-pi/2,pi/2)]+[(171,0),(178,0),(183,0)]
        for r,span in section_rows:
            rows.append([press(x,r) for x in seq(7,span,step-span)])
        grid('Wheel Black',rows,outside=n)
        for q in seq(24)[:-1]:
            r=156+9.5*sin(tau*q)
            x=asin(11.8*cos(tau*q)/156)
            edge.append(press(x,r))
        tube('Wheel Black',edge,1.25,5,True)
        grid('Wheel Black',[edge,[p-n*4 for p in edge]],True)
    # Valve stem faces the access hole in the trim.
    a=-pi/2+n.y*VALVE_ANGLE
    p=c+radial(a,VALVE_RADIUS)
    cylinder('Rubber',p+n*66,p+n*118,5,12)
    disc('Rubber',p+n*115,n,6.1,9,16,1.4)
    for d in [112,114,116]:
        ring('Trim',p+n*d,n,6,1,16,6)


def polar(r,deg):
    """Point on the face: X across the pocket, Y out along its centreline."""
    return V((r*sin(deg*pi/180),r*cos(deg*pi/180),0))


def parallel(path,distance):
    """Offset an open outline towards the blade and rim.

    The first point slides along the blade axis and the last one along the
    pocket centreline, so mirrored halves still meet edge to edge.
    """
    out=[]
    for i,p in enumerate(path):
        legs=[(path[j+1]-path[j]).normalized() for j in (i-1,i) if 0<=j<len(path)-1]
        normals=[V((u.y,-u.x,0)) for u in legs]
        if i==0:
            axis=p.normalized()
            shift=axis*(distance/axis.dot(normals[0]))
        elif i==len(path)-1:
            shift=V((0,distance/normals[0].y,0))
        else:
            m=(normals[0]+normals[1]).normalized()
            shift=m*(distance/max(.5,m.dot(normals[0])))
        out.append(p+shift)
    return out


def subdivide(row,count):
    return [mix(a,b,t) for a,b in zip(row,row[1:]) for t in seq(count)[:-1]]+[row[-1]]


# Half of one pocket, traced from a square-on photograph of a loose cover.
# Radii are millimetres and angles are degrees from the pocket centreline.
# The neighbouring blade is centred on 36 degrees. The two outlines have
# matching stations: around the hub, out along the blade, then the notch.
VENT=[(96,0),(96.6,4),(98,8.5),(101,13),(105,16.6),(111,19.2),(122,20.4),
      (148,19.4),(166,17.6),(177,15.6),(175.5,8.8),(171,5.8),(171,0)]
WALL=[(27,0),(27,18),(27,36),(43,36),(58,36),(63,26.4),(84,25.2),
      (120,24.7),(170,24.7),(211,23.2),(205,12.6),(189,9),(189,0)]
WALL_DEPTH=[111.5,111.5,111.5,111.3,111,111,111,110.8,109.4,106.8,105.8,105.3,105.3]
TIP=4  # the blade starts here. Earlier stations lie on the open hub floor
RIM=229


def wheel_cover(c,n):
    plate='Wheel cover'
    lathe(plate,c,n,[(221,98),(231,103),(239,105),(241.4,107),(240,109),
                    (236,110.6),(232,111.3),(RIM,111.4),(219,108.5),(216,106),(219,101)],144)
    # The blades are broad and almost flat, falling gently to the rim and
    # more steeply over the last few centimetres to their blunt tips.
    crown=[(48,112.4),(62,114.6),(76,117.6),(95,118.6),(140,117.6),(195,114.6),(RIM,111.4)]
    steps=4
    for k in range(5):
        centre=k*tau/5-pi/2+n.y*VALVE_ANGLE
        wall=[polar(*q) for q in WALL]
        if k==0:
            # The rim lands on a boss around the valve in one pocket.
            wall[-2:]=[polar(182,9),polar(182,0)]
        lip=subdivide([polar(*q) for q in VENT],steps)
        edge=subdivide(wall,steps)
        heights=subdivide(WALL_DEPTH,steps)
        def vent_depth(p):
            return 97.5-3*ease((p.length-96)/76)
        for sign in [-1,1]:
            def place(p,depth):
                return c+radial(centre+sign*atan2(p.x,p.y),p.length)+n*depth
            def top(row):
                return [place(p,curve(crown,p.length)) for p in row]
            cut=[place(p,vent_depth(p)) for p in lip]
            grid('Brushed',[cut,[p-n*4 for p in cut]])
            # Roll over the moulded lip of the vent. The floor then rises
            # towards the hub and climbs steeply beside each blade.
            floor=[]
            for t,h in [(0,0),(.07,.03),(.18,.13),(.36,.33),(.58,.58),(.8,.82),(1,1)]:
                floor.append([place(mix(p,q,t),mix(vent_depth(p),z,h)-1.2*sin(pi*t)*ease((q.length-80)/60))
                              for p,q,z in zip(lip,edge,heights)])
            grid(plate,floor,outside=n)
            # A fine stepped border follows the blade and the notched rim.
            shoulder=wall[TIP:]
            levels=heights[TIP*steps:]
            line=[subdivide(parallel(shoulder,d),steps) for d in (1.8,7.6,10.4)]
            wire=[place(p,z) for p,z in zip(edge[TIP*steps:],levels)]
            bead=[place(p,z+1.7) for p,z in zip(line[0],levels)]
            groove=[place(p,min(z+2.6,curve(crown,q.length)-1.4))
                    for p,q,z in zip(line[1],line[2],levels)]
            face_edge=line[2]
            grid('Alloy',[wire,bead],smooth=False,outside=n)
            grid(plate,[bead,groove],smooth=False,outside=n)
            grid('Brushed',[groove,top(face_edge)],smooth=False,outside=n)
            # Fill the blade across to its axis, then out to the rim.
            corner=max(range(len(face_edge)),key=lambda j:face_edge[j].length)
            flank=face_edge[:corner+1]
            axis=[polar(p.length,36) for p in flank]
            grid(plate,[top([mix(p,q,t) for p,q in zip(flank,axis)]) for t in seq(5)],outside=n)
            head=[mix(axis[-1],flank[-1],t) for t in seq(6)]
            def to_rim(row):
                return [p.normalized()*RIM for p in row]
            grid(plate,[top(head),top(to_rim(head))],outside=n)
            land=face_edge[corner:]
            if k==0:
                # The valve hole is a true opening through the rim land.
                hole=11.5
                inner,last=land[-steps-1],land[-1]
                row=[p for p in land if p.x>hole]+[mix(last,inner,hole/inner.x)]
                # Share the station at the widest point of the hole.
                t=(VALVE_RADIUS-row[-1].y)/(sqrt(RIM*RIM-hole*hole)-row[-1].y)
                middle=[mix(p,q,t) for p,q in zip(row,to_rim(row))]
                middle[-1]=V((hole,VALVE_RADIUS,0))
                far_row=to_rim(row)
                far_row[-1]=V((hole,sqrt(RIM*RIM-hole*hole),0))
                grid(plate,[top(row),top(middle),top(far_row)],outside=n)
                arc=[(hole*cos(a),hole*sin(a)) for a in seq(12,0,pi/2)]
                near=[mix(last,inner,x/inner.x) for x,_ in arc]
                low=[V((x,VALVE_RADIUS-y,0)) for x,y in arc]
                high=[V((x,VALVE_RADIUS+y,0)) for x,y in arc]
                far=[V((x,sqrt(RIM*RIM-x*x),0)) for x,_ in arc]
                grid(plate,[top([mix(p,q,t) for p,q in zip(near,low)]) for t in seq(4)],outside=n)
                grid(plate,[top([mix(p,q,t) for p,q in zip(high,far)]) for t in seq(4)],outside=n)
                # Turn the edge of the hole inwards.
                bore=top(low[::-1]+high[1:])
                grid('Wheel Black',[bore,[p-n*6 for p in bore]])
            else:
                grid(plate,[top(land),top(to_rim(land))],outside=n)
    hole=c+radial(-pi/2+n.y*VALVE_ANGLE,VALVE_RADIUS)
    ring(plate,hole+n*112.4,n,12.4,1.2,36,8)
    # A plain domed cap covers the centre. The six-star oval is moulded in
    # the same silver and reads only from its shallow relief.
    disc(plate,c+n*110,n,25.5,8,48,2.6)
    ring('Brushed',c+n*110.6,n,26.6,.9,48,6)
    tube(plate,[c+n*114.1+V((x,0,z)) for x,z in circle(15,38,9)],.9,6,True)
    for x,z,s in [(-6,2,5),(5,3.6,2.4),(9.5,.5,2.4),(3,-1,2.4),(-3,-4,2.4),(7.5,-3.8,2.4)]:
        p=c+n*114.35+V((-n.y*x,0,z))
        face('Brushed',[p+V((-n.y*dx*s,0,dz*s)) for dx,dz in [(1,0),(.17,.18),(0,.77),(-.17,.18),
                (-1,0),(-.17,-.18),(0,-.77),(.17,-.18)]],n)
