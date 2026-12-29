"""Instrument panel, vents and steering controls in the SK cabin.

The driver sees +Y to the right on the instrument faces. All surfaces,
including the screens and printed legends, are part of the 3D mesh.
"""
from geometry import *


def label(fn, text, y, z, width, height, depth, mat='Printed ink'):
    lettering(mat,text,lambda u,v,h:fn(y+u*width,z+v*height,depth),.002,printed=True)


def rectangle(y,z,w,h,r=1):
    return rounded([(y-w/2,z-h/2),(y+w/2,z-h/2),(y+w/2,z+h/2),(y-w/2,z+h/2)],r,4)


def plate(fn,mat,path,depth=0,thick=0):
    line=[fn(y,z,depth) for y,z in path]
    face(mat,line)
    if thick:
        base=[fn(y,z,depth-thick) for y,z in path]
        grid(mat,[base,line],True)
        face(mat,base)


def stroke(fn,mat,path,d,r=.55,closed=False):
    tube(mat,[fn(y,z,d) for y,z in path],r,7,closed)


def radio():
    # Sloped piano-black surround with an inset 6.5-inch panel. The
    # raised lip at the bottom is also the shelf over the disc slot.
    def p(y,z,d=0):
        return V((1779+(1021-z)*.185+d,y,z))
    outline=rounded([(-103,1095),(103,1095),(104,889),(99,884),(0,882),
                     (-99,884),(-104,889)],4)
    plate(p,'Piano black',outline,0,29)
    stroke(p,'Garnish',outline,1,1.4,True)
    plate(p,'Instrument',rectangle(0,1020,152,82,1),.6)
    stroke(p,'Gunmetal',rectangle(0,1021,148,77,1.4),1.39,.4,True)
    plate(p,'LCD blue',rectangle(0,1021,147,76,1),1.25)
    # Backlit radio interface. Use self-contained example information.
    for z in (1054,987):
        plate(p,'LCD black',rectangle(0,z,147,10,.4),1.49)
        stroke(p,'Aluminum',[(-73,z+(5 if z<1000 else -5)),(73,z+(5 if z<1000 else -5))],1.61,.22)
    for i,key in enumerate(('FM','AM','SXM')):
        z=1040-i*18
        plate(p,'LCD tile' if not i else 'LCD black',rectangle(-64,z,17.2,17),1.71)
        label(p,key,-64,z,7 if i<2 else 10,2.55,1.93,'LCD white')
    stroke(p,'LCD white',[(-68,1053),(-64,1057),(-60,1053),(-61,1053),(-61,1051),(-67,1051),(-67,1053)],1.85,.34)
    for text,y,z,w,h in [('Radio',-45,1054,13,3.1),('FM',66,1054,6.2,3.1),
           ('94.5',-39,1040,14,3.7),('FM Stereo',-33,1032,26,3),
           ('Rock',-39,1025,13,3),('Now playing',-29,1018,31,3.1),
           ('Sound',-39,1005,16,2.8)]:
        label(p,text,y,z,w,h,1.92,'LCD white')
    for z in (1040,1032,1025,1018):
        stroke(p,'LCD white',rectangle(-51,z,2.5,2.8,.25),1.97,.3,True)
    stroke(p,'LCD tile',rectangle(-39,1005,24,5.2,2),1.88,.42,True)
    for i,key in enumerate(('Scan','Replay','HD Radio')):
        z=1041-i*13
        plate(p,'LCD black',rectangle(56,z,28,11,2),1.89)
        stroke(p,'LCD tile',rectangle(56,z,28,11,2),1.97,.3,True)
        label(p,key,56,z,2.1*len(key),2.4,2.12,'LCD white')
    for i,key in enumerate(('102.9','1010','94.5','90.3','88.5','Hold')):
        y=-62+i*22
        label(p,key,y,989,11,2.6,1.99,'LCD white')
        label(p,str(i+1),y+8,990,1.1,1.85,1.99,'LCD white')
        label(p,'AM' if i==1 else 'FM',y,985,5.3,2,1.99,'LCD tile')
    stroke(p,'LCD white',[(62,990),(65,987),(62,984)],1.81,.44)
    plate(p,'Interior silver',[(-93,978),(-74,982),(74,982),(93,978)],2,2)
    plate(p,'Vent black',rectangle(0,959,153,5,2),1.1)
    stroke(p,'Gunmetal',[(-79,961),(-74,956),(74,956),(79,961)],1.6,.61)
    plate(p,'Dash grain',rectangle(-90,960,14,7,1),2,.86)
    plate(p,'Printed ink',[(-92,960),(-90,962.2),(-88,960)],2.3)
    stroke(p,'Printed ink',[(-92,959),(-88,959)],2.5,.25)
    plate(p,'Instrument',rectangle(0,946,44,14,2),2,2)
    stroke(p,'Printed ink',[(-3,946),(0,949),(3,946),(2,946),(2,944),(-2,944),(-2,946)],2.4,.4)
    for row,keys in enumerate([('RADIO','PHONE','APPS'),('<','MEDIA','>')]):
        for j,text in enumerate(keys):
            y,z=(j-1)*42,929-12*row
            plate(p,'Piano black',rectangle(y,z,41,11.3,1),2,2)
            stroke(p,'Gunmetal',[(y-19,z+5.4),(y+19,z+5.4)],2.18,.32)
            if len(text)>1:
                label(p,text,y,z,3.35*len(text),3.1,2.65)
            else:
                for i in (-1,1):
                    a=y+i*2
                    plate(p,'Printed ink',[(a,z-1.6),(a+1.8*(j-1),z),(a,z+1.6)],2.6)
    n=V((1,0,.185)).normalized()
    for s in [-1,1]:
        c=p(s*81,926,3)
        lathe('Piano black',c,n,[(15,-4),(16,2),(15,5),(14,11),(13,14),(11,15)],44,False,True)
        ring('Gunmetal',c+n*2.2,n,15.7,.58,42)
        ring('Piano black',c+n*9.4,n,14.2,1.11,42)
        ring('Interior silver',c+n*14,n,12.3,1.1,42)
        disc('Instrument',c+n*14,n,11.5,2.6,40,1)
        label(p,'VOLUME' if s<0 else 'TUNE/SCROLL',s*81,944,19 if s<0 else 27,2.8,2.5)
    # Cast edge and four vertical louvres turn into the silver chin.
    for s in [-1,1]:
        def place(y,z,d):return p(y*s,z,d-2.3)
        outside=[(103,1104),(111,1109),(151,1088),(161,1076),(162,973),
                 (159,956),(115,887),(103,886)]
        plate(place,'Dash grain',rounded(outside,9),2,34)
        throat=rounded([(108,1079),(155,1072),(156,969),(153,953),(112,903),(108,905)],6)
        plate(place,'Vent black',throat,4)
        for y in [116,126,136,146]:
            z=910+(y-112)*1.32
            blade=[(y-1,z),(y+1,z),(y+1,1088-.124*y),(y-1,1088-.124*y)]
            plate(place,'Garnish',blade,7,5)
            stroke(place,'Gunmetal',[(y+.9,z+2),(y+.9,1086-.124*y)],7.3,.41)
        plate(place,'Piano black',rectangle(132,1026,8,37,3),11,6)
        plate(place,'Interior silver',rectangle(132,1026,4,31,1.4),12.5,2)
        pts=[(111,1081),(149,1075),(155,1072),(157,1066),(158,973),(157,959),
             (154,952),(144,936),(113,895)]
        stroke(place,'Interior silver',spline(pts,4),7,3.2)
        stroke(place,'Garnish',[(104,1088),(104,887)],3.3,3.8)
        stroke(place,'Gunmetal',[(102,1090),(102,887)],4.6,.8)
    climate()


def climate():
    def p(y,z,d=0):return V((1810+d+(817-z)*.079,y,z))
    plate(p,'Dash grain',rounded([(-118,871),(-112,760),(112,760),(118,871)],12),0,58)
    stroke(p,'Garnish',spline([(-111,866),(0,864),(111,866)],11),1.7,1.1)
    plate(p,'Instrument',rounded([(-111,824),(-107,788),(107,788),(111,824)],4),2,1)
    for z in [790,799,808,819]:
        stroke(p,'Garnish',[(-108,z),(108,z)],3,1)
    # Pressed chamfer around the hazard button.
    grid('Dash grain',[[p(y,z,d) for y,z in rounded([(-a,h),(a,h),(b,l),(-b,l)],3)]
         for a,b,h,l,d in [(58,31,858,828,.6),(47,28,851,829,2.9),(36,22,847,833,1.4)]],True)
    plate(p,'Piano black',rounded([(-39,848),(39,848),(23,832),(-23,832)],2),3,2)
    plate(p,'Hazard',rounded([(-34,846),(34,846),(21,835),(-21,835)],1.5),5,2)
    stroke(p,'Printed ink',[(-3.5,837),(0,843),(3.5,837)],5.3,.5,True)
    stroke(p,'Printed ink',[(0,841),(0,839)],5.39,.38)
    for s in [-1,0,1]:
        y=72*s
        z=814 if s else 808
        c=p(y,z,2)
        r=27 if s else 21
        lathe('Piano black',c,BACK,[(r+4,-7),(r+4,2),(r+3,4),(r,7)],40,False,True)
        lathe('Dash grain',c,BACK,[(r,5),(r,11),(r-2,15),(r-4,16)],44,False,True)
        for a,b in circle(r,52):
            cylinder('Instrument',c+V((5,a,b)),c+V((12,a*.97,b*.97)),.48,4)
        ring('Instrument',c+BACK*3,BACK,r+2.5,1,44)
        ring('Instrument',c+BACK*16,BACK,r-4,1.5,40)
        disc('Wheel skin',c+BACK*16,BACK,r-6,3,42,1)
        def faceplate(u,v,d):return c+V((d+18,u,v))
        if s>0:
            for u,v,labelText in [(-12,-1,'62'),(0,12,'72'),(12,-1,'82'),(0,-1,'A/C')]:
                label(faceplate,labelText,u,v,5.8,3.2,.3)
            for a in [-.92,.92]:
                stroke(faceplate,'Printed ink',[(16*sin(t),16*cos(t)) for t in seq(7,a*.32,a*1.14)],.32,.4)
            for i in [-1,1]:
                stroke(faceplate,'LCD tile' if i<0 else 'Hazard',[(i*15,-2),(i*14,-6)],.3,.8)
        elif s<0:
            label(faceplate,'AUTO',-8,-5,10,2.6,.4)
            for i in range(5):
                a=-1.39+.739*i
                x,h=13*sin(a),12*cos(a)
                stroke(faceplate,'Printed ink',[(x-2,h-1),(x+1,h-1),(x+2,h+1)],.6,.48)
                stroke(faceplate,'Printed ink',[(x-2,h+1),(x-2,h+2)],.5,.62)
            stroke(faceplate,'Printed ink',rectangle(5,-6,8,5,1),.4,.42,True)
            for i in [-1,0,1]:stroke(faceplate,'Printed ink',[(5+i*2,-8),(5+i*2,-6)],.4,.4)
        else:
            for i in range(10):
                a=i*.236-.608
                stroke(faceplate,'Printed ink',[(t*sin(a),t*cos(a)) for t in (10,11+i*.17)],.5,.6)
            label(faceplate,'AUTO',-4,0,7,2,.3)
            label(faceplate,'OFF',-4,-3,6,2,.3)
            stroke(faceplate,'Printed ink',rectangle(1,-7,8,3,1.4),.32,.45,True)
        if s>=0:
            stroke(faceplate,'Tell-tale',[(-2,-r+11),(2,-r+11)],.62,.6)
            stroke(faceplate,'Tell-tale',[(-r+9,2),(-r+8,0),(-r+9,-2)],.52,.62)


def info_display():
    # Recessed trip computer. Its hood starts behind the windshield
    # and grows out of the upper pad before meeting the main vents.
    sections_=[(1410,99,1115,1098),(1445,127,1146,1104),(1514,144,1176,1108),
               (1585,151,1192,1106),(1640,151,1195,1104),(1673,149,1195,1105)]
    rows=[]
    for x,w,top,bottom in sections_:
        pts=rounded([(-w*.766,bottom),(-w,bottom*.53+top*.47),(-w*.73,top),
                     (w*.73,top),(w,bottom*.53+top*.47),(w*.766,bottom)],9,6)
        rows.append([V((x,y,z)) for y,z in pts])
    grid('Dash pad',rows,True)
    face('Dash pad',rows[0])
    edge=rows[-1]
    inner=[V((p.x+3,p.y*.941,1147+(p.z-1147)*.835)) for p in edge]
    grid('Dash grain',[edge,inner],True)
    recess=[V((1591,p.y*.971,p.z+2)) for p in inner]
    grid('Instrument',[inner,recess],True)
    face('Vent black',recess)
    def p(y,z,d=0):return V((1596+d,y,z))
    plate(p,'LCD black',rectangle(0,1151,126,30,2),2,5)
    for t,y,w in [('92 F',-41,19),('11.8',-8,22),('MPG',12,12),('8:58',41,23)]:
        label(p,t,y,1151,w,5 if t=='MPG' else 10,2.6,'LCD white')
    for y in [73,90]:
        disc('Trim',p(y,1148,2),BACK,5,9,16,2)
        stroke(p,'Printed ink',[(y-1.8,1148),(y+1.8,1148)],6.6,.31)
    stroke(p,'Printed ink',[(90,1146),(90,1150)],6.6,.31)
    # Flat ledge between the shaded top readout and the main display.
    rows=[]
    for x,z,w in [(1658,1106,118),(1708,1104,115),(1754,1100,106),
                  (1762,1097,104),(1766,1093,104),(1768,1089,104)]:
        rows.append([V((x,y*w,z-1.3*y*y)) for y in seq(25,-1,1)])
    grid('Dash pad',rows,outside=UP)
    for j in [0,-1]:
        wall=[row[j] for row in rows]
        grid('Dash grain',[wall,[p-UP*51 for p in wall]])


def glove_door():
    """Recessed latch and convex knee pad on the actual lower hinge."""
    # The face rolls under at the knees. Return the outer lip to the
    # dashboard recess and leave space at the back for the filter.
    top=[(688,1693),(695,1709),(719,1731),(748,1746),(802,1763),
         (841,1769),(860,1770),(876,1768),(886,1765),(890,1758)]
    def skin(y,z,d=0):
        inside=ease((207-y)/49)
        outside=ease((y-565)/103)
        return V((curve(top,z)-12*inside-18*outside-4*((y-430)/264)**2+d,
                  y,z-4*outside))
    cross=seq(59,167,660)
    ribs=[]
    for y in cross:
        drop=ease((202-y)/35)+ease((y-625)/35)
        ribs.append([skin(y,z-10*drop*t,-12*drop) for z,t in
            [(689,-1),(694,-1),(705,-1),(729,-1),(752,-.62),(775,-.36),
             (800,0),(818,0),(841,0),(858,.05),(867,.42),(877,.74),
             (884,.91),(888,1),(890,1)]]+[skin(y,888-10*drop,-23),skin(y,881-10*drop,-55)])
    grid('Dash grain',ribs,outside=BACK)
    inside=[V((1696,r[0].y,729)) for r in ribs]
    grid('Dash grain',[[r[0] for r in ribs],inside],outside=-UP)
    for r in [ribs[0],ribs[-1]]:face('Dash grain',r)
    tube('Vent black',[r[-3] for r in ribs],2.1,7)
    def latch(y,z,d):return skin(y+381,z+852,d)
    throat=rectangle(0,0,128,32,9)
    plate(latch,'Vent black',throat,2,3)
    stroke(latch,'Garnish',throat,1.8,1.65,True)
    plate(latch,'Key surround',rectangle(1,4,115,18,5),6,5)
    stroke(latch,'Garnish',[(-49,-5),(0,-5),(49,-5)],5,1.5)
    key=latch(28,2,8)
    disc('Instrument',key,BACK,7,6,24,1)
    ring('Gunmetal',key+BACK*3,BACK,6.7,.93,23,5)
    block('Steel',key+BACK*4,(1,1,7))


def panel():
    section('Dashboard','body',(-75,0,332))
    # Lay out the dashboard with curved cross-car sections. Reinforce
    # the leading edge, padded brow and the return under the vent line.
    def shoulder(y):
        return curve([(0,24),(140,27),(225,1),(345,-17),(569,-16),
                      (641,-11),(700,-19)],abs(y))
    def run(y):
        return curve([(0,0),(127,0),(184,4),(273,15),(495,17),(583,3),
                      (684,-16)],abs(y))
    def crown(x,y):
        # The windshield base is higher than the top of the radio. Flare
        # the upper pad across the screen and curl down to the vent line.
        edge=ease((abs(y)-515)/174)
        h=curve([(1278,1121),(1315,1156),(1364,1172),(1421,1181),
                 (1486,1178),(1542,1167),(1594,1147),(1644,1117)],x)
        return h-18*edge-12*(y/694)**2-29*ease((x-1392)/202)*(1-ease((abs(y)-76)/109))
    rows=[]
    for x,z,drop,k in [(1278,991,0,.03),(1278,0,0,.07),(1315,0,0,.12),
            (1364,0,0,.23),(1386,0,0,.26),(1421,0,0,.28),(1459,0,0,.34),
            (1486,0,0,.4),(1518,0,0,.46),(1542,0,0,.52),
            (1594,0,0,.67),(1644,0,0,.8),(1687,1083,.59,.97),(1719,1053,.82,1),
            (1728,1039,1,1),(1734,1025,1,1),(1736,997,1,1),
            (1723,961,.42,1),(1664,932,.12,.73),(1601,886,0,.36),(1410,909,0,0)]:
        pts=[]
        for y in seq(99,-701,701):
            side=abs(y)/701
            h=z+shoulder(y)*drop-15*side**5-2.5*side
            a=x+run(y)*k+(1-k)*side**3*63
            if not z:h=crown(a,y)
            pts.append(V((a,y,h)))
        rows.append(pts)
    grid('Dash pad',rows,outside=BACK)
    for j in [0,-1]:
        face('Dash grain',[row[j] for row in rows])
    # Separate passenger knee bolster and glove box opening.
    block('Garnish',(1520,-310,809),(401,716,276),52)
    block('Dash grain',(1585,427,938),(291,517,116),48)
    # The padded strip over the glove box follows the same lateral
    # contour as the insert and ends in the side panel at the door.
    edge=[]
    for y in seq(49,165,674):
        shape=run(y)-14*ease((y-569)/102)
        edge.append([V((x+shape,y,z)) for x,z in
                    [(1646,935),(1718,944),(1747,951),(1758,947),(1762,942),
                     (1763,924),(1759,912),(1752,906),(1729,902),(1669,888)]])
    grid('Dash grain',edge,outside=BACK)
    tube('Vent black',[r[-3]-UP*6 for r in edge],3,7)
    for s in [-1,1]:
        side_vent(s)
        # The side demister sits diagonally in the descending upper pad.
        # Interpolate the same two sections as the skin so the opening,
        # rounded lip and short vanes meet the changing surface slope.
        def top(u,v,d=0):
            y=578+55*u+9*v
            t=.51+.219*u-.228*v
            def rail(x,k):
                a=x+run(y)*k+(1-k)*(y/701)**3*63
                return V((a,s*y,crown(a,y)))
            return rail(1594,.67).lerp(rail(1644,.8),t)+UP*(.87+d)
        patch('Vent black',top,seq(21,-1,1),seq(6,-1,1),UP)
        stroke(top,'Dash grain',densify(rectangle(0,0,2.02,2.02,.15),.1),1,1.35,True)
        for u in seq(7,-.76,.76):
            stroke(top,'Garnish',[(u-.08,-.96),(u+.08,.96)],1.21,1.18)
    for s in [-1,1]:
        def demist(y,z,d=0):
            a,b=1391+z,s*(358+y)
            return V((a,b,crown(a,b)+d+1.45))
        patch('Garnish',lambda y,z:demist(y,z),seq(52,-215,215),seq(4,-15,15),UP)
        for j in range(-12,13):
            plate(demist,'Instrument',rectangle(16.7*j,0,9,19,3),1.75)
    # The patterned passenger insert curls under the outboard register.
    parts=[]
    for y in seq(60,144,680):
        lower=curve([(144,794),(176,883),(201,939),(247,961),(388,966),(665,965)],y)
        upper=curve([(144,887),(171,962),(195,995),(290,1026),(518,1058),(670,1066)],y)
        x=1754+run(y)+23*ease((245-y)/79)
        parts.append([V((x+t,y,mix(lower,upper,f))) for t,f in
                     [(-25,0),(-4,.017),(0,.077),(1,.24),(1.6,.71),(0,.942),(-3,.991),(-13,1),(-54,.985)]])
    grid('Carbon trim',parts,outside=BACK)
    tube('Dash grain',[r[5] for r in parts],1.55,8)
    for v in [3,7]:
        tube('Thread',[r[5]+UP*v for r in parts],.69,6)
    pipe('Garnish',[(1731,154,874),(1747,184,903),(1751,238,912),
                   (1751,411,914),(1747,610,915),(1737,667,918)],20,13)
    for s in [-1,1]:
        # Form the centre shoulder around the inclined radio and HVAC stack.
        path=[(108,1105),(151,1083),(165,1060),(163,977),(158,937),
              (177,899),(160,795),(144,756)]
        wall=[]
        for w,z in spline(path,4):
            x=1764+.187*(1102-z)
            wall.append([V((x+d,(w+j)*s,z)) for d,j in
                         [(-38,-22),(-8,-19),(2,-13),(4,-4),(2,8),(-9,25),(-44,36),(-108,49),(-162,54)]])
        grid('Dash grain',wall)
        tube('Stitch',[r[5] for r in wall],.8,6)
    block('Dash grain',(1676,0,904),(211,325,348),35,rot=(0,-.185,0))
    info_display()
    radio()


def side_vent(s):
    def p(y,z,d=0):
        return V((1776+d+(1025-z)*.195-.174*(y-615),s*(y-.085*(1020-z)),z+10))
    surround=rounded([(533,961),(559,1060),(578,1079),(654,1084),(675,1066),(680,963)],16,6)
    inner=rounded([(551,988),(571,1052),(581,1063),(654,1068),(662,1057),(665,988)],10,6)
    lip=rounded([(543,975),(565,1056),(578,1071),(655,1076),(669,1063),(673,976)],12,6)
    def contour(seq,d):return [p(y,z,d) for y,z in seq]
    grid('Dash grain',[contour(surround,-79),contour(surround,-2),
                       contour(surround,4),contour(lip,6)],True)
    grid('Interior silver',[contour(lip,6),contour(lip,9),
                           [a.lerp(b,.34) for a,b in zip(contour(lip,11),contour(inner,11))],
                           contour(inner,10),contour(inner,5)],True)
    stroke(p,'Garnish',inner,6,1.06,True)
    plate(p,'Vent black',inner,1,21)
    for j in range(5):
        z=996+14*j
        start=556+4.27*j
        plate(p,'Garnish',rectangle((start+663)/2,z,663-start,4.1,1),7,6)
        stroke(p,'Gunmetal',[(start,z+2),(663,z+2)],7.25,.76)
    plate(p,'Instrument',rectangle(609,1022,38,12,4),11,5)
    plate(p,'Interior silver',rectangle(609,1023,32,3),12,2)
    scroll=rounded([(550,977),(669,977),(660,961),(563,961)],5)
    plate(p,'Instrument',scroll,3,35)
    stroke(p,'Interior silver',scroll,4,1.42,True)
    plate(p,'Garnish',rectangle(612,969,37,8,3),5,3)
    stroke(p,'Printed ink',[(612,967),(612,971)],5.6,.61)


def cluster():
    section('Dashboard')
    # The binnacle is a curved hood around the gauges. The hood is hollow
    # so the outer rim can overhang the dials in the passenger-side view.
    center=V((1758,-375,1061))
    n=V((1,0,.246)).normalized()
    vertical=n.cross(RIGHT)
    def p(y,z,d=0):return center+RIGHT*y+vertical*z+n*d
    outline=spline([(-169,2),(-160,57),(-137,77),(-85,94),(0,101),(85,94),
        (137,77),(160,57),(169,2),(153,-48),(113,-71),(0,-58),(-113,-71),(-153,-48)],5,True)
    rows=[]
    for d,scale,z in [(-249,.79,-78),(-178,.92,-33),(-96,1.04,-6),(-39,1.1,7),
                      (11,1.096,8),(36,1.069,6),(44,1.039,4),(45,.997,2),
                      (39,.964,1),(18,.933,0),(-6,.91,0)]:
        rows.append([p(y*scale,b*scale+z,d+.234*b) for y,b in outline])
    grid('Dash pad',rows[:7],True)
    grid('Dash grain',rows[6:9],True)
    grid('Instrument',rows[8:],True)
    face('Vent black',rows[-1])
    tube('Garnish',rows[8],2.6,10,True)
    for s in [-1,1]:
        # A shared axis keeps the needle, hub and scale coplanar.
        centerY=s*84
        q=p(centerY,0,9)
        lathe('Instrument',q,n,[(68,-15),(68,3),(64,8),(57,9),(54,6),(52,4)],48,False,True)
        ring('Piano black',q+n*7,n,55,1.7,50,8)
        disc('Instrument',q+n*3,n,51,3,44,1.2)
        def dial(y,z,d):return q+RIGHT*y+vertical*z+n*d
        count=8 if s<0 else 14
        start,end=pi,-pi*.28
        for j in range(4*count+1):
            a=mix(start,end,j/(4*count))
            main=j%4==0
            tick='Hazard' if s<0 and j>25 else 'Printed ink'
            stroke(dial,tick,[(r*cos(a),r*sin(a))for r in [42.7 if main else 45.5,48.1]],5,.51 if main else .28)
            if main and (s<0 or j%8==0):
                t=str(j//4*(1 if s<0 else 10))
                label(dial,t,37*cos(a),37*sin(a),len(t)*3.9,5.4,5.3)
            if s>0 and j%8==0:
                t=str(2*(j//8)*16)
                label(dial,t,27*cos(a),27*sin(a),len(t)*2.27,2.9,5.3)
        stroke(dial,'Gunmetal',[(49*cos(a),49*sin(a)) for a in seq(48,start,end)],5,.61)
        label(dial,'x1000 r/min' if s<0 else 'MPH',0,18 if s<0 else -19,23 if s<0 else 12,3,5.5)
        a=2.69 if s<0 else start
        plate(dial,'Printed ink',[(0,-1.8),(45*cos(a),45*sin(a)),(0,1.8)],7.2,.8)
        disc('Dash grain',q+n*7.2,n,5.9,4,18,1.7)
    plate(p,'Instrument',rectangle(0,9,57,101,2),19,22)
    plate(p,'LCD black',rectangle(0,9,50,94,1),20,1)
    for z in [-20,24,46]:stroke(p,'LCD blue',[(-24,z),(24,z)],20.41,.48)
    label(p,'0',1,39,5.4,7,20.61,'LCD white')
    label(p,'MPH',1,31,10,3.3,20.61,'LCD white')
    label(p,'MPG',0,52,10,2.8,20.61,'LCD white')
    stroke(p,'Tell-tale',[(-22,49),(-7,49)],20.6,.88)
    for s in [-1,1]:
        stroke(p,'LCD tile',[(s*22,-16),(s*5,18)],20.6,.8)
    plate(p,'LCD white',rounded([(-9,-9),(-7,-3),(-4,1),(4,1),(7,-3),(9,-9)],1),21)
    plate(p,'LCD tile',rectangle(0,-3,11,2.8),21.2)
    label(p,'P',-18,-28,5,7,21,'LCD white')
    stroke(p,'LCD white',rectangle(-18,-28,9,11),20.5,.38,True)
    label(p,'30.9',12,-26,13,4,21,'LCD white')
    label(p,'MPG',12,-32,10,2.8,21,'LCD white')
    for j in range(-1,2):stroke(p,'LCD white',[(-9+3*j,-31),(-9+3*j,-27)],21,.61)
    plate(p,'Ruby',[(37,45),(39,51),(41,45)],21,2)


def wheel():
    section('Steering column','suspension',(-79,-288,321),'steering')
    c=V((1894,-376,983))
    n=V((1,0,.315)).normalized()
    up=n.cross(RIGHT)
    def p(y,z,d=0):return c+RIGHT*y+up*z+n*d
    lathe('Dash grain',c,n,[(52,-224),(67,-178),(57,-93),(54,-57),(47,-42)],38,False,True)
    cylinder('Steel',(1537,-365,908),p(0,0,-150),22,17)
    # A soft oval section swells around both thumb rests. The seam and
    # stitching follow the inner circumference, including the swells.
    def rim(a,b):
        swell=exp(-((abs(sin(a))-.398)/.141)**2)
        thick=17.3+3.08*swell
        r=171+thick*cos(b)-5*swell
        return p(r*cos(a),r*sin(a),thick*1.171*sin(b)+swell*1.45)
    grid('Wheel skin',[[rim(a,b) for b in seq(18,0,tau)[:-1]] for a in seq(116,0,tau)[:-1]],True,True)
    tube('Dash grain',[rim(a,2.88) for a in seq(96,0,tau)[:-1]],1.35,7,True)
    for a in seq(110,0,tau)[:-1]:
        cylinder('Thread',rim(a,2.77),rim(a+.019,2.78),.62,4)
    # Lower spoke, brushed inner bezel and the padded central pad.
    bottom=rounded([(-68,-45),(68,-45),(47,-94),(34,-161),(-34,-161),(-47,-94)],10)
    plate(p,'Dash grain',bottom,10,30)
    # The satin spoke rolls back into the rim under the padded insert.
    bridge=[]
    for width,low,depth in [(57,-160,8),(57,-160,15),(56,-159,18),
                            (52,-154,22),(51,-145,23),(50,-136,20),(50,-133,16)]:
        bridge.append([p(y,z,depth) for y,z in
                       rounded([(-width,-62),(width,-62),(width-21,low),(21-width,low)],11)])
    grid('Interior silver',bridge,True)
    plate(p,'Wheel skin',rounded([(-49,-61),(49,-61),(27,-131),(-27,-131)],10),21,6)
    stroke(p,'Instrument',spline([(-51,-60),(-41,-94),(-29,-133),(0,-135),
                                (29,-133),(41,-94),(51,-60)],5),22,2.8)
    for s in [-1,1]:
        def side(y,z,d=0):return p(s*y,z,d)
        arm=rounded([(50,58),(111,37),(150,27),(173,-8),(166,-39),(112,-52),(55,-51)],15,6)
        plate(side,'Wheel skin',arm,8,37)
        bezel=rounded([(61,53),(136,28),(148,19),(163,-22),(157,-30),(53,-32)],8)
        inset=rounded([(60,45),(130,24),(142,11),(153,-21),(147,-25),(53,-26)],7)
        grid('Interior silver',[[side(y,z,d)for y,z in profile]for profile,d in
             [(bezel,9),(bezel,15),(inset,21),(inset,15)]],True)
        plate(side,'Instrument',inset,15,9)
        # Cruise, information and audio keys have separate beveled faces.
        for j in range(2):
            plate(side,'Dash grain',rounded([(81+j*21,20),(100+j*21,14),(99+j*21,8),(81+j*21,8)],1),17,2)
            plate(side,'Dash grain',rectangle(92+j*22,-18,21,10),17,2)
            label(side if s>0 else p,'+' if not j else '-',s*(91+j*22) if s<0 else 91+j*22,13,3,2.3,18)
        plate(side,'Dash grain',rounded([(121,5),(135,4),(146,-22),(121,-22)],3),17,2)
        plate(side,'Piano black',rectangle(104,-3,22,18),18,3)
        plate(side,'Interior silver',rectangle(104,-3,17,3.1),20,2)
        for z,key in [(2,'RES' if s>0 else 'VOL+'),(-9,'SET' if s>0 else 'VOL-'),
                      (-18,'MODE' if s>0 else 'INFO')]:
            label(p,key,s*104,z,len(key)*2.28,2.3,20.6)
        plate(side,'Instrument',rounded([(58,-31),(141,-31),(122,-46),(68,-46)],6),13,8)
        for i in [0,1]:
            plate(side,'Dash grain',rectangle(88+22*i,-38,21,9,2),15,3)
            stroke(side,'Printed ink',[(84+i*22,-38),(88+i*22,-36),(92+i*22,-38)],16,.61)
        # Turn and wiper levers run behind the wheel, with a separate
        # switch collar, textured end cap and printed position symbols.
        stem=side(51,21,-128)
        axis=(side(196,42,-96)-stem).normalized()
        lathe('Garnish',stem,axis,[(13,0),(12,78),(15,91),(15,142),(13,149),(7,152)],27,False,True)
        for offset in [81,94,117,126]:
            ring('Instrument',stem+axis*offset,axis,15.1,1.27,26)
        for j in range(3):
            q=stem+axis*(84+j*12)+n*15.8
            tube('Printed ink',[q-3*RIGHT,q+3*RIGHT,q+up*5],.61,5)
    # Circular airbag cover and oval badge.
    lathe('Wheel skin',c,n,[(65,-41),(78,-17),(84,6),(84,20),(81,31),(76,37),
         (68,39),(64,37),(61,38),(57,40),(39,42),(17,43),(1,43)],63,False,True)
    ring('Dash grain',p(0,0,37.2),n,64,1.6,58)
    oval('Interior silver',p(0,4,43),(3.9,31,15.7),32,12,(0,-.305,0))
    oval('Blue',p(0,4,45),(3.6,28.5,13.2),32,12,(0,-.305,0))
    for y,z,s in [(-8,6,8.3),(9,10,2.8),(18,5,3.4),(11,.5,3.7),(2,1,3.6),(2,7,2.4)]:
        d=49-.0019*y*y-.003*z*z
        fan('Chrome',[p(y+a*s,z+b*s,d) for a,b in [(1.5,0),(.2,.18),(0,.77),(-.2,.18),(-1.5,0),(-.2,-.18),(0,-.77),(.2,-.18)]],p(y,z,d+.26),n)
    label(p,'SRS',0,-24,16,4,43,'Garnish')
    label(p,'AIRBAG',0,-31,24,4,42.9,'Garnish')
    cluster()
