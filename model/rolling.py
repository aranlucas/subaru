"""225/60 R17 Michelin CrossClimate2 tread, silver alloy wheels, hub stack
and front strut / rear double-wishbone running gear.
"""
from geometry import *
from mathutils.geometry import tessellate_polygon

PITCH_RADIUS = 114.3/2
WHEEL_SEAT = 48
BEAD_RADIUS = 17 * 25.4 / 2
HALF_WIDTH = 7 * 25.4 / 2
SIDEWALL = 225 * .60
TREAD_RADIUS = BEAD_RADIUS + SIDEWALL
STUD_ANGLES = [tau*j/5-pi/2 for j in range(5)]


def radial(a,r):
    return V((cos(a)*r,0,sin(a)*r))


def tire(c,n):
    # 431.8 mm bead seats, 135 mm nominal sidewall. Outer tread radius
    # 350.9 mm. The material under the chevrons forms the groove floor.
    profile = [(BEAD_RADIUS-1,-74),(BEAD_RADIUS,-HALF_WIDTH),
               (223,-95),(226,-100),(233,-103),(240,-105),
               (258,-109),(274,-112),(296,-112.5),(313,-111),
               (324,-107),(334,-101),(340,-93),(342,-80)]
    crown = [(342,-64),(342.7,-29),(343,0),(342.7,29),(342,64)]
    lathe('Tire',c,n,profile+crown+[(r,-h) for r,h in reversed(profile)],112)
    for r,h,t in [(232,103,1.2),(240,105,.87),(245,106.6,.73),(269,111.7,.71),
                  (304,112.1,.7),(312,111.3,1.2),(316,110,1.3)]:
        ring('Tire flank',c+n*h,n,r,t,96,5)

    # The V leads in the direction of rotation on BOTH sides of the car.
    # Each half inclines gently near the shoulder and steepens at the center.
    def at(a,w,r):
        return c+n*w+radial(a,r)
    roll=[(0,TREAD_RADIUS),(21,350.8),(53,350.1),(73,349.3),(85,347.4),
          (96,343.2),(102,336),(107,327),(110,319)]
    angle=[(0,0),(11,.039),(26,.083),(47,.136),(64,.164),
           (77,.181),(89,.189),(99,.197),(110,.214)]
    count=61
    for i in range(count):
        def pitch(j):
            return (tau*j+.075*sin(j*tau*17/count)+.13*sin(j*tau*7/count))/count
        a=pitch(i)
        length=pitch(i+1)-a
        for k in (-1,1):
            # Staggered center junction with a narrow, kinked sipe along
            # each individual tread block. Rounded shoulders roll onto the flank.
            def sample(w,u,h=0):
                wa=abs(w)
                pad=.0065+.006*ease(wa/68)
                phi = a + (.004*k) - curve(angle,wa) + mix(pad,length-pad,u)
                return at(phi,k*w,curve(roll,wa)+h)
            ws=[.7,8,26,48,63,78,89,97,103,107,109]
            tracks = [[sample(w,u,h) for w in ws] for u,h in [
                (-.045,-8),(0,-1.5),(.051,-.27),(.491,0),(.952,-.23),(1,-1.4),(1.05,-8)]]
            grid('Tread',tracks,outside=radial(a-.1,1))
            # Close both ends and recess the grooves below the rubber surface.
            for j in (0,-1):
                face('Tire',[t[j] for t in tracks],n*k*(1 if j==-1 else -1))
            sipe=[(1,.54),(11,.51),(16,.54),(20,.506),(25,.54),(28,.505),(33,.533),
                  (42,.5),(62,.48),(73,.5),(82,.55),(94,.559),(103,.6),(107,.69)]
            grid('Sipe',[[sample(w,u+du,.19) for w,u in sipe] for du in [-.029,.027]],
                 outside=radial(a-.1,1))
            for w in (64,102):
                grid('Tire',[ [sample(w+dw,u,.15) for u in [.052,.48,.95]]
                              for dw in [-.39,.39]],outside=radial(a-.1,1))
    # Raised letters set on two fine-grained sidewall bands. The repeated
    # markings follow the circumference and the curvature of the shoulder.
    def flank(a,r,relief):
        y=curve([(233,103),(240,105),(258,109),(274,112),(296,112.5),(313,111)],r)
        return at(a,y+relief,r)
    def word(label,center,width,height,r,mat='Molded rubber',slant=0,bold=.008):
        def point(x,y,z):
            a=center+n.y*(x*width+slant*y)/r
            return flank(a,r+y*height,.84+z*1.85)
        lettering(mat,label,point,bold)
    for start in [0,pi]:
        for m,a,b in [('Rubber',.15,1.36),('Molded rubber',-1.085,.15)]:
            aa=seq(41,start+a,start+b)
            grid(m, [[flank(t,r,.48) for t in aa] for r in [271,279,296,308]],outside=n)
        word('MICHELIN',start+.775*n.y,264,28,290,'Molded rubber',7,.019)
        word('CROSSCLIMATE 2',start-.449*n.y,289,20,289,'Rubber',.7,.012)
        word('225/60 R17',start+1.5*n.y,133,13,258,'Molded rubber',1)
        word('RADIAL  TUBELESS',start-.63*n.y,99,6.6,260,'Tire flank')
        word('M+S',start+.28*n.y,34,9,257)
        # Smooth molded cartouches, directional arrow and mountain pictogram.
        for t in [.1,.52,.9]:
            path=[flank(start+n.y*(t+x/260),258+y,.8) for x,y in rounded([
                (-34,-7),(-34,7),(34,7),(34,-7)],7,3)]
            tube('Tire flank',path,.68,5,True)
        a=start+.91
        face('Molded rubber',[flank(a+x/248,248+y,1.9) for x,y in [
            (-25,-2),(8,-2),(8,-6),(25,0),(8,6),(8,2),(-25,2)]],n)
        a=start+1.51
        tube('Molded rubber',[flank(a+x/285,285+y,1.4) for x,y in [
            (-22,-13),(-12,8),(-7,2),(1,15),(7,4),(12,8),(22,-13)]],1.12,5,True)
        for b in seq(3,0,pi)[:-1]:
            tube('Molded rubber',[flank(a+ds*cos(b)/285,281+ds*sin(b),1.9) for ds in [-7,7]],1,4)
    for i in range(110):
        a=tau*i/110
        tube('Tire flank',[flank(a,314,.4),flank(a+.044,321,.8)],1.15,4)


def flange(mat,c,n,r,start,end,bore,stud_radius):
    # A single triangulated annulus with a pilot bore and five real through
    # holes. The wheel, rotor and hub share this one bolt-circle definition.
    loops=[circle(r,64),circle(bore,36)[::-1]]
    loops.extend(circle(stud_radius,18,center=(PITCH_RADIUS*cos(a),PITCH_RADIUS*sin(a)))[::-1]
                 for a in STUD_ANGLES)
    flat=[c+V((x,0,z)) for loop in loops for x,z in loop]
    faces=tessellate_polygon([[V((x,z,0)) for x,z in loop] for loop in loops])
    for y,outside in [(start,-n),(end,n)]:
        mesh(mat,[p+n*y for p in flat],faces,False,outside)
    for loop in loops:
        grid(mat,[[c+V((x,0,z))+n*y for x,z in loop] for y in [start,end]],True)


def barrel(c,n):
    # A 7J drop centre with two tapered bead seats. Width and diameter
    # are measured where the tire sits, inside the rolled flange.
    seat=[(195,-88),(208,-96),(219,-97),(223,-94),(222,-91),
          (BEAD_RADIUS,-HALF_WIDTH),(BEAD_RADIUS-1,-74),
          (217,-69),(214,-65),(201,-52),(198,42),(204,60),
          (214,65),(217,69),(BEAD_RADIUS-1,74),(BEAD_RADIUS,HALF_WIDTH),
          (222,91),(223,94),(220,98),(211,97),(206,89),(199,67),(191,18)]
    lathe('Wheel Black',c,n,seat,112)


def wheel(c,n):
    # 17 x 7J, ET48. Six Y branches and five lugs are independent patterns.
    barrel(c,n)
    lathe('Alloy',c,n,[(207,98),(219,98),(221,101),(220,104),(212,106),(205,106),(202,103)],96)
    ring('Machined',c+n*106,n,219,1.25,96,6)
    flange('Wheel Black',c,n,86,WHEEL_SEAT,80,28.05,8)
    flange('Alloy',c,n,77,80,94,28.05,16.6)
    for j in range(6):
        a=j*tau/6
        def f(x,y,z):
            return c+radial(a,x)+radial(a+pi/2,y)+n*z
        for sign in [-1,1]:
            # Structural webs inside the rim and machined, rolled split faces.
            levels=[(68,0,22,94),(82,0,22,98),(105,0,25,103),(123,0,32,106),
                    (139,17,45,107),(160,34,55,107),(180,54,73,106),(194,64,84,105)]
            rows=[]
            for x,lo,hi,z in levels:
                row=[]
                for t,h in [(0,-1.4),(.08,.45),(.49,1),(.91,.4),(1,-1.4)]:
                    u=mix(lo,hi,t)
                    row.append(f(x,sign*u,z+(.16 if u==0 else h*.23)))
                rows.append(row)
            grid('Alloy',rows,outside=n)
            for index in [0,-1]:
                edge=[row[index] for row in rows]
                inset=[f(x,sign*(lo-5 if index==0 else hi+7),z-12) for x,lo,hi,z in levels]
                if index==0:
                    edge,inset = edge[3:],inset[3:]
                grid('Alloy',[edge,inset])
                grid('Cast',[inset,[q-n*22 for q in inset]])
                tube('Brushed',edge,.65,5)
            for j0 in [0,-1]:
                grid('Wheel Black',[rows[j0],[p-n*35 for p in rows[j0]]])
            grid('Wheel Black',[[p-n*35 for p in row] for row in rows],outside=-n)
            # Inset machined stripe along the small triangular cutout.
            perim=[f(201*cos(b),sign*201*sin(b),103) for b in seq(14,0,.304)]
            tube('Alloy',perim,4,7)
            tube('Wheel Black',[p-n*9 for p in perim],9,7)
    for j,a in enumerate(STUD_ANGLES):
        p=c+radial(a,PITCH_RADIUS)
        lathe('Wheel Black',p,n,[(7.5,73),(14,81),(17.5,96),(18,98),(16,101),(15,99),(8,87)],24)
    disc('Alloy',c+n*94,n,32.5,10,42,3)
    ring('Steel',c+n*99,n,31.8,1.2,38)
    oval('Blue',c+n*100,(23,4,13),22,8)
    tube('Chrome',[c+n*102+V((x,0,z)) for x,z in circle(24,32,14)],1.6,6,True)
    for x,z,s in [(-8,3,8),(7,6,4),(13,1,4),(4,-2,4),(-3,-6,4),(10,-6,4)]:
        p=c+n*104+V((x,0,z))
        face('Alloy',[p+V((-n.y*dx*s,0,dz*s)) for dx,dz in [(1,0),(.2,.2),(0,.94),(-.2,.2),
                (-1,0),(-.2,-.2),(0,-.94),(.2,-.2)]],n)
    cylinder('Rubber',c+UP*204+n*72,c+UP*188+n*116,5,10)
    disc('Steel',c+UP*188+n*116,n,5,4,10)


def nuts(c,n):
    for a in STUD_ANGLES:
        p=c+radial(a,PITCH_RADIUS)
        cylinder('Chrome',p+n*79,p+n*102,10.72,6,0,False)
        disc('Alloy',p+n*102,n,8.8,3,16,1)
        ring('Brushed',p+n*102,n,8.1,1,16,5)
        lathe('Steel',p,n,[(6,77),(11,84),(11,90),(6,90)],14)

def brake(c,n,side,sg):
    front=side[0]=='F'
    m=c+n*16
    r=147.32 if front else 142.24
    wide=12 if front else 8.5
    section('Disc '+side,'brakes',(0,sg*553,0),'frontRotors' if front else 'rearRotors')
    for k in [-1,1]:
        lathe('Machined',m+n*(wide-2.4)*k,n,[(79,-2.4),(r-1,-2.4),(r,-1.7),
               (r,1.7),(r-1,2.4),(79,2.4)],80)
    for i in range(42):
        a=i*tau/42
        block('Steel',m+radial(a,r-26),(49,2*wide-9,4),rot=(0,-a,0))
    for radius in range(90,int(r)-1,9):
        ring('Brushed',m+n*wide,n,radius,.31,60,4)
    # Hat seats on the hub flange. The outboard face at 48 mm is also
    # the inboard mating surface of the wheel. All bores pass through.
    lathe('Steel',c,n,[(77,4),(83,4),(84,40),(80,47),(76,47),(76,43)],60)
    flange('Brushed',c,n,80,40,WHEEL_SEAT,28.25,7.7)
    for a in STUD_ANGLES:
        ring('Cast',c+radial(a,PITCH_RADIUS)+n*48,n,7.8,.54,16,4)
    section('Caliper '+side,'brakes',(198,sg*659,137),'calipers')
    for k in [-1,1]:
        carrier = rounded([(86,-55),(117,-78),(143,-71),(158,-35),(158,35),
                           (143,71),(117,78),(86,55),(108,32),(108,-32)],10)
        slab('Cast',[m+V((x,0,z))+n*(wide+13)*k for x,z in carrier],n*k*14)
        for h in [-49,49]:
            bolt(m+BACK*131+n*k*(wide+26)+UP*h,n*k,7)
    for z in ([-31,31] if front else [0]):
        disc('Cast',m+BACK*122+UP*z-n*(wide+35),n,29 if front else 36,32,28,4)
        disc('Steel',m+BACK*122+UP*z-n*(wide+17),n,24 if front else 31,17,24,3)
    if not front:
        section('Park brake '+side,'brakes',(159,sg*379,-98),'parkingBrake')
        disc('Polymer',m+BACK*115-n*85,n,32,59,20,5)
        block('Satin',m+BACK*98-n*85+UP*37,(93,57,62),11)
        tube('Liner',[m+BACK*99-n*99+UP*57,c+UP*142-n*152,c+UP*212-n*176],5.4)
        section('Caliper '+side)
    for d in [-57,57]:
        block('Cast',m+BACK*(r+7)+UP*d,(28,2*wide+48,31),10)
        cylinder('Steel',m+BACK*111-n*48+UP*d,m+BACK*111-n*82+UP*d,8,12)
        disc('Rubber',m+BACK*111-n*58+UP*d,n,13,27,16,3)
    block('Cast',m+BACK*(r+17),(17,2*wide+50,118),8)
    for k in [-1,1]:
        section(('Outer pad ' if k==1 else 'Inner pad ')+side,'brakes',
               (114,sg*(786 if k>0 else 414),0),'frontPads' if front else 'rearPads')
        outline=rounded([(86,-51),(113,-64),(127,-58),(139,-30),(139,27),
                           (128,55),(111,63),(86,52),(95,25),(95,-25)],7)
        slab('Pad',[m+V((x,0,z))+n*(k*wide) for x,z in outline],n*(k*9.5),'Pad')
        slab('Steel',[m+V((x,0,z))+n*(k*(wide+9.5)) for x,z in outline],n*(k*3))
        tube('Brushed',[m+V((102,0,z))+n*k*(wide+12.4) for z in [-44,44]],1.5,5)
    section('Brake hose '+side,'brakes',(131,sg*315,147),'lines')
    hoses = [m+V((119,-sg*42,35)),m+V((175,-sg*109,86)),m+V((165,-sg*187,194)),m+V((14,-sg*158,291))]
    pipe('Rubber',hoses,6,10)
    for p in [hoses[0],hoses[-1]]:
        disc('Brass',p,UP,10,33,8,1)
        disc('Steel',p+UP*10,UP,12,9,12)


def suspension(c,n,side,sg):
    front=side[0]=='F'
    section('Hub '+side,'wheels',(0,sg*269,15),'bearing')
    for h,r,b,mat in [(-35,56,65,'Cast'),(-11,60,18,'Steel'),(7,47,32,'Brushed'),
                      (20,43,26,'Machined'),(33,74,14,'Steel'),(46,28,20,'Cast')]:
        disc(mat,c+n*h,n,r,b,42,2)
    disc('Machined',c+n*54,n,20,17,6,0)
    ring('Gloss',c-n*66,n,40,5.8,32)
    for a in STUD_ANGLES:
        p=c+radial(a,PITCH_RADIUS)
        cylinder('Steel',p+n*27,p+n*91,6,12)
        disc('Cast',p+n*25,n,9,9,12,1)
        for i in range(8):
            ring('Machined',p+n*(63+i*3.3),n,5.92,.48,12,4)
    section('Knuckle '+side,'suspension',(0,sg*218,54),'controlArms')
    lathe('Cast',c,n,[(46,-91),(74,-78),(78,-48),(74,-32),(51,-29)],30)
    lower=c+V((0,-sg*113,-72 if front else -100))
    upper=c+V((0,-sg*129,78))
    for q in [lower,upper]:
        cylinder('Cast',c-n*53,q,29,16,4)
        disc('Steel',q,BACK,19,77,12,2)
        bolt(q+BACK*41,BACK,13)
    for k in [-1,1]:
        cylinder('Cast',c-n*41+UP*k*33,c+BACK*107-n*54+UP*k*57,13,14)
    # Coil and damper share a centerline and both spring seats.
    section('Strut '+side,'suspension',(0,sg*389,492),'struts')
    bottom = c-n*129+UP*67 if front else c-n*198-UP*43+BACK*63
    top = V(spec.tower(front,sg))-UP*15
    axis = (top-bottom).normalized()
    travel = (top-bottom).length
    spring_base = travel*.427
    cylinder('Gunmetal',bottom,bottom+axis*(travel*.61),29,28,4)
    cylinder('Chrome',bottom+axis*(travel*.56),top,14,22)
    for h,r in [(0,35),(47,37),(spring_base,85),(travel-31,84),(travel,69)]:
        disc('Steel',bottom+axis*h,axis,r,16,28,3)
    for i in range(8):
        ring('Liner',bottom+axis*(travel-82-i*12),axis,25,6.9,20,5)
    for mount in spec.TOWER_BOLTS[0 if front else 1]:
        stud = V(spec.handed(mount,sg))
        cylinder('Steel',stud-UP*23,stud+UP*6,5.4,14)
        disc('Steel',stud-UP*14,UP,15,9,20,2)
    section('Spring '+side,'suspension',(32,sg*568,540),'springs')
    u,v,_=basis(axis)
    start=bottom+axis*(spring_base+16)
    path = [start+axis*((travel-spring_base-63)*t)+(u*sin(t*tau*6.4)+v*cos(t*tau*6.4))*63 for t in seq(145)]
    tube('Satin',path,9,9)
    section('Control arm '+side,'suspension',(0,sg*366,-94),'controlArms')
    def joint(p,z=UP):
        disc('Cast',p,z,33,59,22,6)
        disc('Rubber',p,z,27,62,22,4)
        bolt(p+z*31,z,13)
    if front:
        a,b=c+V((-94,-sg*445,-39)),c+V((235,-sg*419,-56))
        mid=c+V((7,-sg*312,-83))
        arm=[a-BACK*46,lower-BACK*25,lower+BACK*29,mid+BACK*71,b+BACK*24,b-BACK*20,mid,a+BACK*33]
        slab('Cast',arm,UP*28,'Gunmetal')
        tube('Steel',[a+UP*29,mid+UP*28,lower+UP*27],7)
        joint(a,BACK)
        joint(b)
    else:
        # The rear upright has a second wishbone plus a toe-control link.
        # Pressed lower wishbone with a downturned outer end and a
        # reinforced spring saddle visible from the rear of the vehicle.
        base=c+V((112,-sg*467,-57))
        arm=lower+BACK*72
        rows=[]
        for t in seq(14):
            center=mix(base,arm,t)+UP*(5*sin(t*pi))
            rows.append([center+V((dx,0,dz)) for dx,dz in [
                (-53,16),(-44,22),(-32,-18),(24,-23),(37,-20),(41,17),(52,18)]])
        grid('Gunmetal',rows)
        for t in [.11,.23,.38,.62,.74,.87]:
            jointpos=mix(base,arm,t)+BACK*41
            disc('Gap',jointpos,BACK,6,3,12)
        cylinder('Cast',arm-BACK*97,arm+BACK*32,24,18)
        bolt(arm+BACK*34,BACK,12)
        for end,h,w in [(lower,-50,119),(upper,101,143)]:
            a=c+V((-w,-sg*448,h))
            b=c+V((w,-sg*457,h))
            joint(a,BACK)
            joint(b,BACK)
            for q in [a,b]:
                cylinder('Cast',q,end,26 if h<0 else 20,15,3)
                tube('Steel',[q+UP*18,end+UP*18],5)
        joint(upper,BACK)
        section('Wheelhouse '+side)
        # Splash shield behind the tread with its curved lower rubber lip.
        # The apron tucks into the rear corner, just behind the tire.
        lip=[]
        for t in seq(12):
            lip.append([c+V((396+26*t-12*u*u,107*u,-69+173*t+10*u*u)) for u in seq(18,-1,1)])
        grid('Liner',lip,outside=BACK)
        grid('Liner',[[p-BACK*12 for p in row] for row in lip],outside=-BACK)
        for edge in (lip[0],lip[-1],[r[0] for r in lip],[r[-1] for r in lip]):
            grid('Liner',[edge,[p-BACK*12 for p in edge]])
        tube('Liner',lip[0],5.5)
        section('Control arm '+side)
        cylinder('Cast',bottom,lower,22,16)
        cylinder('Gunmetal',lower,c+V((-365,-sg*221,-63)),21,14)
    joint(lower)
    section(('Tie rod ' if front else 'Toe link ')+side,'suspension',(-114,sg*278,30),
            'steering' if front else 'controlArms')
    l=c+V((-82,-sg*399,-11))
    r=c+V((-53,-sg*127,35))
    cylinder('Steel',l,r,13)
    cylinder('Cast',r,c-n*53,14)
    disc('Cast',r,UP,25,54,24,5)
    bolt(r+UP*27,UP,11)
    if front:
        for i in range(8):
            disc('Rubber',l+n*i*9,n,26-i*1.4,10,18,3)
    section('Halfshaft '+side,'drivetrain',(0,sg*185,162),'axles')
    cylinder('Steel',c-n*733,c-n*46,16,24)
    for start,sign in [(122,1),(653,-1)]:
        for i in range(6):
            disc('Rubber',c-n*(start+sign*i*12),n,49-i*3.9,14,21,4)
        disc('Chrome',c-n*(start-sign*9),n,46,7,24)
        disc('Cast',c-n*(start-sign*32),n,46,44,24,3)
        disc('Steel',c-n*(start+sign*69),n,25,7,18,2)


def wheels():
    from wheelcover import steel,wheel_cover
    for sg,hand in [(-1,'L'),(1,'R')]:
        for x,where,y in [(FRONT,'F',spec.TRACK[0]/2),(REAR,'R',spec.TRACK[1]/2)]:
            side = where+hand
            c=V((x,sg*y,AXLE))
            n=RIGHT*sg
            section('Tire '+side,'wheels',(0,sg*1349,0),'tires')
            tire(c,n)
            section('Rim '+side,'wheels',(0,sg*988,0),'wheels')
            wheel(c,n)
            section('Steel wheel '+side,'wheels',(0,sg*988,0),'wheels')
            steel(c,n)
            section('Wheel cover '+side,'wheels',(0,sg*1189,0),'wheels')
            wheel_cover(c,n)
            section('Lug nuts '+side,'wheels',(0,sg*1190,0),'wheels')
            nuts(c,n)
            brake(c,n,side,sg)
            suspension(c,n,side,sg)

