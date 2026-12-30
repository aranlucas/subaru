"""Serviceable FB25 / Lineartronic and hydraulic assemblies.
Design axes are X rearwards, Y towards the passenger, Z up, in mm.
"""
from geometry import *


def top_label(center, text, w, h, mat='White'):
    c=V(center)
    lettering(mat,text,lambda u,v,d: c+V((v*h,-u*w,d*.6)),.009)


def bolt_circle(center,axis,radius,count,size=6,angle=0):
    c=V(center)
    u,v,n=basis(axis)
    for a,b in circle(radius,count,angle=angle):
        bolt(c+u*a+v*b,n,size)


def clamp_band(point,axis,r):
    c=V(point)
    disc('Brushed',c,axis,r+1.5,13,24,1)
    disc('Steel',c+V(axis).normalized()*4,axis,r+2,2,24)
    u,v,d=basis(axis)
    block('Cast',c+v*r,(14,14,11),2,segs=1)
    bolt(c+v*(r+5),v,4)


def cap(c,r,text='',grip=False,mat='Yellow'):
    q=V(c)
    disc('Trim',q-UP*9,UP,r*.86,17,32,2)
    disc(mat,q,UP,r,12,36,2)
    ring(mat,q+UP*5,UP,r-5,2,32,5)
    for k in range(22):
        a=tau*k/22
        block(mat,q+V(((r-.4)*cos(a),(r-.4)*sin(a),0)),(3.5,3.4,9),0,(0,0,a))
    if text:top_label(q+UP*6.35,text,r*1.33,r*.33,'Gunmetal')
    if grip:block(mat,q+UP*12,(10,1.48*r,19),4,segs=2)


def harness(path,r=8,ribs=False):
    points=spline(path,5)
    tube('Rubber',points,r,9)
    if ribs:
        for i in range(1,len(points)-1):
            disc('Satin',points[i],points[i+1]-points[i-1],r+1.4,2.2,9)
    for i in range(3,len(points)-1,9):
        disc('Polymer',points[i],points[i+1]-points[i-1],r+1.8,8,10)


def apron_rail(sg):
    """Pressing under the lamp tab, air guide and hinge mounting plate."""
    def point(x,y,z):return V((x,sg*y,z))
    def seat(x):
        # The hinge plate is 8 mm thick and flush at its upper face.
        hinge=spec.HOOD_BRACKET[2]-8
        return curve([(418,956),(477,974),(565,974),(640,988),(706,1013),
                      (746,1023),(1080,1023),(1160,hinge),(1245,hinge)],x)

    # X, inner and outer transverse positions, crown height.
    profile=spline([(418,680,713,994),(480,673,718,1022),
            (567,672,718,1039),(657,674,717,1054),(691,680,722,1059),
            (774,682,746,1073),(923,681,746,1097),(994,666,742,1106),
            (1050,686,739,1110),(1102,688,737,1114),(1132,685,730,1115)],5)
    # Use the same stations for guide and pressing so the underside rib
    # can sit on the painted ledge without two overlapping flat faces.
    stations=[x for x,_,_,_ in profile if x>=480]+seq(10,1132,1245)[1:]
    # The lamp housing extends aft of the lens. Narrow the rail around
    # the housing and continue the flat under its upper mounting lug.
    rail=[]
    for x in stations:
        lo=curve([(480,693),(564,700),(671,708),(724,715),(865,716),
                  (983,696),(1134,703),(1180,715),(1245,716)],x)
        hi=curve([(480,753),(565,758),(634,761),(710,812),(904,813),(970,800),
                  (1100,779),(1146,772),(1205,755),(1245,748)],x)
        h=seat(x)
        # A shallow swage dies out before the strut dome. Roll the
        # upper edge inwards to support the guide at its narrowest.
        bead=4*ease((x-480)/62)*ease((991-x)/135)
        rail.append([point(x,y,z) for y,z in [
            (lo+10,794),(lo+3,797),(lo,804),(lo,h-61),(lo+bead,h-55),
            (lo+bead,h-37),(lo,h-31),(lo,h-25),(lo-3,h-20),(lo-12,h-13),
            (lo-14,h-7),(lo-13,h-3),(lo-9,h),
            (hi-7,h),(hi-2,h-2),(hi,h-7),(hi,804),(hi-3,797),(hi-10,794)]])
    grid('Crystal White Pearl',[row[::-sg] for row in rail],wrap=True)
    for row,n in [(rail[0],-BACK),(rail[-1],BACK)]:face('Crystal White Pearl',row,n)
    # Isolator beneath the rear screw of the headlamp mounting lug.
    block('Rubber',point(549,751,975),(26,18,2.2),1,segs=2)
    for x in (764,901,1059):
        bolt(point(x,757,seat(x)),UP,6)

    # A single moulded return seats on the pressing. Clear the battery
    # posts and fuse lid below the lip, and taper into the cowl end cap.
    guides=[]
    for x,lo,hi,h in profile:
        z=seat(x)
        guides.append([point(x,y,v) for y,v in [
            (lo+12,z+1.25),(lo+5,z+3),(lo+2,z+7),(lo+1,z+14),
            (lo,h-16),(lo+1,h-9),(lo+4,h-4),(lo+10,h-1),
            (lo+14,h),(hi-11,h),(hi-5,h-1),(hi-2,h-4),
            (hi,h-10),(hi,z+7),(hi-2,z+3),(hi-6,z+1),(hi-10,z)]])
    grid('Duct resin',[row[::-sg] for row in guides],wrap=True)
    for row,n in [(guides[0],-BACK),(guides[-1],BACK)]:face('Duct resin',row,n)
    tube('Garnish',[row[2] for row in guides],1.55,6)
    tube('Rubber',[row[6] for row in guides],3,9)
    tube('Engine polymer',[row[11] for row in guides],2.3,7)
    # Seat the push clips normal to the sloped crown, inside the lip.
    for j in (7,16,26,34,44):
        p=mix(guides[j][8],guides[j][9],.6)
        axis=(guides[j+1][8]-guides[j-1][8]).cross(RIGHT).normalized()
        lathe('Instrument',p,axis,[(10,-2),(10,.2),(9.4,1.3),(8.2,1.8),
              (6.4,1.8),(5.6,1),(5.6,-2)],20,False)
        disc('Garnish',p+axis,axis,5,3,18,1)


def apron(sg,top):
    """Inner fender pressings between the side rail, strut dome and cowl."""
    # The tower studs, centre and damper all share the repair drawing's
    # datum. The painted crown curves around them without a second cap.
    def metal(x,y,z):return V((x,sg*y,z))
    inner=[]
    for x in seq(57,822,1168):
        rear=ease((x-1021)/132)
        opening=sqrt(max(0,106**2-min(106,abs(x-top.x))**2))
        y0=abs(top.y)+opening
        z0=curve([(822,829),(879,865),(931,892),(1012,896),(1091,888),(1168,918)],x)
        outer=curve([(822,959),(929,979),(1033,981),(1112,1028),(1168,1064)],x)
        h=outer-z0
        inner.append([metal(x,mix(y0,738,t)-rear*38*(1-t),
                             z0+h*j+inc) for t,j,inc in [
             (0,0,-15),(.07,0,0),(.15,.036,4),(.27,.112,5),(.38,.165,3),
             (.45,.22,3),(.55,.47,2),(.68,.76,1),(.71,.88,1),
             (.77,.95,0),(.87,1,0),(1,1,-6)]])
    grid('Crystal White Pearl',inner,outside=UP)
    tube('Grip',[row[4] for row in inner],2.2,7)
    # Close the gap under the rear edge of the cowl with the upturned
    # rear apron, including the embossing around the removable end cap.
    join=[]
    for y in seq(48,397,735):
        dy=y-abs(top.y)
        radius=sqrt(max(0,109**2-min(109,abs(dy))**2))
        x0=max(1034,top.x+radius)
        edge=ease((y-560)/152)
        z=887-(1-ease((y-405)/81))*38+29*edge
        join.append([metal(mix(x0,1183,t)-j*edge,y,mix(z,1065,h)-d)
                     for t,h,d,j in [(0,0,7,0),(.13,.08,5,1),(.24,.16,0,3),
                     (.47,.28,0,5),(.62,.41,5,7),(.71,.67,0,11),
                     (.79,.89,0,12),(.95,.98,0,13),(1,1,0,16)]])
    grid('Crystal White Pearl',join,outside=-BACK)
    for base in (497,651):
        pipe('Grip',[join[i][n] for i,n in
             [(int((base-397)/338*48),k) for k in range(2,8)]],3.9,8)
    cover=[]
    for t in seq(27):
        x=988+205*t
        h=curve([(988,1055),(1068,1092),(1135,1106),(1193,1117)],x)
        y=mix(463,540,t)
        cover.append([metal(x,mix(y,689,u),h+z) for u,z in
                  [(0,-23),(.036,-33),(.16,-44),(.36,-61),(.56,-76),
                   (.8,-98),(.91,-101),(.983,-110),(1,-132)]])
    grid('Duct resin',cover,outside=UP)
    tube('Garnish',[r[4] for r in cover],2.1,6)
    for r in (cover[0],cover[-1]):
        grid('Engine polymer',[r,[p-UP*8 for p in r]])
    for t in (6,19):
        p=cover[t][6]
        disc('Instrument',p,UP,9,7,16,1)
        disc('Garnish',p+UP*4,UP,6,2,16,.5)
    # Stamped concentric ribs and a slightly domed rubber dust cover.
    ring('Grip',top-UP*6,UP,82,2.32,56)
    ring('Satin',top+UP*7,UP,44,2.5,38)
    disc('Trim',top+UP*12,UP,32,6,28,2)
    ring('Rubber',top+UP*15,UP,28,1.15,32)
    for p in spec.TOWER_BOLTS[0]:
        pin=V(spec.handed(p,sg))
        disc('Handle',pin-UP*3,UP,13.5,6,24,2)
        ring('Steel',pin,UP,9.5,1.43,19)
    for angle in (2.2,2.56,2.86,3.48):
        x=top.x+112*cos(angle)
        q=metal(x,abs(top.y)+112*sin(angle),top.z-11)
        disc('Gap',q,UP,4.3,5,15)


def bay():
    section('Engine cradle','body')
    for sg in [-1,1]:
        apron_rail(sg)
        block('Satin',(620,sg*561,661),(537,320,71),23)
        block('Crystal White Pearl',(1069,sg*577,844),(398,332,107),42)
        top = V(spec.tower(True,sg))
        lathe('Crystal White Pearl',top,UP,[(157,-154),(139,-79),(132,-33),
              (114,-12),(101,-2),(88,0),(83,-4),(58,-7)],42,False,True)
        ring('Handle',top-UP*7,UP,91,3,32,6)
        disc('Rubber',top-UP,UP,47,18,30,4)
        disc('Satin',top+UP*7,UP,31,7,24,3)
        for point in spec.TOWER_BOLTS[0]:
            stud=V(spec.handed(point,sg))
            ring('Steel',stud,UP,10,1.5,20,6)
            bolt(stud,UP,8)
        block('Gunmetal',(802,sg*426,516),(965,111,182),25)
        for i in [74,75]:
            foot=V(spec.handed(spec.CROSS[i],sg))
            disc('Rubber',foot-UP*62,UP,39,54,32,6)
            cylinder('Steel',foot-UP*96,foot,14,16)
            bolt(foot-UP*96,-UP,12)
        block('Satin',(725,sg*379,345),(511,89,94),24)
        block('Rubber',(696,sg*324,396),(142,144,84),19)
        bolt((694,sg*358,442),UP,13)
        block('Steel',(320,sg*522,696),(77,82,496),14)
        pipe('Trim',[(280,sg*535,899),(446,sg*648,947),(746,sg*709,904),(1120,sg*699,927)],10)
        apron(sg,top)
        for s in (-1,1):
            pipe('Crystal White Pearl',[top+V((-99,s*69,-76)),top+V((-78,s*74,-33)),
                       top+V((-41,s*97,-8)),top+V((9,s*103,-8))],5,8)
        # Cable clips and the engine-room loom along the wheel housing.
        harness([(565,sg*667,864),(732,sg*673,915),(903,sg*679,926),
                 (939,sg*552,904),(983,sg*470,936),(1066,sg*411,958),
                 (1124,sg*228,980)],10,True)
    disc('Steel',spec.COWL_GAUGE,UP,16,12,18,2)
    disc('Gap',spec.COWL_GAUGE,UP,8,14,20)
    block('Liner',(1215,0,828),(79,1397,471),31)
    block('Satin',(1144,0,1032),(90,1327,74),19)
    block('Trim',(1125,0,1054),(96,1343,67),22)
    for y in range(-600,600,18):
        block('Liner',(1107,y,1086),(53,8,4),1,segs=1)
    # Radiator tie bar and hood latch. The rubber stops are on the tie bar.
    block('Satin',(239,0,919),(137,1100,62),17)
    for y in [-520,-433,-298,-85,85,298,433,520]:
        disc('Steel',(245,y,948),UP,12,7,18)
        bolt((245,y,953),UP,7)
    # Open striker pocket. Keep the barrel of the release on the
    # driver's side, clear of the snorkel on the other side of the slot.
    def rim(x0,x1,y0,y1,z,r):
        return [V((x,y,z)) for x,y in rounded([(x0,y0),(x1,y0),
                (x1,y1),(x0,y1)],r,5)]
    base=rim(171,248,-68,24,947,8)
    mouth=rim(178,201,-22,22,970,5)
    floor=[p-UP*19 for p in mouth]
    face('Steel',base,-UP)
    grid('Steel',[base,rim(171,248,-68,24,968,8),rim(170,249,-69,25,969,9),
         rim(170,249,-69,25,971,9),rim(171,248,-68,25,972,8),
         rim(172,247,-67,24.5,972,7),rim(175,204,-24,23.8,972,6),
         rim(177,202,-23,23,971.6,6),mouth],wrap=True)
    grid('Gunmetal',[mouth,floor],wrap=True)
    face('Liner',floor,UP)
    # A transverse fork cradles the cross pin. Its forward jaw is
    # shorter so the pin can sweep forwards as the bonnet rises.
    fork=rounded([(178,951),(178,961),(181,961),(185,954),(195,954),
                  (198,966),(201,966),(201,951)],1.3,3)
    slab('Cast',[(x,-4,z) for x,z in fork],RIGHT*8)
    # Pivot, release paddle and two flanged mounting bolts.
    for x,y in [(230,9),(233,-51)]:
        bolt((x,y,972),UP,6)
    pivot=V((202,-40,974))
    disc('Gunmetal',pivot,UP,11,6,20,1)
    pipe('Cast',[pivot+BACK*13,pivot,pivot+V((-15,-4,4)),
            pivot+V((-26,-12,6))],4.5,10)
    disc('Steel',pivot+UP*3,UP,6.2,6,16,1)
    ring('Brushed',pivot+UP*6,UP,4,1,16,6)
    block('Trim',(176,-53,980),(14,30,9),4,rot=(0,0,-.28))
    # The front hood pads just meet the flat tops of the rubber stops.
    for sg in [-1,1]:
        foot=V((210.5,sg*371.35,950))
        lathe('Trim',foot,UP,[(13,-2),(13,3),(12.5,4),(11,5),(11,24)],24,False,True)
        for z in (8,13,18):ring('Rubber',foot+UP*z,UP,11,1.6,20,6)
        lathe('Rubber',foot,UP,[(12,21),(13,22),(13,30.4),(12,32.4),
              (10,33.35)],24,False,True)
    block('Yellow',(260,-198,951),(41,129,2))
    for i in range(4):block('Trim',(247+i*7,-197,952.4),(2,109-i%2*18,.9))
    # Front subframe, steering rack ends and the interconnecting shaft.
    block('Gunmetal',(866,0,296),(212,879,115),33)
    section('EPS rack','suspension',(0,0,-125),'steering')
    disc('Cast',(883,0,340),RIGHT,36,773,20,3)
    for y in [-311,-264,201,276]:
        disc('Gunmetal',(883,y,340),RIGHT,46,24,18,2)
    cylinder('Steel',(883,-275,340),(1537,-365,908),17,18)
    disc('Cast',(917,-287,370),(1,0,1),51,142,18,4)
    for y in [-418,-328]:
        disc('Rubber',(925,y,294),RIGHT,39,32,18,4)


def block_and_heads():
    section('Crankcase','engine',(-154,0,113),'oil')
    block('Cast',(688,0,524),(436,378,367),64)
    for x in [505,554,693,718,852,889]:
        block('Aluminum',(x,0,515),(12,390,350),5,segs=2)
    disc('Cast',(700,0,492),BACK,179,462,48,8)
    for sg in [-1,1]:
        n=RIGHT*sg
        for x in (602,776):
            disc('Steel',(x,sg*197,533),n,106,217,32,9)
            for d in (155,205,240,254):
                disc('Cast',(x,sg*d,533),n,108,9,28,2)
        block('Cast',(693,sg*272,555),(382,128,280),32)
        block('Rubber',(693,sg*328,555),(374,11,281),5,segs=2)
        block('Aluminum',(693,sg*361,555),(365,68,268),31)
        for i in range(5):
            block('Cast',(536+i*78,sg*392,553),(14,17,194),5,segs=2)
        for z in [450,647]:
            for x in [544,692,840]:bolt((x,sg*396,z),n,8)
        for x in (602,776):
            disc('Gunmetal',(x,sg*393,550),n,28,18,18,2)
    # Cast timing cover, service fasteners and bellhousing register.
    for side in [-1,1]:
        disc('Cast',(477,side*254,587),BACK,111,70,33,7)
        disc('Aluminum',(440,side*254,587),-BACK,94,15,26,4)
        bolt_circle((432,side*254,587),-BACK,79,7,6)
    block('Cast',(457,0,520),(69,630,242),32)
    for y in range(-243,244,81):
        bolt((421,y,430),-BACK,8)
    disc('Steel',(915,0,488),BACK,186,43,42,5)
    bolt_circle((937,0,488),BACK,165,10,8)
    section('Oil pan and drain','engine',(-282,0,-182),'oil')
    block('Cast',(651,0,338),(336,328,98),30)
    block('Steel',(651,0,298),(321,294,28),14)
    block('Satin',(683,0,279),(265,249,93),32)
    for s in [-1,1]:
        for x in [530,592,654,716,778]:
            bolt((x,130*s,284),-UP,7)
    disc('Copper',(613,-41,234),-UP,16,4,20)
    bolt((613,-41,232),-UP,13)
    section('Oil filler and level','engine',(-242,-164,301),'oil')
    pipe('Satin',[(506,-302,527),(497,-325,688),(432,-347,785),(418,-339,871)],27,14)
    cap((418,-339,873),32,grip=True)
    pipe('Steel',[(641,211,358),(490,188,624),(432,208,769),(423,206,894)],7)
    ring('Yellow',(423,206,906),BACK,17,6,24,7)
    section('Oil filter','engine',(-326,-482,423),'oilFilter')
    c=V((454,-245,763))
    disc('Cast',c,UP,63,43,32,5)
    ring('Steel',c+UP*20,UP,52,6,28)
    disc('Rubber',c+UP*27,UP,47,8)
    lathe('Gloss',c,UP,[(42,28),(45,31),(44,37),(43,39),(43,117),(41,123),(37,126),(22,127),(2,127)],36,False,True)
    for h in [44,48,53]:
        ring('Satin',c+UP*h,UP,43,.7,27,5)
    for i in range(4):
        block('White',(410.5,-245,822+i*6),(1,37-i%2*8,2))
    ring('Trim',c+UP*126,UP,31,1.2,32)
    # Four separate ignition coils, ceramic insulation and plug threads.
    for sg,hand in [(-1,'L'),(1,'R')]:
        n=RIGHT*sg
        section('Coil harness '+hand,'engine',(-194,sg*468,167),'plugs')
        harness([(601,sg*452,601),(696,sg*455,668),(776,sg*459,601),(856,sg*438,705),
                 (981,sg*367,834),(1135,sg*243,911)],9,True)
        for i,x in enumerate([602,776]):
            section('Spark plug '+hand+str(i+1),'engine',(-174+i*361,sg*426,68+i*121),'plugs')
            c=V((x,sg*360,549))
            disc('Machined',c-n*12,n,10,46,14)
            for j in range(9):
                ring('Steel',c-n*(30-j*3),n,10,1,14,4)
            disc('Cast',c+n*6,n,16,18,6)
            disc('Porcelain',c+n*37,n,11,50,17)
            for j in range(5):
                ring('Porcelain',c+n*(17+j*4),n,11,1.8,14,5)
            disc('Brass',c+n*67,n,6,14,14)
            disc('Rubber',c+n*76,n,18,42,19,4)
            block('Satin',c+n*98,(57,32,55),9)
            block('Polymer',c+n*98+UP*28,(30,24,23),5,segs=2)

def accessories():
    section('Alternator','electrical',(-408,297,384),'alternator')
    c=V((519,146,760))
    disc('Steel',c,BACK,89,194,40,9)
    disc('Copper',c,BACK,83,200,40,6)
    disc('Gunmetal',c,BACK,74,203,36,3)
    for d in (-102,-55,0,56,102):
        disc('Cast',c+BACK*d,BACK,90,12,42,3)
    for k in range(21):
        a=k*tau/21
        v=V((0,cos(a),sin(a)))
        block('Aluminum',c+v*86,(216,13,11),3,(a,.066,0),1)
        cylinder('Cast',c-BACK*112+v*36,c-BACK*109+v*84,5,6)
    disc('Gunmetal',c-BACK*112,BACK,37,29,28)
    bolt_circle(c-BACK*113,-BACK,67,6)
    block('Cast',(558,173,691),(133,160,75),16)
    block('Trim',(579,137,850),(51,43,40),7)
    harness([(579,137,859),(593,69,912),(648,19,905),(781,-17,820)],10,True)
    section('Accessory belt','engine',(-559,0,72),'belt')
    # External tangents of a closed loop around four accessory pulleys.
    pulleys=[(-181,639,68),(-76,437,68),(94,459,53),(149,760,43),(-58,787,39)]
    belt=[]
    for i,(y,z,r) in enumerate(pulleys):
        v=V((390,y,z))
        disc('Gunmetal',v,BACK,r-1,43,32,3)
        for j in [-20,-14,-8,0,8,14,20]:
            disc('Steel',v+BACK*j,BACK,r,2.4,25)
        disc('Cast',v-BACK*24,BACK,r*.72,9,27,2)
        disc('Trim',v-BACK*31,BACK,r*.55,6,24,1)
        bolt(v-BACK*34,-BACK,12)
        disc('Steel',v+BACK*37,BACK,r*.59,51,22)
        def tangent(d):
            y1,z1,r1=pulleys[(i+d)%len(pulleys)]
            delta=V(((y1-y)*d,(z1-z)*d))
            angle=atan2(delta.y,delta.x)
            return angle-pi/2+atan2((r-r1)*d,sqrt(max(1,delta.length_squared-(r-r1)**2)))
        a=tangent(-1)
        b=tangent(1)
        while b<a:b+=tau
        belt.extend(v+V((0,(r+3)*cos(t),(r+3)*sin(t))) for t in seq(11,a,b))
    for mat,start,end in [('Rubber',-17,17),('Trim',-18,-15),('Trim',15,18)]:
        grid(mat,[[v+BACK*off for v in belt] for off in (start,end)],wrap=True)
    for off in (-17,17):tube('Rubber',[p+BACK*off for p in belt],3.6,6,True)
    section('Belt guard','engine',(-403,81,308),'belt')
    block('Satin',(392,8,861),(137,420,57),25)
    block('Rubber',(398,8,835),(153,463,29),13)
    for s in [-1,1]:bolt((397,s*218+8,850),UP,6)
    section('Compressor','engine',(-160,-224,101))
    disc('Cast',(556,-157,692),BACK,84,216,28,9)
    for j in range(4):disc('Aluminum',(475+j*47,-157,692),BACK,86,9,26)
    for i in range(2):
        # Black refrigerant hose, crimped into bright ends at the pump.
        pipe('Rubber',[(536,-148-i*31,769),(521,-191-i*27,838),(503,-233-i*45,926),
                    (539,-361-i*37,931),(470,-413-i*45,877),(344,-434-i*42,790)],9-i,10)
        disc('Steel',(536,-164-i*37,799),UP,16,29,15)
    disc('Amber',(534,-314,954),UP,12,28,14,3)
    # Upper plenum and four molded intake runners curve into the two banks.
    section('Intake manifold','engine',(-101,31,395))
    block('Gloss',(750,0,843),(246,211,171),53)
    block('Polymer',(815,0,922),(182,210,42),19)
    for sg in [-1,1]:
        for j in range(2):
            x=634+141*j
            route=[(x,0,905-j*4),(x,sg*79,925-j*3),(x,sg*201,917),
                   (x,sg*275,872),(x,sg*299,797),(x,sg*264,707),(x,sg*259,655)]
            pipe('Gloss',route,51,16,5)
            for a in [-27,-16,21]:
                pipe('Polymer',[(q+a,y,z+42) for q,y,z in route[:-2]],4,6)
            for y in [95,176]:
                ring('Satin',(x,sg*y,922),RIGHT,51,3.6,22,6)
            disc('Cast',(x,sg*259,684),UP,58,31,18,3)
            for d in [-1,1]:bolt((x+d*48,sg*275,714),UP,6)
        harness([(572,sg*362,748),(666,sg*352,780),(782,sg*365,749),(875,sg*353,827),(1018,sg*279,822)],12,True)
    block('Gloss',(702,0,964),(260,104,18),8)
    for x in range(586,827,21):block('Polymer',(x,0,975),(4,101,8),1,segs=1)
    for y in range(-44,49,22):block('Satin',(702,y,976),(250,3,8),1,segs=1)
    disc('Cast',(921,0,927),BACK,61,136,26,4)
    clamp_band((926,0,927),BACK,63)
    from intake_cover import cover
    cover()
    section('Fuel rail','engine',(-89,-254,307),'fuelLines')
    for sg in [-1,1]:
        tube('Brushed',[(555,sg*329,682),(805,sg*326,679),(850,sg*318,746)],11,12)
        for x in [606,770]:
            disc('Cast',(x,sg*328,680),BACK,18,21,14)
            disc('Steel',(x,sg*328,646),UP,10,70,12)
            block('Satin',(x,sg*339,675),(28,41,25),5,segs=1)
        pipe('Steel',[(850,sg*318,746),(885,sg*310,780),(985,sg*268,775),(1159,sg*236,690)],7,9)


def air_intake():
    section('Air box lower','filters',(-157,426,195),'airFilter')
    # Open tray, flange, panel filter, clips and a lid with a rear pivot.
    block('Satin',(584,548,718),(254,223,32),13)
    for i in [-1,1]:
        block('Satin',(584,548+103*i,790),(258,18,160),8)
        block('Satin',(584+121*i,548,790),(18,218,160),8)
        block('Trim',(584,548+107*i,864),(266,23,12),4,segs=2)
        block('Trim',(584+124*i,548,864),(22,222,12),4,segs=2)
        for x in range(487,699,37):
            block('Trim',(x,548+i*112,798),(8,8,124),2,segs=1)
    section('Air filter','filters',(-98,528,477),'airFilter')
    for s in (-1,1):
        block('Rubber',(584,548+s*94,862),(233,12,22),4,segs=2)
        block('Rubber',(584+s*111,548,862),(13,188,22),4,segs=2)
    grid('Filter',[[V((477+i*3.4,y,860-44*(i%2))) for y in (456,640)] for i in range(64)],smooth=False)
    for y in [459,546,634]:block('Filter',(584,y,840),(208,4,42))
    section('Air box lid','filters',(5,594,744),'airFilter')
    block('Duct resin',(584,548,892),(266,239,48),17)
    block('Engine polymer',(608,562,914),(172,179,28),13)
    for i in range(-5,6):block('Engine polymer',(553,553+i*17,925),(171,4,8),1,segs=1)
    for s in [-1,1]:
        block('Steel',(483,548+s*73,907),(57,23,21),5,segs=2)
        disc('Chrome',(456,548+s*73,892),RIGHT,7,39,14)
        disc('Steel',(712,548+s*73,882),RIGHT,9,46,14)
    section('Air inlet and duct','filters',(-450,273,275),'airFilter')
    # Wide snorkel collects ambient air from above the radiator support.
    # The leading edge clears the latch, hood insulation and fasteners.
    # Each section is taken normal to the fender-to-radiator transition.
    rows=[]
    inlet=[(159,27,334,964,28),(190,27,338,971,36),
        (232,27,372,977,39),(271,28,421,983,51),(313,43,470,984,66),
        (337,135,493,979,79),(355,239,516,969,84),(379,298,539,960,91),
        (409,391,561,938,87),(437,470,593,908,87),(464,492,613,845,94)]
    for x in seq(49,159,464):
        lo,hi,top,depth=[curve([(r[0],r[k]) for r in inlet],x) for k in range(1,5)]
        r=min(15,depth*.42)
        row=rounded([(lo,-depth),(hi,-depth),(hi,0),(lo,0)],r,5)
        rows.append([V((x,y,top+z+3*sin(pi*(y-lo)/(hi-lo)))) for y,z in row])
    grid('Duct resin',rows,wrap=True)
    tube('Trim',rows[0],4,7,True)
    face('Liner',[v+BACK*25 for v in rows[0]])
    for y in (49,316):
        disc('Instrument',(234,y,978),UP,12,5,16,2)
        disc('Garnish',(234,y,981),UP,8,4,16,1)
        bolt((234,y,981),UP,5)
    for y in (314,341):
        tube('Duct resin',[(x,y,976+(x-213)*.143) for x in range(213,275,9)],2.1,7)
    route=[(668,511,891),(735,479,908),(787,408,910),(918,375,953),(1029,279,965),(1034,72,959),(977,0,933)]
    pipe('Satin',route,54,20)
    for i in range(10):
        p=V((825+i*10,400-i*3,924+i*3))
        disc('Trim',p,(1,-.29,.26),57,6,22,2)
    clamp_band((750,456,907),(.55,-.7,.21),56)
    block('Satin',(1031,146,968),(143,243,88),32)
    block('Trim',(1031,146,1013),(125,224,7),3)
    block('Polymer',(706,467,964),(72,41,27),8)
    harness([(716,475,976),(805,544,944),(887,623,941),(1049,658,952)],6,True)

def electrical():
    # Q-85 battery envelope, terminal/cable clamps, hold-down and J bolts.
    section('Battery','electrical',(-332,-493,541),'battery')
    block('Liner',(580,-545,695),(220,302,48),14)
    block('Gunmetal',(580,-545,789),(181,262,190),13)
    block('Satin',(580,-545,859),(192,276,46),11)
    block('Rubber',(580,-545,885),(189,270,23),8)
    for i in range(6):
        y=-638+37*i
        disc('Satin',(577,y,898),UP,15,8,16,2)
        block('Trim',(577,y,902),(4,20,2))
        block('Trim',(577,y,902),(19,4,2))
    for i in range(7):block('Trim',(489,-660+38*i,785),(7,9,112),2,segs=1)
    block('White',(532,-571,898),(39,163,2))
    top_label((535,-571,900),'Q-85',80,17,'Trim')
    for side in [-1,1]:
        y=-545+side*102
        disc('Steel',(636,y,904),UP,13,31,16)
        ring('Aluminum',(636,y,912),UP,14,5,16)
        block('Cast',(634,y+17*side,910),(29,18,17),4,segs=2)
        bolt((633,y+19*side,919),UP,5)
        disc('Cast',(580+103*side,-545,804),UP,4,267,10)
        bolt((580+103*side,-545,928),UP,7)
    block('Satin',(580,-545,919),(221,21,16),5,segs=2)
    block('Red',(638,-450,926),(72,90,41),12,(0,.04,-.38))
    pipe('Red',[(607,-403,871),(621,-411,916),(638,-411,928),(644,-463,928)],14,9)
    block('Warning stripe',(564,-479,902),(47,112,3),1)
    for row in range(6):
        block('Dash grain',(545+row*7,-479,904),(1.8,89-row%2*18,.9))
    for size in [(29,5,2),(5,29,2)]:block('Ruby',(638,-443,947),size)
    harness([(648,-456,912),(686,-437,904),(716,-455,875),(749,-524,889)],11,True)
    harness([(636,-647,910),(649,-684,888),(713,-681,902),(793,-688,971)],10,True)
    block('White',(486,-596,822),(2,108,47))
    for i in range(11):
        block('Liner',(484,-646+i*9,823),(2,2+i%2,32))
    section('Relay tray','electrical',(-68,-593,209),'fuses')
    block('Satin',(789,-563,875),(185,204,93),12)
    for i in range(5):
        for j in range(5):
            x=725+27*i
            y=-646+j*22
            block(['Coolant','Red','Amber','Yellow','Tank'][(j+i)%5],(x,y,922),(20,15,29),3,segs=1)
            block('Brass',(x,y,937),(11,2,1))
    for x in [736,785,834]:block('Polymer',(x,-499,931),(41,46,45),6,segs=2)
    section('Fuse box lid','electrical',(-98,-455,692),'fuses')
    block('Duct resin',(789,-563,956),(194,210,51),15)
    block('Engine polymer',(789,-563,980),(172,184,6),3)
    for x in (700,868):
        tube('Trim',[(x,y,970) for y in range(-646,-458,10)],3.8,6)
    for s in [-1,1]:block('Trim',(771,-563+103*s,944),(83,18,30),5,segs=2)
    top_label((788,-563,984),'FUSE  RELAY',103,13,'Trim')
    section('ABS hydraulics','brakes',(95,397,326),'lines')
    block('Cast',(829,602,909),(100,104,107),9)
    block('Trim',(829,661,913),(105,42,123),8)
    disc('Gunmetal',(829,526,911),RIGHT,42,74,28)
    for j in range(5):
        x=790+j*18
        disc('Brass',(x,583,968),UP,8,20,6)
        pipe('Steel',[(x,583,966),(x,582,996+j*3),(x+92,560+j*8,1000),(958,441+j*10,906),
                      (1067,475,860),(1145,369,836+j*4)],4,8)
    section('Brake fluid reservoir','brakes',(131,-255,492),'brakeFluid')
    disc('Satin',(1124,-364,824),BACK,122,65,36,10)
    ring('Gunmetal',(1113,-364,824),BACK,118,6,32)
    disc('Cast',(1047,-364,832),BACK,44,143,28,6)
    block('Tank',(1045,-364,920),(121,98,94),19)
    block('Porcelain',(1045,-364,933),(122,102,12),5,segs=2)
    cap((1024,-364,982),29,'DOT')
    disc('Tank',(1024,-364,967),UP,25,17,24,2)
    for j in [-1,1]:
        pipe('Brushed',[(1033,-364+32*j,827),(988,-386+30*j,855),
                        (1052,-413+31*j,892),(1158,-434,840+17*j)],5,8)


def cooling():
    section('Radiator core','cooling',(-483,0,57),'radiator')
    block('Gunmetal',(274,0,645),(55,831,441),13)
    # The folded fins sit between the end tanks. The fans live behind the core.
    for i in range(80):block('Steel',(244,0,440+i*5),(8,820,2))
    for i in range(53):block('Cast',(243,-390+i*15,641),(6,2,394))
    for s in [-1,1]:
        block('Satin',(274,s*409,636),(82,65,477),15)
        block('Steel',(287,s*431,640),(49,15,407),6)
        for z in range(443,884,25):
            block('Trim',(245,s*413,z),(31,61,7),2,segs=1)
        for z in [419,865]:block('Trim',(285,s*230,z),(67,467,41),11)
        cylinder('Trim',(290,s*367,861),(313,s*367,931),20,18)
    # The first surface visible through the grille is the dark A/C
    # condenser. Its end tanks and air seals keep daylight out of the duct.
    section('Condenser','cooling',(-563,0,17),'radiator')
    block('Air guide',(215,0,631),(21,839,510),7)
    for y in range(-403,404,24):
        block('Liner',(202,y,628),(3,2,481))
    for z in range(389,880,7):
        block('Air guide',(201,0,z),(5,811,2))
    for sg in [-1,1]:
        cylinder('Liner',(218,sg*415,388),(218,sg*415,886),16,20,4)
        block('Blackout',(199,sg*444,713),(63,44,337),9)
        block('Air guide',(174,sg*408,419),(95,40,105),7)
    # Full depth air dam and undertray seal the lower opening to the
    # condenser. A stepped floor keeps the underside edge below the vanes.
    block('Air guide',(176,0,351),(148,865,53),7)
    block('Air guide',(209,0,379),(45,865,56),5)
    block('Liner',(345,0,325),(363,959,23),9)
    block('Blackout',(200,0,912),(42,861,70),9)
    section('Cooling fans','cooling',(-189,0,341),'radiator')
    for sg in [-1,1]:
        c=V((328,sg*195,651))
        lathe('Satin',c,BACK,[(194,-27),(197,-21),(196,22),(190,28),(186,22),(186,-25)],42)
        disc('Gunmetal',c,BACK,69,69,30,8)
        disc('Satin',c+BACK*35,BACK,58,14,26,3)
        bolt(c+BACK*44,BACK,11)
        for i in range(7):
            a=i*tau/7
            def fanblade(t,k):
                angle=a+.38*t+k*(.62-.35*t)
                return c+V((-11+23*k-5*t,cos(angle)*(56+126*t),sin(angle)*(56+126*t)))
            patch('Trim',fanblade,6,4,BACK)
        for a in range(4):
            q=circle(182,4,angle=.7)[a]
            n=V((0,*q))
            cylinder('Satin',c+BACK*35+n*.26,c+BACK*27+n*1.06,9,9)
            cylinder('Trim',c+BACK*27+n*.974,c+BACK*8+n*1.04,11,10)
        harness([c+BACK*36,c+V((31,105*sg,144)),c+V((18,154*sg,207)),(338,sg*356,871)],7)
    section('Coolant hoses','cooling',(-293,-342,571),'hoses')
    for path in [[(266,-34,876),(333,-34,874),(401,37,848),(477,46,759),(506,28,705)],
                 [(291,413,494),(348,401,444),(364,302,406),(425,200,419),(501,165,448)]]:
        pipe('Rubber',path,25,16,6)
        for index in [0,-2]:
            a,b=V(path[index]),V(path[index+1])
            clamp_band(a.lerp(b,.52),b-a,26)
    section('Expansion tank','cooling',(-393,-273,437),'coolant')
    block('Tank',(342,-302,782),(99,160,214),26)
    block('Pearl',(342,-302,802),(105,167,18),8)
    disc('Tank',(339,-318,892),UP,30,48,19,3)
    cap((339,-318,911),29,'COOL')
    pipe('Rubber',[(339,-318,905),(357,-302,922),(357,-239,926),(320,-217,881),(281,-219,852)],7)
    section('Radiator cap','cooling',(-672,-114,331),'coolant')
    disc('Steel',(270,-212,898),UP,29,112,21,4)
    disc('Machined',(270,-212,959),UP,35,16,22,3)
    block('Aluminum',(270,-212,957),(42,88,12),6)
    disc('Yellow',(270,-212,968),UP,28,4,22)
    top_label((270,-212,971),'HOT',29,9,'Red')
    section('Washer bottle','filters',(-319,-529,271),'washer')
    block('Tank',(420,-602,622),(107,166,225),22)
    pipe('Tank',[(423,-596,691),(413,-609,777),(414,-562,869),(440,-543,938)],29,16)
    disc('Porcelain',(439,-543,927),UP,45,36,21,4)
    cap((439,-543,956),42)
    tube('Brass',[(430,-563,965),(441,-571,965),(449,-544,965),(441,-516,965),(430,-525,965),(430,-563,965)],2)
    for j in [-1,0,1]:tube('Brass',[(433,-543,965),(451,-544+j*13,965)],2)

def driveline():
    # Bellhousing leads to the CVT case. The front differential is integral
    # to the transaxle, but its separate oil circuit is tracked independently.
    section('CVT bell','drivetrain',(69,0,221),'cvt')
    lathe('Cast',(926,0,491),BACK,[(191,-12),(199,-5),(196,14),(180,25),
          (170,66),(167,100),(126,146),(110,168),(66,170),(71,8)],42)
    bolt_circle((949,0,491),BACK,182,13,9)
    for y,z in circle(163,12):
        cylinder('Cast',(948,y*1.17,491+z*1.17),(1091,y*.63,491+z*.63),9,8)
    section('Transmission','drivetrain',(363,-108,309),'cvt')
    lathe('Cast',(1066,0,444),BACK,[(101,-39),(144,-23),(163,12),(164,244),(155,274),
          (151,379),(130,432),(94,485),(85,525),(74,600),(60,682),(58,708)],40,False,True)
    block('Cast',(1281,0,428),(382,308,269),79)
    for k in range(8):
        x=1105+k*51
        disc('Steel',(x,0,444),BACK,164,7,26)
    for y,z in circle(158,14):
        cylinder('Aluminum',(1124,y,444+z),(1451,y,444+z),5.5,7)
    for x,r in [(1105,177),(1475,161),(1524,134),(1561,102),(1644,93),(1739,75)]:
        disc('Aluminum',(x,0,444),BACK,r,16,35,3)
        bolt_circle((x+9,0,444),BACK,r-9,8,7)
    # Output shaft steps down towards the rear carrier.
    disc('Cast',(1756,0,398),BACK,80,98,26,6)
    block('Cast',(1244,0,588),(266,235,48),24)
    harness([(1183,140,536),(1333,139,586),(1439,88,563),(1526,69,511),(1695,49,477)],12,True)
    section('CVT pan','drivetrain',(151,43,-217),'cvt')
    block('Satin',(1276,0,264),(381,307,79),22)
    block('Steel',(1276,0,297),(404,328,19),8,segs=2)
    for i in [-1,1]:
        for x in range(1098,1482,55):bolt((x,i*152,286),-UP,7)
    for y in range(-99,100,41):block('Gunmetal',(1279,y,229),(221,18,16),6,segs=2)
    bolt((1135,86,231.55),-UP,13)
    for isRear,x in [(False,FRONT),(True,REAR)]:
        code='rearDiff' if isRear else 'frontDiff'
        section(('Rear' if isRear else 'Front')+' differential','drivetrain',
                (188 if isRear else -137,0,125 if isRear else -77),code)
        center=V((x,0,AXLE))
        disc('Cast',center,RIGHT,110,205,34,18)
        for sg in [-1,1]:
            n=RIGHT*sg
            disc('Cast',center+n*99,n,72,38,27,5)
            disc('Gunmetal',center+n*119,n,37,31,24,3)
            ring('Steel',center+n*121,n,32,4,22)
            bolt_circle(center+n*119,n,56,6,6)
        disc('Cast',center,BACK,107,201,28,19)
        bolt(center-UP*110,-UP,12)
        bolt(center+BACK*99+UP*46,BACK,12)
        if isRear:
            disc('Steel',center+BACK*97,BACK,105,21,31,8)
            ring('Cast',center+BACK*102,BACK,98,9,32)
            bolt_circle(center+BACK*108,BACK,89,9,7)
            lathe('Cast',center,BACK,[(51,-206),(53,-151),(68,-138),(79,-86),(104,-54)],26,False,True)
            disc('Cast',(3471,0,351),BACK,63,31,22,4)
            for y in range(-75,77,22):
                block('Aluminum',(3750,y,351),(16,6,116),2,segs=1)
            for s in [-1,1]:
                cylinder('Cast',(3658,75*s,397),(3714,231*s,433),33,19,6)
                disc('Rubber',(3714,231*s,433),UP,43,79,20,8)
                bolt((3714,231*s,394),-UP,16)
    # Two tube sections with yokes, cross pins and flexible center support.
    for j,(a,b) in enumerate([((1801,0,401),(2521,0,366)),((2554,0,365),(3441,0,351))]):
        a,b=V(a),V(b)
        n=(b-a).normalized()
        section('Propeller shaft '+str(j+1),'drivetrain',(j*98,0,-118-115*j),'driveshaft')
        cylinder('Gunmetal',a,b,33,24,4)
        for p,d in [(a,n),(b,-n)]:
            disc('Cast',p,d,43,47,22,4)
            disc('Steel',p+d*33,d,41,12,20,2)
            disc('Cast',p-d*21,RIGHT,16,112,16,4)
            for s in [-1,1]:
                block('Steel',p+RIGHT*s*35,(71,21,51),9,segs=2)
                bolt(p+RIGHT*s*56-d*21,RIGHT*s,8)
        if j==0:
            ring('Rubber',b,n,55,14,24)
            ring('Steel',b,n,71,5,24)
            for s in [-1,1]:
                tube('Cast',[(2518,s*41,310),(2521,s*88,354),(2522,s*133,361)],11)
                bolt((2522,s*133,342),-UP,13)
    section('Fuel tank','body',(82,0,-169))
    for s in [-1,1]:
        block('Polymer',(3157,285*s,376),(571,404,210),74)
        block('Gunmetal',(3165,285*s,374),(569,413,22),10)
        for x in [2988,3331]:
            pipe('Steel',[(x,102*s,446),(x,107*s,296),(x,202*s,265),(x,420*s,266),
                          (x,483*s,325),(x,482*s,441)],12,7)
    block('Satin',(3170,0,449),(395,478,90),32)
    section('Fuel pickup and strainer','engine',(44,342,493),'fuelFilter')
    c=V((3219,273,382))
    disc('Tank',c,UP,62,186,24,6)
    disc('Filter',c-UP*24,UP,67,107,24,5)
    for a,b in circle(65,28):disc('Tank',c+V((a,b,-24)),UP,3.1,107,6)
    disc('Steel',c+UP*95,UP,88,14,27,3)
    bolt_circle(c+UP*102,UP,76,8,6)
    block('Trim',c+UP*115,(68,48,37),9)
    section('Fuel filler and feed','body',(91,234,-75),'fuelLines')
    path=[(3311,413,378),(3426,531,463),(3456,588,699),(3602,607,847),
          (3756,638,935),(3783,746,1030),(3783,809,1030)]
    pipe('Steel',path,26,15)
    clamp_band((3783,780,1030),RIGHT,27)
    for s in [-1,1]:
        pipe('Gunmetal',[(3219,273+s*22,496),(2959,239+s*18,425),(2702,289+s*15,340),
             (1566,289+s*14,340),(1250,263+s*18,506),(1159,s*236,690)],5,9)
    section('Exhaust')
    for s in [-1,1]:
        for x in (611,797):
            pipe('Steel',[(x,s*262,469),(x-43,s*238,369),(x+12,s*131,302),
                 (851,s*82,291),(981,188,288)],24,14)
    exhaust=[(941,159,295),(1082,211,288),(1428,249,284),(2269,231,272),
             (2768,226,275),(3106,54,272),(3381,24,263),(3596,177,249),
             (3681,346,280),(3831,522,309)]
    pipe('Steel',exhaust,27,14)
    for x,y,z,length,r in [(1211,225,289,242,64),(2081,233,284,420,61)]:
        disc('Brushed',(x,y,z),BACK,r,length,24,21)
        for s in [-1,1]:
            disc('Gunmetal',(x+length*.41*s,y,z),BACK,r+2,11,24,4)
            disc('Cast',(x+length*.61*s,y,z),BACK,43,13,24,3)
    # The rounded can and tailpipe are built together with the rear valance.
    # Clamps follow the oval end caps without protruding beneath the shell.
    for x in [3817,4282]:
        tube('Gunmetal',[(x,522+y,354+z) for y,z in circle(114,40,76)],4.2,8,True)
