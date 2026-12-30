"""Rear opening, inner quarter garnishes and cargo-area fittings.

Fixed trim is drawn in installed body coordinates. It bridges three panels
with different forming offsets. The painted outer edge is sampled from the
same pressings as the bumper, the D-pillar and the roof.
"""
from geometry import *
from coachwork import (fascia,header_edge,lamp_seat,lamp_shoulder,
                       rear_brow,rear_window,tail_top)

BEAD = 16
LOWER = spec.GATE_LOWER/2+BEAD
WIDEST = spec.GATE_CLEAR/2+BEAD
WELL = spec.LOAD_WIDTH/2


def land(w,z):
    return V(spec.installed('Quarter R',fascia(w,z,0,True)))


def gate(z):
    return corner(*lamp_shoulder(0,z))


def upper(u,t):
    return V(spec.installed('Quarter R',rear_window(u,t)))


def corner(w,z):
    return V(spec.installed('Quarter R',rear_brow(w,z)))


def lamp_pocket(width,z):
    # Both the steel and the liner step forward beneath the socket.
    upper=39*ease((width-661)/44)*ease((783-width)/42)*ease((1287-z)/45)
    lower=28*ease((width-672)/43)*ease((780-width)/34)*ease((z-828)/89)
    return mix(lower,upper,ease((z-1118)/80))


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
        (lamp_seat(0),(4385,656,1209))]:
        rail(gate(z),inside)
    # The corner of the lamp lies in front of the gate joint. The D
    # pillar turns along its upper rim towards the side of the car.
    def crown(u):
        return corner(*lamp_shoulder(u,lamp_seat(u)))
    rail(crown(1/3),(4358,655,1233))
    rail(crown(2/3),(4334,648,1264))
    end=lamp_seat(1)
    first_corner=len(pairs)
    rail(crown(1),(4306,638,1294))
    rail(upper(1,0),(4272,626,1329))
    # The bulb passes behind the bracket, then bends around the hinge
    # before flattening out under the header. The upper taper follows
    # the outer edge of the weatherstrip in the registered cargo photo.
    for t,inside in [
        (.22,(4223,606,1382)),(.43,(4167,585,1438)),(.65,(4106,561,1496)),
        (.82,(4092,536,1535)),(.93,(4089,508,1559)),(1,(4087,463,1582))]:
        rail(upper(1,t),inside)
    header_stations=[(1, pairs[-1][1]),(.926,(4082,411,1597)),(.85,(4078,337,1602)),
                     (.66,(4077,230,1605)),(.36,(4080,125,1607)),(0,(4081,0,1607))]
    def roof_lip(u):
        return V(spec.installed('Roof panel',header_edge(u)))
    for u,inside in header_stations[1:]:
        rail(roof_lip(u),inside)
    # A single closed loop avoids the pinched mitres and open ends of
    # four independent rubber strips. Use the same rail for the trim.
    steps=5
    def loop(idx):
        half=[p[idx] for p in pairs]
        return spline(half+[V((p.x,-p.y,p.z)) for p in half[-2:0:-1]],steps,True)
    skin,seal=loop(0),loop(1)
    # Sample the steel edge itself. A separate interpolated outline
    # rounds over the lamp corner and can leave daylight at the roof.
    rail_start=first_corner*steps
    stations=[0,.22,.43,.65,.82,.93,1]
    for i in range(-3*steps,7*steps+1):
        k=rail_start+i
        if i<0:
            p=crown(1+i/(3*steps))
        elif i<steps:
            p=corner(*lamp_shoulder(1,mix(end,1199,i/steps)))
        else:
            j=min((i-steps)//steps,len(stations)-2)
            p=upper(1,mix(stations[j],stations[j+1],i/steps-1-j))
        skin[k]=p
        skin[-k]=V((p.x,-p.y,p.z))
    for j,((a,_),(b,_)) in enumerate(zip(header_stations,header_stations[1:])):
        for l in range(1,steps+1):
            k=rail_start+(7+j)*steps+l
            p=roof_lip(mix(a,b,l/steps))
            skin[k]=p
            skin[-k]=V((p.x,-p.y,p.z))
    normals=[]
    for i,p in enumerate(seal):
        tangent=seal[(i+1)%len(seal)]-seal[i-1]
        normals.append(V((0,tangent.z,-tangent.y)).normalized())
    # A slimmer rubber section runs over the header and tapers into
    # the full lower bulb before the maximum opening-width station.
    radii=[BEAD-4.6*ease((p.z-1156)/74) for p in seal]
    def line(out,depth):
        return [p+(n*out+BACK*depth)*(r/BEAD) for p,n,r in zip(seal,normals,radii)]
    def press(u,depth,swell,rake,drop):
        pts=[]
        for i,(p,q,n) in enumerate(zip(skin,seal,normals)):
            # Clearance behind the folded inner skin of the closed gate.
            side=ease((abs(p.y)-511)/139)
            bow=ease((p.z-1164)/185)
            offset=depth*(1-.59*bow)*(.92+.08*side)
            a=mix(p,q,u)-BACK*offset+n*swell
            # Roll into the rain trough on both D-pillars. The drawn
            # flange drops inboard as well as forwards. A second small
            # bend runs down the outside of the flat stay mounting land.
            station=(min(i,len(skin)-i)-rail_start)/steps
            channel=ease((station+1.55)/1.55)*ease((8.5-station)/1.5)
            if channel:
                slope=(q.x-p.x)*u*(1-ease((u-.15)/.49))
                inner=mix(p,q,u)-BACK*(rake+slope)-n*drop
                a=mix(a,inner,channel)
            # The channel turns over the lamp, under the moving hem.
            # Set the first bend down before climbing towards the seal.
            if -3<station<.4:
                rim=ease((station+3)/.71)*ease((.4-station)/.9)
                seat=mix(p.z-5*ease(u/.115),q.z,ease((u-.22)/.78))
                a.z=mix(a.z,seat,rim)
            if 828<a.z<1287:
                # The recess belongs to the upright light pocket.
                # Fade it before the rail turns onto the D-pillar.
                support=ease((a.x-4273)/64)*ease(u/.14)*ease((1-u)/.11)
                a.x-=lamp_pocket(abs(a.y),a.z)*support
            # The header drops in front of the hinge pins. Keep the
            # underside low until the lip rolls out beneath the seal.
            if station>7:
                seat=ease((station-7)/1.54)
                wall=mix(p,q,u)
                wall.x=mix(p.x-17*ease(u/.34),q.x-12,ease((u-.65)/.35))
                wall.z-=13*ease((u-.24)/.51)*(1-ease((u-.78)/.22))
                a=mix(a,wall,seat)
            # Dish the centre of the sill between the fixed bumper
            # seam and the rubber seat. Roll up into the two end cups.
            if q.z<724:
                w=abs(a.y)
                dish=7.75-9.5*min(1,w/500)**2-4*ease((w-445)/67)
                a.z-=dish*ease(u/.1)*(1-ease((u-.5)/.35))*(1-ease((q.z-698)/26))
            pts.append(a)
        return pts
    pressing=[press(*row) for row in [
        (0,1,0,0,0),(.006,11,-.3,-.52,.5),(.014,24,-.4,-.65,1.2),
        (.024,33,-.5,-.33,2.2),(.042,49,-1,1.8,5.1),(.051,57,-1.4,3.3,6.8),
        (.075,68,-1.9,7.3,10.6),(.096,75,-2.3,10.9,13.2),(.109,78,-2.5,13.2,14.6),
        (.131,79,-3,16.9,15.9),(.158,80,-3.2,20.9,17.1),(.181,78,-2.9,22.7,17.9),
        (.195,77,-2.7,22.9,18.3),(.221,74,-2.4,21.6,18.8),(.25,70,-2,17.3,18.8),
        (.267,69,-1.9,16.2,18.7),(.284,67,-1.7,16.8,18.55),(.302,66,-1.6,19.2,18.37),
        (.327,64,-1.2,23,18),(.35,63,-1,24.6,17.45),(.39,60,-.8,25.1,15.9),
        (.43,57,-.5,25.2,13.6),(.49,53,0,24.5,10.1),(.60,47,0,20.2,5.9),
        (.71,41,0,17.4,2.5),(.80,33,1,14.9,1.5),(.86,22,1.7,13.2,.6),
        (.91,19,1.1,12.8,0),(.982,16,0,12.4,0),(1,12,0,12,0)]]
    grid('Crystal White Pearl',pressing,True,outside=BACK)
    strut_plates(pressing)
    # The pinchweld behind the bulb, inner return, twin rubber lips and
    # compressible tubular seal are different sections of the same loop.
    # The long backing flange beside each lamp shortens to a rolled
    # lip above the opening, clear of the moving edge of the roof cap.
    flange=[p+(n*20-BACK*43)*(r/BEAD)*(1-.39*ease((p.z-1498)/80))
            for p,n,r in zip(seal,normals,radii)]
    grid('Satin',[flange,line(11,-16),line(7,-12),line(6,1)],True)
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
    panel=section('Lamp surround '+('R' if sign>0 else 'L'))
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
        z=mix(921+3*u,1231-26*ease((u-.39)/.53),t)
        p=mix(inside(z),outside(z),u)
        p.x-=14*ease((u-.69)/.23)*(1-ease((u-.96)/.04))
        p.x+=5*sin(pi*u)-6*ease((z-1057)/62)
        # Dish the cap beneath the moving socket. Taper back into the
        # upright face below the lamp and retain the slender outer lip.
        p.x-=lamp_pocket(p.y,z)
        # Roll the outer foot forward behind the bumper below the clear
        # lens. The side return must stay inside that painted corner.
        p.x-=16*ease((u-.78)/.19)*ease((995-z)/26)
        # Sweep the moulding over the top of the socket recess.
        p.x+=14*ease((u-.34)/.38)*ease((z-1176)/31)
        p.y*=sign
        return p
    ts=seq(32,0,.93)[:-1]+seq(6,.93,1)
    us=seq(40)
    rows=[[surface(u,t) for u in us] for t in ts]
    # Round the upper edge into the return over the service door.
    lip=rows.pop()
    start=rows[-1]
    for t in seq(6)[1:]:
        rows.append([mix(a,b,1-(1-t)**2)-BACK*(4*t*t) for a,b in zip(start,lip)])
    grid('Garnish',rows,outside=BACK)
    for side in [0,-1]:
        wall=[row[side] for row in rows]
        grid('Garnish',[wall,[p-BACK*58 for p in wall]])
        ledge=rows[side]
        grid('Garnish',[ledge,[p-BACK*61 for p in ledge]])
        if side==0:tube('Liner',ledge,1.7,7)
    # The narrow side return seats behind the fixed lamp's parting wall.
    grid('Trim',[[surface(u,t)+BACK*d+RIGHT*sign*dy for t in ts if t<.986] for u,d,dy in
         [(.79,1,0),(.86,4,0),(.94,6,1),(1,6,2),(1,2,11),(1,-29,9)]])
    # Turn the corner of the trim over the end of the steel flange.
    # The short return shares the lamp seat with the fixed quarter,
    # leaving the forward side under the rubber edge of the housing.
    cap=[]
    for u in seq(36,0,.354):
        p=corner(*lamp_shoulder(u,lamp_seat(u)))
        p.x+=4.8*ease((.141-u)/.14)
        p.z-=6*ease((u-.145)/.194)
        cap.append([V((p.x+dx,sign*(p.y+dy),p.z+dz)) for dx,dy,dz in
                    [(-46,-14,2.5),(-28,-11,3.3),(-16,-7,4),(-5,-3,3.8),(-2,-1,3.2),
                     (-.4,.3,2),(0,1.6,.3),(-.3,3.8,-3),(-7,7,-7),(-21,8,-10)]])
    grid('Trim',cap,outside=UP)
    # Curl the narrow end into the vertical wall of the cover.
    turn=[]
    for a in seq(6,0,pi/2):
        turn.append([p+UP*5*(cos(a)-1)-RIGHT*sign*4*sin(a) for p in cap[0]])
    for dz,dx,dy in [(9,1,-3),(16,1,0),(22,-1,1),(29,-6,3)]:
        turn.append([p-UP*dz+RIGHT*sign*dy+BACK*dx for p in cap[0]])
    grid('Trim',turn)
    # Align the service door with its mounting land. A flat radial
    # offset here buried one side of the frame under the moulding.
    first=len(panel.vertices)
    q=surface(.45,.291)
    across=surface(.58,.291)-surface(.32,.291)
    rise=surface(.45,.36)-surface(.45,.22)
    axis=(across.cross(rise)*sign).normalized()
    align=BACK.rotation_difference(axis)
    q+=axis*1.4
    block('Gap',q,(5,33,46),2.4)
    block('Polymer',q+BACK*2,(5,28,41),2.31)
    block('Trim',q+BACK*4,(3,24,37),1.4)
    block('Liner',q+BACK*5+UP*12,(4,19,7),1.6)
    block('Satin',q+BACK*7+UP*9,(3,18,4),1.46)
    for dz in [-9,-5,-1]:
        block('Garnish',q+BACK*5.7+UP*dz,(1.65,14,1.43),.66)

    for i in range(first,len(panel.vertices)):
        panel.vertices[i]=q+align@(panel.vertices[i]-q)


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
        # Keep the inboard return outside the lifting deck. The
        # aft end still rolls into the original weatherstrip seat.
        if z<765:y+=max(0,546-y)*ease(t/.09)
        return V((x,y*sign,z))
    for rising,mat in [(False,'Load liner'),(True,'Headliner')]:
        steps=[p for p in pts if (p.z>1182 if rising else p.z<1198)]
        grid(mat,[[point(p,t) for p in steps] for t in seq(15)],outside=-RIGHT*sign)
    # Form one moulded panel over the wheel tub and up to the sill of
    # the fixed quarterlight. The inner face sets the usable load width.
    def at(x,y,z):
        return V((x,sign*y,z))
    wall=[]
    upper_rows=[]
    for a in seq(34,3420,4290):
        row=[]
        inset=1-ease((a-3420)/222)
        for z in [690,719,725,739,767,794,815,840,859,880,902,928,947,968,986,
                  1002,1019,1037,1058,1084,1109,1132,1147,1153]:
            # Keep the leading edge parallel to the tilted backrest.
            x=a+.159*(z-716)*inset
            run=372+59*(1-ease((z-736)/108))
            radius=sqrt(((x-3628)/run)**2+((z-737)/307)**2)
            roll=ease((radius-.59)/.46)
            y=mix(WELL,620+25*ease((z-794)/65),roll)+4*ease((z-1033)/98)
            row.append(at(x,y,z))
        wall.append(row)
        # Roll over the ledge, then meet the underside of the glass
        # trim and turn into the D-pillar behind the weatherstrip.
        h=curve([(3500,1220),(3607,1241),(3757,1277),(3898,1321),
                 (4010,1366),(4040,1375),(4110,1331),(4290,1238)],x)
        w=curve([(3500,689),(3565,758),(3690,744),(3830,720),
                 (3990,688),(4040,673),(4120,660),(4290,650)],x)
        tuck=43*ease((x-3840)/165)*(1-ease((x-4040)/158))
        upper_rows.append([row[-1],at(x,649,1159),at(x,653,1163),
              at(x,655,1168),at(x,654,1176),at(x,651,1191),
              at(x,645-.54*tuck,mix(1194,h,.55)),at(x,639-tuck,h-9),
              at(x,643-tuck,h-3),at(x,w,h+1),at(x,w,h-8)])
    grid('Load liner',wall,outside=-RIGHT*sign)
    grid('Roof felt',upper_rows,outside=-RIGHT*sign)
    tube('Trim',[r[-1] for r in wall],2.4,7)
    grid('Load liner',[wall[0],[at(p.x,683,p.z) for p in wall[0]]],outside=-BACK)
    # The shelf receiver is part of the fixed trim. The roller slides
    # into its recess and the lower bar seats above the wheel arch.
    block('Roof felt',at(3579,664,1196),(162,56,117),27,segs=4)
    block('Trim',at(3609,641,1194),(112,32,68),14)
    # Close the narrow return behind each wheel bag and tuck the
    # carpet into the bottom edge with a radiused scuff strip.
    grid('Cargo carpet',[[at(x,y,z) for x in (3422,3890,3990,4250,4390)]
         for y,z in [(542,702),(542,717),(547,723),(607,723),(616,727),(624,746)]],outside=UP)
    for z in range(863,970,14):
        block('Liner',at(4078,645,z),(144,8,5),2.2,segs=2)
    block('Trim',at(4022,641,1061),(128,16,59),7)
    if sign<0:
        block('Polymer',at(4022,633,1061),(102,8,42),3.5)
        for x in range(3979,4069,8):
            block('Thread',at(x,628,1061),(3,2.5,40),1)
    else:
        disc('Satin',at(4022,630,1061),RIGHT,20,14,24,3)
        lettering('Thread','12V',lambda a,b,h:at(4022+a*23,622-h,1061+b*9))
    # The lashing eyes sit in the fixed side trims. Keep them clear
    # of the removable carpeted deck when it lifts over the spare.
    for x,y in [(3570,WELL),(4110,620)]:
        block('Trim',at(x,y,767),(55,5,49),2.3)
        block('Liner',at(x,y-2.3,767),(43,1.5,35),.65)
        tube('Gunmetal',[at(x+dx,y-4,767+dz) for dx,dz in
             rounded([(-15,9),(-15,-9),(15,-9),(15,9)],8,3)],2.1,7,True)
        block('Satin',at(x,y-4,776),(21,5,9),2)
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
    w=len(pressing[0])
    shell=BVHTree.FromPolygons([p for row in pressing for p in row],
        [(k,k+1,k+1+w,k+w) for i in range(len(pressing)-1)
         for k in range(i*w,(i+1)*w-1)])
    for s in [-1,1]:
        q=V(spec.installed('Luggage tub',spec.handed(spec.STAY_FOOT,s)))
        hole=V(spec.handed(spec.STAY_BRACKET,s))+UP*spec.REAR_RISE
        def surface(u,v,d=0):
            # Flare the top of the bracket inwards at the upper bolt.
            # The outer ear tapers away from the moving edge of the lid.
            top=ease((v-9)/33)
            outside=ease(u/14)
            span=mix(600.5-.471*v,abs(hole.y)+.471*(44-v),top)
            span+=u+outside*(-4.5*ease((v+31)/37)+14.3*top)
            start=V((q.x+260,s*span,hole.z+v-44))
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
            if v==44:
                assert (p-BACK*5-hole).length<1, 'Upper stay bolt missed BS-41 datum 59'
                # The bore runs through the channel, behind the
                # inclined washer. Keep its centre on the body datum.
                disc('Brushed',hole,BACK,4.5,11,20,.5)
            axis=(surface(1,v)-surface(-1,v)).cross(surface(0,v+1)-surface(0,v-1)).normalized()*s
            disc('Trim',p,axis,10,4,22,1)
            bolt(p+axis*2,axis,6,'Gunmetal')
        # Fold a hollow saddle out of the plate. Keep the pivot at
        # the same point used by the telescoping linkage in Three.js.
        rows=[]
        for v in seq(8,-25,26):
            root=surface(0,v,4)
            end=q+V((0,-s*17,(v-14)*.52))
            k=ease((v+25)/34)
            nose=mix(root,end,.14+.86*k)
            rows.append([root-RIGHT*9,root-RIGHT*5,nose-RIGHT*6,
                         nose+RIGHT*6,root+RIGHT*5,root+RIGHT*9])
        grid('Garnish',rows)
        for row in (rows[0],rows[-1]):face('Garnish',row[1:-1])
        disc('Garnish',q-RIGHT*s*17,RIGHT,11,11,28,1.6)
        disc('Cast',q-RIGHT*s*10,RIGHT,6,19,24,1)
        oval('Trim',q,(10,10,10))


def check_swing():
    """Check the assembled gate against the opening, stays and split lamps."""
    from math import radians
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    _,hinge,_,swing=motion.HINGES['Liftgate']
    center=V(spec.installed('Liftgate',hinge))

    def around_opening(name,mat,p):
        # Include the pin and fork, the roof fin and the optional rails.
        # The lower seal compresses where it meets the hatch at the sill.
        if name.startswith(('Roof panel','Roof rail ','Pillars ')):
            return p.x>3650 and p.z>1395
        if name=='Rear gate frame':
            return p.z>1395 or (mat=='Crystal White Pearl' and p.z>879)
        if name.startswith(('Tail light ','Lamp surround ')):
            return True
        return p.z>879 and p.x>3990 and abs(p.y)>550

    def collect(names,stationary):
        points,faces,owners=[],[],[]
        for name in names:
            obj=sections[name]
            local=[V(spec.installed(name,p)) for p in obj.vertices]
            ids={}
            for face,(mat,_) in zip(obj.polygons,obj.settings):
                if stationary and not around_opening(name,mat,local[face[0]]):
                    continue
                for i in face:
                    if i not in ids:
                        ids[i]=len(points)
                        points.append(local[i]-center)
                faces.append(tuple(ids[i] for i in face))
                owners.append(name)
        return points,faces,owners

    parts=['Rear gate frame','Roof panel','Rear bumper']
    for side in ('L','R'):
        parts.extend(['Quarter '+side,'Lamp surround '+side,'Tail light '+side,
                      'Roof rail '+side,'Pillars '+side])
    gate,polys,panels=collect(['Liftgate','Rear wiper','Gate light L','Gate light R'],False)
    points,faces,fixed=collect(parts,True)
    # Invert the motion onto the smaller stationary set. Build the
    # spatial index of the entire moving assembly only once.
    shell=BVHTree.FromPolygons(gate,polys)
    for angle in sorted(seq(round(swing),0,swing)+[.2,.5,.8,1.5]):
        rotate=Matrix.Rotation(radians(angle),3,'Y')
        obstacle=BVHTree.FromPolygons([rotate@p for p in points],faces)
        hits=shell.overlap(obstacle)
        if hits:
            i,j=hits[0]
            raise AssertionError(f'{panels[i]} touches {fixed[j]} at {angle:g} degrees')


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
        # The fixed boot exits upwards between the swinging hem and the
        # upper weatherstrip. Flatten the foot against the shallow trough.
        rows=[[center+V((dx+x,y,h)) for x,y in circle(rx,28,ry)]
              for dx,h,rx,ry in [(-4,-12,10,17),(-4,-8,11,18),(-3,-6,10,16),
                                 (-1,-3,11,14),(0,-1,13.6,13.6),(0,1,13.5,13.5)]]
        grid('Rubber',rows,True)
        face('Rubber',rows[0],-UP)
        face('Rubber',rows[-1],UP)
        p=hinge+RIGHT*sign*367
        # The fixed hinge wraps below the swept leading edge of the lid.
        # Both cheeks carry the pin. Its mating sleeve is hollow and
        # narrower than the fork, so it can rotate between the cheeks.
        mount=V((4010,p.y,1620))
        block('Grip',mount,(8,94,25),3)
        for s in (-1,1):
            bolt(mount+V((4,s*37,0)),BACK,5,'Chrome')
            foot=mount+RIGHT*s*27
            tip=p+RIGHT*s*27
            cheek=rounded([(4011,1624),(4019,1618),(4035,1611),
                           (p.x,1611),(p.x+1,1620),(p.x-5,p.z),(p.x+5,p.z),
                           (p.x+9,1617),(p.x+8,1605),(4036,1604),(4011,1611)],4,4)
            sides=[[V((x,foot.y+j,z)) for x,z in cheek]for j in (-3.5,3.5)]
            grid('Grip',sides,True)
            for j,path in zip((-1,1),sides):
                face('Grip',path,RIGHT*j)
            disc('Grip',tip,RIGHT,6.6,7,28,.9)
            disc('Machined',tip+RIGHT*s*4,RIGHT,5,2,28,.54)
        disc('Machined',p,RIGHT,3.6,63,32,.5)
        lid=section('Liftgate')
        first=len(lid.vertices)
        lathe('Machined',p,RIGHT,[(3.98,-21),(5.6,-21),(6.4,-20.2),
                                  (6.4,20.2),(5.6,21),(3.98,21)],36)
        for s in (-1,1):
            tube('Grip',[p+V((dx,16*s,dz)) for dx,dz in
                [(5,-3),(23,-14),(47,-26),(72,-33),(89,-38)]],3.8,14)
        block('Grip',p+V((89,0,-38)),(12,58,24),4)
        # Undo the forming offset here so the circular pin and bore stay
        # concentric after the surrounding skin is raised into position.
        for i in range(first,len(lid.vertices)):
            x,y,z=lid.vertices[i]
            h=z
            for _ in range(7):
                h=z-spec.aft_rise('Liftgate',x,h)
            lid.vertices[i]=V((x,y,h))
        # Seat the moving cuff on the upright part of the inner pressing.
        disc('Rubber',V(moving)+BACK*7,BACK,18.5,18,28,3)
        ring('Garnish',V(moving)-BACK,BACK,15.5,1.9,28,8)
        section('Rear gate frame')


def shade():
    # The Cars.com cargo photograph shows the retractable shade rolled
    # up, with its pull handle and stiffened leading flap hanging down.
    section('Cargo shade','body',(111,0,371))
    block('Garnish',(3574,0,1191),(78,1300,57),25,segs=6)
    disc('Trim',(3583,0,1192),RIGHT,29,1301,32,3)
    for sign in [-1,1]:
        block('Satin',(3569,sign*637,1194),(103,47,57),17)
        block('Trim',(3610,sign*638,1193),(64,38,40),9)
        disc('Polymer',(3638,sign*626,1196),BACK,11,17,24,3)
    def flap(u,v):
        # Raised corners roll inward as the pull bar hangs off the spool.
        y=u*(640-9*v)
        x=3618+38*v+8*sin(pi*v)
        z=1198-142*v+(.53*v+.47*v*v)*(14*u*u+113*abs(u)**10)+25*v*exp(-(u/.177)**2)-5*(1-u*u)
        return V((x,y,z))
    us=seq(90,-1,1)
    grid('Parcel fabric',[[flap(u,t) for u in us] for t in seq(18)],outside=BACK)
    tube('Trim',[flap(u,1) for u in us],3.1,8)
    tube('Satin',[flap(u,0) for u in us],5.2,8)
    block('Liner',(3662,0,1080),(11,163,24),5)
    block('Trim',(3667,0,1083),(12,158,20),5)
    block('Garnish',(3675,0,1085),(6,125,8),2.5)
    # A second stiffener and the three tether covers are visible from
    # the liftgate. Keep each tether on its own folding seatback.
    block('Garnish',(3550,0,1014),(52,1291,25),12)
    for sign in [-1,1]:
        disc('Trim',(3550,sign*633,1014),RIGHT,21,42,20,3)
        block('Liner',(3580,sign*630,1012),(23,29,24),4)
    for y in [-370,28,370]:
        section('Rear seatback '+('R' if y>-125 else 'L'))
        # Centre the raised tether lid on its sloped carpeted board.
        rot=(0,.158,0)
        q=V((3440,y,941))
        def cover(x,z):
            return q+Euler(rot).to_matrix()@V((x,0,z))
        block('Liner',q,(10,67,98),4.8,rot)
        block('Garnish',cover(4,0),(6,53,86),2.8,rot)
        block('Trim',cover(7,-10),(6,45,52),2.8,rot)
        block('Gap',cover(7,19),(4,35,10),1.8,rot)
        tube('Steel',[cover(10,z-12)+RIGHT*w for w,z in
             [(-9,-6),(-7,3),(0,7),(7,3),(9,-6),(-9,-6)]],1,6)
    section('Rear seatback R')
    # Centre belt guide on the shoulder between the two restraints.
    for y in [126,226]:
        block('Trim',(3432,y,1211),(27,18,16),5)
    tube('Trim',[(3432,y,z) for y,z in spline([
         (126,1212),(127,1233),(132,1251),(139,1256),
         (213,1256),(220,1251),(225,1233),(226,1212)],3)],5.7,9)
    block('Carpet',(3394,-109,969),(32,28,479),11,(0,.158,0))
    # A flexible lower carpet bridge covers the seat pivots.
    section('Rear gate frame')
    grid('Cargo carpet',[[V((x,y,z+2*(y/537)**4)) for y in seq(24,-546,546)]
        for x,z in [(3413,814),(3431,771),(3447,748),(3469,732),(3496,724),
                    (3519,721),(3525,720),(3528,701),(3522,687),(3401,677)]],outside=UP)
