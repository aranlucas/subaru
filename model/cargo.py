"""Rear opening, inner quarter garnishes and cargo-area fittings.

Fixed trim is drawn in installed body coordinates. It bridges three panels
with different forming offsets. The painted outer edge is sampled from the
same pressings as the bumper, the D-pillar and the roof.
"""
from geometry import *
from coachwork import fascia, gate_half, tail_top, rear_window

BEAD = 16
LOWER = spec.GATE_LOWER/2+BEAD
WIDEST = spec.GATE_CLEAR/2+BEAD
WELL = spec.LOAD_WIDTH/2


def land(w,z):
    return V(spec.installed('Quarter R',fascia(w,z,0,True)))


def gate(z):
    w=gate_half(z)
    return land(w,z+ease((z-1030)/169)*(tail_top(w)-1199))


def upper(u,t):
    return V(spec.installed('Quarter R',rear_window(u,t)))


def reveal():
    # Work continuously from the middle of the bottom sill, around
    # the passenger side and across the roof header. Paired stations
    # control the changing width of each stamped return.
    section('Rear gate frame')
    pairs=[]
    def rail(press,weather):
        pairs.append((press,V(weather)))
    for w in [0,210,370,487,550,608]:
        # The sill flares outward at the towers and dips below the
        # centre of the scuff plate, following the lip of the bumper.
        rail(land(w,631),(4471,w*.809,676+22*(w/608)**2))
    for z,inside in [
        (634,(4470,529,702)),(641,(4467,566,715)),(654,(4463,593,734)),
        (670,(4459,618,764)),(693,(4457,632,791)),(719,(4455,639,820)),
        (751,(4453,LOWER,851)),(792,(4450,649,884)),(840,(4447,656,923)),
        (885,(4444,661,960)),(930,(4440,664,1006)),(989,(4438,WIDEST,1060)),
        (1038,(4430,666,1111)),(1086,(4417,665,1151)),(1120,(4402,661,1184)),
        (1156,(4385,656,1209))]:
        rail(gate(z),inside)
    # The corner of the lamp lies in front of the gate joint. The D
    # pillar turns along its upper rim towards the side of the car.
    rail(land(934,1157),(4358,655,1233))
    rail(land(1028,1151),(4334,648,1264))
    rail(land(1100,1144),(4306,638,1294))
    rail(upper(1,0),(4272,626,1329))
    # The bulb passes behind the bracket, then bends around the hinge
    # before flattening out under the header. The upper taper follows
    # the outer edge of the weatherstrip in the registered cargo photo.
    for t,inside in [
        (.22,(4223,606,1382)),(.43,(4167,585,1438)),(.65,(4106,561,1496)),
        (.82,(4092,536,1535)),(.93,(4089,508,1559)),(1,(4087,463,1582))]:
        rail(upper(1,t),inside)
    for u,inside in [(.926,(4082,411,1597)),(.85,(4078,337,1602)),
                     (.66,(4077,230,1605)),(.36,(4080,125,1607)),(0,(4081,0,1607))]:
        rail(upper(u,1),inside)
    # A single closed loop avoids the pinched mitres and open ends of
    # four independent rubber strips. Use the same rail for the trim.
    def loop(idx):
        half=[p[idx] for p in pairs]
        return spline(half+[V((p.x,-p.y,p.z)) for p in half[-2:0:-1]],5,True)
    skin,seal=loop(0),loop(1)
    normals=[]
    for i,p in enumerate(seal):
        tangent=seal[(i+1)%len(seal)]-seal[i-1]
        normals.append(V((0,tangent.z,-tangent.y)).normalized())
    # A slimmer rubber section runs over the header and tapers into
    # the full lower bulb before the maximum opening-width station.
    radii=[BEAD-4.6*ease((p.z-1156)/74) for p in seal]
    def line(out,depth):
        return [p+(n*out+BACK*depth)*(r/BEAD) for p,n,r in zip(seal,normals,radii)]
    def press(u,depth,swell=0):
        pts=[]
        for p,q,n in zip(skin,seal,normals):
            # Clearance behind the folded inner skin of the closed gate.
            side=ease((abs(p.y)-511)/139)
            bow=ease((p.z-1164)/185)
            offset=depth*(1-.59*bow)*(.92+.08*side)
            a=mix(p,q,u)-BACK*offset+n*swell
            # Dish the centre of the sill between the fixed bumper
            # seam and the rubber seat. Roll up into the two end cups.
            if q.z<724:
                w=abs(a.y)
                dish=7.75-9.5*min(1,w/500)**2-4*ease((w-445)/67)
                a.z-=dish*ease(u/.1)*(1-ease((u-.5)/.35))*(1-ease((q.z-698)/26))
            pts.append(a)
        return pts
    pressing=[press(v,d,h) for v,d,h in [
        (0,1,0),(.006,11,-.3),(.024,33,-.5),(.051,57,-1.4),(.109,78,-2.5),
        (.158,80,-3.2),(.25,70,-2),(.49,53,0),(.71,41,0),(.80,33,1),
        (.86,22,1.7),(.91,19,1.1),(.982,16,0),(1,12,0)]]
    grid('Crystal White Pearl',pressing,True,outside=BACK)
    strut_plates(pressing)
    # The pinchweld behind the bulb, inner return, twin rubber lips and
    # compressible tubular seal are different sections of the same loop.
    grid('Satin',[line(d,x) for d,x in [(20,-43),(11,-16),(7,-12),(6,1)]],True)
    grid('Trim',[line(d,x) for d,x in [(-3,-79),(-7,-51),(-13,-37),(-14,-19),(-12,-3)]],True)
    tube('Weatherstrip',seal,radii,18,True)
    tube('Rubber',line(15.1,3),3.1,9,True)
    tube('Satin',line(-10.1,11.7),2.1,9,True)
    tube('Rubber',line(-14.4,-8),2,8,True)
    upper_lining(seal,normals)
    # Inner scuff plate rolls from the cargo floor over the striker.
    deck=[]
    for x,z in [(4329,704),(4353,717),(4372,spec.LIFTOVER),(4416,spec.LIFTOVER),
                (4437,718),(4450,710),(4457,699),(4457,672)]:
        row=[]
        for y in seq(88,-603,603):
            pocket=ease((112-abs(y))/39)*ease((x-4364)/18)*ease((4454-x)/19)
            row.append(V((x,y,z+13*(y/603)**4-14*pocket)))
        deck.append(row)
    grid('Satin',deck,outside=UP)
    for i in [0,-1]:
        face('Trim',[row[i] for row in deck])
    for sign in [-1,1]:
        for dx in [0,19]:
            tube('Trim',[(4377+dx,sign*y,spec.LIFTOVER+13*(y/603)**4)
                         for y in seq(28,128,551)],1.45,7)
    block('Liner',(4414,0,706),(53,158,11),5)
    block('Steel',(4414,0,712),(34,99,4),1.8)
    pipe('Machined',[(4411,-26,710),(4411,-26,727),(4411,-20,732),
                     (4411,20,732),(4411,26,727),(4411,26,710)],4.3,12)
    for sign in [-1,1]:
        stop=V((4491,sign*651,717))
        axis=V((.84,sign*.123,.536)).normalized()
        # Dished seats for the two rubber overtravel stops.
        lathe('Grip',stop,axis,[(24,-45),(24,-1),(22,3),(18,5),
              (16,4),(15,1),(13,-1),(3,-1),(0,-1)],32,False,True)
        ring('Handle',stop+axis*2,axis,16.5,1.3,31,7)
        disc('Grip',stop,axis,13.6,2,28,.63)
        lamp_trim(sign,seal)
        side_lining(sign,seal)
    header(seal)
    shade()


def upper_lining(seal,normals):
    # At the top of the lamp cover the charcoal quarter panel changes
    # to a pale moulding. Sweep the same cross-section around the roof
    # corners to keep the leading edge tucked behind the rubber bead.
    rail=[(p,n) for p,n in zip(seal,normals) if p.z>1176]
    def point(p,n,w,d):
        overhead=ease((p.z-1491)/101)
        run=ease((p.z-1175)/35)
        width=mix(4,w*(1+.28*overhead),run)
        return p-n*width-BACK*(d+5*overhead)
    def row(w,d):
        return [point(p,n,w,d) for p,n in rail]
    profile=[(7,18),(10,10),(13,9),(23,11),(26,14),
             (27,18),(27,24),(28,44),(31,65),(32,89),(23,115),(4,131)]
    rows=[row(w,d) for w,d in profile]
    grid('Upper quarter trim',rows[:7],outside=BACK)
    grid('Headliner',rows[6:],outside=BACK)
    for i in [0,-1]:
        face('Upper quarter trim',[r[i] for r in rows])
    # The roof finisher butts into the quarter trim on both sides.
    for s in [-1,1]:
        i=min(range(len(rail)),key=lambda k:abs(rail[k][0].y-s*433))
        tube('Headliner',[r[i] for r in rows[1:-1]],1.13,7)


def lamp_trim(sign,seal):
    """Moulded infill over the lamp pocket, with a flush service flap."""
    section('Lamp surround '+('R' if sign>0 else 'L'))
    # Sample the inner rail on the nearly vertical part of the seal.
    edge=sorted((p.z,p) for p in seal if p.y>602 and 862<p.z<1310)
    def inside(z):
        a=curve([(h,p.x) for h,p in edge],z)
        b=curve([(h,p.y) for h,p in edge],z)
        return V((a-7,b+3,z))
    def outside(z):
        # Return around the red and clear chambers and beneath the
        # shoulder. The sharp horizontal break sits below the bulb.
        x=curve([(921,4474),(950,4479),(1018,4471),(1061,4464),
                 (1112,4455),(1171,4441),(1206,4419),(1235,4357)],z)
        y=curve([(921,777),(950,785),(1018,788),(1094,793),
                 (1184,791),(1209,782),(1235,742)],z)
        return V((x,y,z))
    def surface(u,t):
        z=mix(921+3*u,1234-29*ease((u-.58)/.369),t)
        p=mix(inside(z),outside(z),u)
        p.x-=14*ease((u-.69)/.23)*(1-ease((u-.96)/.04))
        p.x+=5*sin(pi*u)-6*ease((z-1057)/62)
        p.y*=sign
        return p
    ts=seq(34)
    us=seq(22)
    rows=[[surface(u,t) for u in us] for t in ts]
    grid('Garnish',rows,outside=BACK)
    for side in [0,-1]:
        wall=[row[side] for row in rows]
        grid('Garnish',[wall,[p-BACK*58 for p in wall]])
        ledge=rows[side]
        grid('Garnish',[ledge,[p-BACK*61 for p in ledge]])
        tube('Liner',ledge,1.7,7)
    # The narrow side return seats behind the fixed lamp's parting wall.
    grid('Trim',[[surface(u,t)+BACK*d+RIGHT*sign*dy for t in ts] for u,d,dy in
         [(.79,1,0),(.86,4,0),(.94,6,1),(1,6,2),(1,2,11),(1,-29,9)]])
    q=surface(.45,.291)
    q.x+=1
    block('Gap',q,(5,33,46),2.4)
    block('Polymer',q+BACK*2,(5,28,41),2.31)
    block('Trim',q+BACK*4,(3,24,37),1.4)
    block('Liner',q+BACK*5+UP*12,(4,19,7),1.6)
    block('Satin',q+BACK*7+UP*9,(3,18,4),1.46)
    for dz in [-9,-5,-1]:
        block('Garnish',q+BACK*5.7+UP*dz,(1.65,14,1.43),.66)


def side_lining(sign,seal):
    section('Rear gate frame')
    # The wide opening narrows to the wheel housings inside the luggage
    # bay. Carry the return all the way under the side-window garnish.
    pts=[V((p.x,p.y,p.z)) for p in seal if p.y>359 and p.z<1583]
    def point(p,t):
        z=p.z
        upward=ease((z-1136)/144)
        lower=ease((z-695)/112)
        end=curve([(698,478),(745,568),(843,619),(1015,636),(1165,644),
                   (1314,608),(1451,541),(1549,479),(1584,389)],z)
        x=p.x-8-t*(261-116*upward)
        y=mix(p.y-4,end,t)-(16+7*lower)*sin(pi*t)*ease((p.y-376)/225)
        return V((x,y*sign,z))
    for rising,mat in [(False,'Load liner'),(True,'Headliner')]:
        steps=[p for p in pts if (p.z>1182 if rising else p.z<1198)]
        grid(mat,[[point(p,t) for p in steps] for t in seq(15)],outside=-RIGHT*sign)
    # Formed wheelhouse bags and vents. The innermost face maintains the
    # published clear width, right down to the carpeted load floor.
    edge=[(3372,744),(3381,888),(3442,925),(3508,996),(3716,1013),
          (3826,969),(3940,883),(4016,768),(4048,701)]
    loops=[]
    for y,offset in [(706,33),(649,30),(602,26),(WELL+20,16),(WELL+6,8),(WELL,0)]:
        points=spline([(x,y*sign,z+offset) for x,z in edge],6)
        loops.append(points+[V((4040,y*sign,676)),V((3372,y*sign,676))])
    grid('Load liner',loops,True)
    face('Load liner',loops[-1],-RIGHT*sign)
    block('Load liner',(3896,sign*674,910),(904,115,474),56,segs=6)
    # Close the narrow return behind each wheel bag and tuck the
    # carpet into the bottom edge with a radiused scuff strip.
    grid('Cargo carpet',[[V((x,y*sign,z)) for x in seq(31,3470,4390)]
         for y,z in [(529,707),(537,719),(547,723),(601,723),(618,728),(632,752)]],outside=UP)
    tube('Load liner',[(x,sign*617,746) for x in seq(22,3972,4255)],5)
    for z in range(862,969,14):
        block('Liner',(4120,sign*617,z),(164,8,5),2.2,segs=2)
    block('Trim',(3988,sign*611,1061),(128,16,59),7)
    if sign<0:
        block('White',(3988,sign*603,1061),(102,8,42),3.5)
        for x in range(3945,4035,8):
            block('Porcelain',(x,sign*598,1061),(2,2,40),.75)
    else:
        disc('Satin',(3988,sign*600,1061),RIGHT,20,14,24,3)
        lettering('Thread','12V',lambda a,b,h:(3988+a*23,sign*(592-h),1061+b*9))
    for x in [3550,4167]:
        block('Trim',(x,sign*516,722),(62,46,12),4)
        ring('Machined',(x,sign*516,727),UP,14,2.4,22,7)
    # Inner trim follows the tapered D-pillar to the top of the roof.
    trim=[]
    for t in seq(31):
        p=upper(1,t)
        inner=V((p.x-109,p.y-84,p.z-12))
        trim.append([V((v.x,v.y*sign,v.z)) for v in
            [p-BACK*2-RIGHT*3,p-BACK*14-RIGHT*26,inner,inner-BACK*54,inner-BACK*85+RIGHT*67]])
    grid('Headliner',[[V((p.x-56,p.y-sign*23,p.z)) for p in row] for row in trim])


def strut_plates(pressing):
    # Project each stamped mounting foot onto the rain channel.
    # The fastening tabs sit flush while a pair of folded ribs carries
    # the ball pin out to its specified span on the body.
    from mathutils.bvhtree import BVHTree
    frame=sections['Rear gate frame']
    start_face=len(frame.polygons)
    w=len(pressing[0])
    shell=BVHTree.FromPolygons([p for row in pressing for p in row],
        [(k,k+1,k+1+w,k+w) for i in range(len(pressing)-1)
         for k in range(i*w,(i+1)*w-1)])
    for s in [-1,1]:
        q=V(spec.installed('Luggage tub',spec.handed(spec.STAY_BRACKET,s)))
        def surface(u,v,d=0):
            # A tapered outer ear leaves room for the overhanging
            # corner of the gate at three quarters of the way up.
            relief=4.5*ease((v+31)/37)*ease((u+6)/19)
            start=q+V((260,s*(35+u-.471*v-relief),v-24))
            p=shell.ray_cast(start,-BACK)[0]
            assert p is not None, 'Strut tab missed the D-pillar'
            return p+BACK*d
        edge=rounded([(-14,-59),(14,-59),(14,58),(-14,58)],11,6)
        outline=densify(edge,7,True)
        levels=[[surface(u*k,v*k,d) for u,v in outline] for k,d in
                [(1,-1.5),(1,3),(.95,5),(.87,5.5)]]
        grid('Garnish',levels,True)
        top=levels[-1:]
        for k in [.76,.65,.54,.43,.32,.21,.10]:
            top.append([surface(u*k,v*k,5.5) for u,v in outline])
        grid('Garnish',top,True)
        face('Garnish',top[-1],BACK)
        for v in [-45,44]:
            p=surface(0,v,5)
            axis=(surface(1,v)-surface(-1,v)).cross(surface(0,v+1)-surface(0,v-1)).normalized()*s
            disc('Trim',p,axis,10,4,22,1)
            bolt(p+axis*2,axis,6,'Garnish')
        # Fold a hollow saddle out of the plate. Keep the pivot at
        # the same point used by the telescoping linkage in Three.js.
        rows=[]
        for v in seq(8,-25,26):
            root=surface(0,v,4)
            end=q+V((0,s*25,(v-14)*.52))
            k=ease((v+25)/34)
            nose=mix(root,end,.14+.86*k)
            rows.append([root-RIGHT*9,root-RIGHT*5,nose-RIGHT*6,
                         nose+RIGHT*6,root+RIGHT*5,root+RIGHT*9])
        grid('Garnish',rows)
        for row in (rows[0],rows[-1]):face('Garnish',row[1:-1])
        disc('Garnish',q+RIGHT*s*25,RIGHT,12,14,28,1.6)
        disc('Cast',q+RIGHT*s*14,RIGHT,9,37,24,2)
        oval('Trim',q,(12,13,12))
    check_swing(frame,start_face)


def check_swing(frame,start_face):
    """Keep the folded gate corners clear of both fixed stay plates."""
    from math import radians
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    gate=sections['Liftgate']
    _,hinge,_,swing=motion.HINGES['Liftgate']
    center=V(spec.installed('Liftgate',hinge))
    shell=BVHTree.FromPolygons([V(spec.installed('Liftgate',p))-center
                                for p in gate.vertices],gate.polygons)
    tabs=frame.polygons[start_face:]
    first=min(min(face) for face in tabs)
    faces=[tuple(i-first for i in face) for face in tabs]
    points=[V(p)-center for p in frame.vertices[first:]]
    # Invert the motion onto the smaller pair of brackets so the
    # spatial index for the entire gate only needs building once.
    for angle in seq(1+round(swing),0,swing):
        rotate=Matrix.Rotation(radians(angle),3,'Y')
        fixed=BVHTree.FromPolygons([rotate@p for p in points],faces)
        assert not shell.overlap(fixed), f'Liftgate touches a stay plate at {angle:g} degrees'


def header(seal):
    section('Rear gate frame')
    line=sorted([p for p in seal if p.z>1541],key=lambda p:p.y)
    grid('Headliner',[[p+V((x,0,z)) for p in line] for x,z in
          [(-4,3),(-19,-24),(-37,-42),(-60,-54),(-145,-55),(-177,-37)]],outside=-UP)
    # Body hinge leaves and the transverse pins share the actual pivot.
    hinge=V(spec.installed('Liftgate',motion.pivot('Liftgate')))
    # Stiffening channel across the underside of the roof. The two
    # corrugated harness boots are animated between these grommets.
    for sign,(fixed,moving) in zip([-1,1],spec.GATE_LOOMS):
        center=V(fixed)
        disc('Rubber',center,BACK,20,24,24,3)
        ring('Garnish',center+BACK*6,BACK,16,2.7,27,7)
        p=hinge+RIGHT*sign*367
        block('Grip',p+V((-19,0,11)),(63,91,14),5)
        for w in [-29,29]:
            block('Grip',p+V((-18,w,-1)),(49,6,24),2.9)
            bolt(p+V((-24,w,12)),UP,6,'Chrome')
        disc('Machined',p,RIGHT,8,76,24,1.7)
        for j in [-1,1]:
            disc('Grip',p+RIGHT*34*j,RIGHT,11.5,8,24,2)
        # Hinged leaf attaches to a formed recess under the rear header.
        section('Liftgate')
        q=V(motion.pivot('Liftgate'))+RIGHT*sign*367
        for w in [-26,26]:
            tube('Machined',[q+RIGHT*w,q+V((22,w,-4)),q+V((46,w,-16))],5.5,10)
        block('Grip',q+V((43,0,-16)),(12,73,37),5)
        disc('Grip',q,RIGHT,11,46,24,2)
        disc('Rubber',moving,UP,21,23,28,3)
        ring('Garnish',V(moving)-UP*7,UP,18,3,27,8)
        section('Rear gate frame')


def shade():
    # The Cars.com cargo photograph shows the retractable shade rolled
    # up, with its pull handle and stiffened leading flap hanging down.
    section('Cargo shade','body',(111,0,371))
    block('Garnish',(3574,0,1191),(78,1250,57),25,segs=6)
    disc('Trim',(3583,0,1192),RIGHT,29,1259,32,3)
    for sign in [-1,1]:
        block('Satin',(3569,sign*626,1200),(103,58,89),19)
        block('Trim',(3610,sign*615,1193),(64,38,40),9)
        disc('Polymer',(3638,sign*601,1196),BACK,11,17,24,3)
    def flap(u,v):
        # Raised corners roll inward as the pull bar hangs off the spool.
        y=u*(612-13*v)
        x=3618+38*v+8*sin(pi*v)
        z=1198-142*v+(.53*v+.47*v*v)*(17*u*u+112*abs(u)**8)+18*v*exp(-(u/.18)**2)-5*(1-u*u)
        return V((x,y,z))
    us=seq(90,-1,1)
    grid('Parcel fabric',[[flap(u,t) for u in us] for t in seq(18)],outside=BACK)
    tube('Trim',[flap(u,1) for u in us],3.1,8)
    tube('Satin',[flap(u,0) for u in us],5.2,8)
    block('Liner',(3662,0,1073),(11,163,24),5)
    block('Trim',(3667,0,1076),(12,158,20),5)
    block('Garnish',(3675,0,1078),(6,125,8),2.5)
    # A second stiffener and the three tether covers are visible from
    # the liftgate. Keep each tether on its own folding seatback.
    block('Garnish',(3550,0,1014),(52,1222,25),12)
    for sign in [-1,1]:
        disc('Trim',(3550,sign*600,1014),RIGHT,21,42,20,3)
        block('Liner',(3580,sign*603,1012),(23,29,24),4)
    for y in [-370,28,370]:
        section('Rear seatback '+('R' if y>-125 else 'L'))
        q=V((3432,y,934))
        block('Liner',q,(14,66,71),7,(0,.158,0))
        block('Garnish',q+BACK*6,(8,52,57),4,(0,.158,0))
        block('Trim',q+BACK*10-UP*3,(7,45,43),3,(0,.158,0))
        block('Gap',q+BACK*13+UP*18,(5,32,8),2)
        tube('Handle',[q+V((15,y,z)) for y,z in
             [(-8,-7),(-7,2),(0,7),(7,2),(8,-7),(-8,-7)]],.91,6)
    section('Rear seatback R')
    block('Carpet',(3394,-109,969),(32,28,479),11,(0,.158,0))
    # A flexible lower carpet bridge covers the seat pivots.
    section('Rear gate frame')
    grid('Cargo carpet',[[V((x,y,z+2*(y/537)**4)) for y in seq(24,-546,546)]
        for x,z in [(3413,814),(3431,771),(3447,748),(3469,732),(3496,724),
                    (3519,721),(3525,720),(3528,701),(3522,687),(3401,677)]],outside=UP)
