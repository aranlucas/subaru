"""Left-hand-drive cloth interior, folding seatbacks and service access."""
from geometry import *


def legend(center,text,w,h,mat='White'):
    # Dashboard faces towards the driver, so text grows towards +Y.
    p=V(center)
    lettering(mat,text,lambda x,z,t:p+V((t*.27,x*w,z*h)),.006)


def armrests(sg,hand):
    inward=-RIGHT*sg
    # Controls move with the inner door skin, away from the fixed pillars.
    for front,x0,x1 in [(True,1510,2507),(False,2626,3453)]:
        section(('Front door ' if front else 'Rear door ')+hand)
        mid=(x0+x1)/2
        size=x1-x0
        outline=[(x0,526),(x0,1069),(x0+48,1086),(x1-12,1091),(x1,1032),(x1,751)]
        if not front:outline.extend([(x1-128,674),(x1-254,468)])
        else:outline.extend([(x1,496),(x1-86,445)])
        outline.extend([(x0+113,452),(x0+13,495)])
        slab('Satin',[(x,sg*734,z) for x,z in rounded(outline,28)],inward*38)
        block('Leather',(mid,sg*706,1054),(size-4,69,94),30)
        block('Upholstery',(mid,sg*689,933),(size-51,43,154),21)
        tube('Thread',[(x0+25,sg*672,983),(mid,sg*662,997),(x1-29,sg*675,1012)],1.6,6)
        # The arm rest sweeps upwards towards a recessed satin pull.
        profile=[(x0+165,902),(x0+184,928),(mid-98,817),(x1-45,832),
                 (x1-41,780),(mid-126,745),(x0+168,834)]
        slab('Leather',[(x,sg*712,z) for x,z in rounded(profile,17)],inward*90)
        pipe('Brushed',[(x0+175,sg*620,912),(mid-109,sg*617,794),(mid+25,sg*617,795),(x1-63,sg*629,807)],5)
        block('Gloss',(x0+219,sg*665,982),(189,39,74),17)
        pipe('Chrome',[(x0+147,sg*643,978),(x0+214,sg*631,995),(x0+280,sg*644,996)],8,11)
        block('Trim',(x0+291,sg*641,980),(29,12,22),4,segs=2)
        block('Ruby',(x0+298,sg*633,985),(8,4,11),1,segs=1)
        block('Satin',(mid-77,sg*648,833),(164,70,30),12,(0,.16,0))
        for i in range(4 if front and sg<0 else 1):
            x=mid-125+(i//2)*59
            y=sg*(635+(i%2)*31)
            block('Trim',(x,y,851),(40,23,13),4,(0,.27,0),2)
            block('Aluminum',(x-13,y,859),(3,12,2))
        block('Liner',(mid+42,sg*657,819),(114,35,23),10)
        block('Trim',(mid+37,sg*663,579),(size*.51,63,117),26)
        block('Liner',(mid+37,sg*660,637),(size*.46,47,23),10)
        p=V((x0+132,sg*684,630))
        disc('Trim',p,inward,104,30,34,8)
        ring('Gunmetal',p+inward*16,inward,97,3.5,30)
        disc('Liner',p+inward*18,inward,89,5,30)
        for dx in range(-84,85,9):
            extent=sqrt(87**2-dx**2)
            a=p+inward*21+BACK*dx
            cylinder('Trim',a-UP*extent,a+UP*extent,2.3,5)
        for dz in range(-82,83,11):
            extent=sqrt(84**2-dz**2)
            a=p+inward*21+UP*dz
            cylinder('Trim',a-BACK*extent,a+BACK*extent,1.75,5)
    section('Cabin')
    # Belt hardware is attached to the fixed B and C pillars in coachwork.
    for x,w in [(2083,713),(2965,665)]:
        block('Gunmetal',(x,sg*678,455),(w,66,23),10)
        for j in range(3):block('Steel',(x,sg*(658+j*15),468),(w-36,5,3))
    block('Machined',(2064,sg*678,472),(255,45,5),2)
    lettering('Satin','FORESTER',lambda u,v,h:(2064+u*171*sg,sg*(678+v*21),475+h*.5))


def chair(row,sg):
    front=row==0
    tag='Left' if sg<0 else 'Right'
    x=2156 if front else 3077
    y=sg*(381 if front else 411)
    z=667 if front else 682
    section(tag+(' front seat' if front else ' bench cushion'),'body',(0,sg*146,215))
    if front:
        for d in [-1,1]:
            block('Satin',(x+25,y+176*d,474),(511,32,45),9)
            block('Gunmetal',(x+24,y+176*d,495),(425,27,17),5)
            for a in [-1,1]:bolt((x+26+228*a,y+176*d,497),UP,9)
        block('Polymer',(x+26,y,554),(458,493,104),41)
        disc('Trim',(x+165,y+sg*251,606),RIGHT,51,23,26,7)
        ring('Steel',(x+165,y+sg*260,606),RIGHT,38,5)
        pipe('Satin',[(x-112,y+sg*241,545),(x-146,y+sg*267,562),(x+42,y+sg*265,578)],16,10)
    else:
        block('Carpet',(x+61,y,533),(497,502,189),43)
    # Tapered squab, side bolsters and inset woven panel.
    block('Leather',(x,y,z-29),(531,494,138),55,(0,.077,0),5)
    block('Upholstery',(x-15,y,z+15),(484,360,92),43,(0,.075,0),6)
    for i in [-1,1]:
        block('Upholstery',(x+4,y+204*i,z+37),(496,108,145),49,(0,.088,-i*.041),5)
        pipe('Thread',[(x-232,y+166*i,z+94),(x-96,y+158*i,z+93),(x+85,y+151*i,z+79),(x+225,y+139*i,z+64)],1.4,6)
    for a in [-88,91]:
        pipe('Leather',[(x+a,y+v,z+61-a*.071-4*(v/164)**2) for v in range(-161,163,25)],2.2,6)
    if front:
        block('Satin',(x+144,y-sg*257,727),(42,51,85),11,(0,-.17,0))
        block('Red',(x+135,y-sg*257,769),(36,35,14),4,(0,-.17,0))
    seat_x=x+216
    if not front:
        back=section('Rear seatback '+('L' if sg<0 else 'R'),'body',(121,sg*226,351))
        center=-268 if sg<0 else 401
        width=752 if sg<0 else 546
        block('Carpet',(seat_x+113,center,991),(72,width,609),35,(0,.158,0),4)
        block('Leather',(seat_x+62,center,995),(140,width,605),54,(0,.158,0),5)
        if sg<0:
            block('Upholstery',(seat_x-16,-17,990),(77,226,532),27,(0,.159,0))
            block('Leather',(seat_x+13,-14,974),(42,166,316),19,(0,.159,0))
    else:
        block('Leather',(seat_x+72,y,992),(164,498,637),75,(0,.17,0),6)
        block('Carpet',(seat_x+156,y,992),(34,363,473),16,(0,.17,0),3)
        block('Trim',(seat_x+140,y,839),(81,412,253),39,(0,.17,0))
    block('Upholstery',(seat_x-21,y,1002),(93,379,541),42,(0,.17,0),6)
    for s in [-1,1]:
        block('Leather',(seat_x-26,y+s*191,986),(171,128,533),60,(s*.042,.167,s*.06),5)
        pts=[(seat_x+u,y+s*v,w) for u,v,w in [(-123,150,762),(-111,146,907),(-85,139,1043),(-62,132,1188),(-39,114,1243)]]
        pipe('Thread',pts,1.75,6)
        pipe('Thread',[V(p)+RIGHT*s*5 for p in pts],1,5)
    for z0 in [886,1033,1167]:
        block('Leather',(seat_x-67+(z0-992)*.174,y,z0),(6,268,4),1,(0,.168,0),1)
    if not front:
        # Shorter second-row squab with a low central restraint. Keep the
        # split folding hinge and lower edges in the original position.
        back.vertices=[(px,py,pz-79*ease((pz-801)/460)) for px,py,pz in back.vertices]
    for v in ([sg*364] if front else ([-370,-9] if sg<0 else [370])):
        center=abs(v)<30
        width,height = (194,114) if center else ((235,205) if front else (253,193))
        top=1274 if center else (1451 if front else 1395)
        base=top-height
        join=1290 if front else 1210
        for offset in [-64,64]:
            cylinder('Chrome',(seat_x+112,v+offset,join-51),(seat_x+120,v+offset,base+87),7,14)
            disc('Trim',(seat_x+117,v+offset,join),UP,15,18,12,4)
        # Taper the padded wings inward toward the crown. The front
        # face has a gentle bow instead of a flat bevelled end cap.
        def head_section(t,half,depth):
            z=base+t*height
            center=seat_x+82+25*(t-.38)
            def rounded_axis(n):
                return (-1 if n<0 else 1)*abs(n)**.72
            return [V((center+rounded_axis(u)*depth,
                       v+rounded_axis(w)*width*half,z)) for u,w in circle(1,40)]
        levels=[(.002,.361,42),(.025,.429,59),(.078,.478,69),(.162,.499,73),
                (.31,.492,74),(.51,.457,72),(.72,.397,67),(.843,.342,59),
                (.929,.279,48),(.972,.206,34),(.996,.099,17)]
        rings=[head_section(*values) for values in levels]
        grid('Upholstery',rings,True)
        face('Leather',rings[0],-UP)
        face('Upholstery',rings[-1],UP)
        for j in (13,27):
            tube('Thread',[p[j] for p in rings],1.12,6)
        tube('Thread',rings[2],.93,5,True)


def console():
    section('Center console','body',(0,0,251))
    block('Satin',(1973,0,555),(958,280,206),36)
    block('Leather',(1950,0,643),(710,247,88),29)
    for s in [-1,1]:
        pipe('Brushed',[(1673,s*150,845),(1758,s*123,716),(1851,s*119,688),(2117,s*114,677)],7,9)
    block('Gloss',(1874,0,682),(211,173,30),12)
    block('Steel',(1874,0,698),(184,147,8),4)
    block('Leather',(1874,0,702),(176,139,11),5)
    lathe('Leather',(1861,-14,704),UP,[(54,0),(48,9),(50,18),(34,22),(39,33),(29,40),(21,66),(22,77)],31,False,True)
    disc('Brushed',(1861,-14,777),UP,20,38,22,4)
    block('Leather',(1864,-14,809),(67,69,79),26,(0,.26,0),4)
    block('Trim',(1888,-14,819),(27,57,53),13,(0,.21,0))
    block('Machined',(1866,-14,845),(50,61,11),4)
    for j,char in enumerate('PRNDL'):
        lettering('White' if j else 'Ice Blue',char,lambda u,v,h:(1812+29*j-v*12,-57+8*u,708+h*.3))
    for sg in [-1,1]:
        p=V((2058,sg*58,694))
        ring('Satin',p,UP,43,8,31)
        ring('Brushed',p,UP,48,2,34)
        disc('Liner',p,UP,41,12,27)
        disc('Gap',p+UP*6,UP,37,3,31)
        block('Gloss',(1964,sg*95,678),(85,27,27),8)
    block('Trim',(2279,0,630),(244,243,38),14)
    for s in [-1,1]:
        block('Satin',(2279,s*109,674),(246,27,144),12)
        block('Satin',(2279+109*s,0,674),(27,208,144),12)
    block('Carpet',(2279,0,652),(213,193,9),4)
    disc('Trim',(2390,0,745),RIGHT,21,196,15)
    section('Console lid','body',(0,0,399))
    block('Satin',(2279,0,754),(277,242,36),16)
    block('Leather',(2261,0,787),(305,239,72),35,segs=5)
    for a in [-1,1]:
        pipe('Thread',[(2123,a*92,808),(2185,a*91,818),(2328,a*91,818),(2396,a*91,809)],1.5,6)
    block('Trim',(2152,0,734),(25,65,34),9)


def dash():
    section('Dashboard','body',(-75,0,332))
    block('Leather',(1528,0,1004),(447,1385,220),81,segs=5)
    block('Satin',(1536,-275,814),(348,811,252),58)
    block('Leather',(1591,0,1137),(213,344,72),28)
    block('Gloss',(1693,0,1134),(22,294,49),10)
    block('Display',(1706,0,1137),(4,188,39))
    legend((1710,0,1136),'AWD      65 F      12:34',136,12,'Ice Blue')
    for y in range(-588,614,21):
        block('Trim',(1417,y,1113),(8,13,5),1,segs=1)
    for sg in [-1,1]:
        # Padded brow continues to the end vents on either side.
        block('Leather',(1697,sg*447,980),(99,463,125),36)
        pipe('Stitch',[(1732,sg*240,990),(1742,sg*377,1011),(1748,sg*491,1028),(1734,sg*624,1058)],1.5,6)
        block('Trim',(1723,sg*421,905),(76,456,57),22)
        block('Brushed',(1759,sg*421,925),(11,442,9),4)
        for y in (168,603):
            w,h=(55,168) if y==168 else (113,106)
            c=V((1747,sg*y,1021))
            block('Brushed',c,(45,w,h),14)
            block('Gloss',c+BACK*15,(27,w-10,h-12),12)
            for j in range(6):
                q=c+V((30,0,(h-26)*(j/5-.5)))
                block('Trim',q,(11,w-16,5),2,(0,.114,0),1)
            block('Cast',c+BACK*34,(12,25,9),3,segs=2)
    # Multimedia stack with physical side keys, two encoder dials and HVAC panel.
    block('Satin',(1679,0,906),(179,341,401),38,(0,-.094,0))
    block('Gloss',(1768,0,997),(42,281,224),20)
    block('Display',(1791,0,1009),(4,224,126),2)
    for i,(text,mat) in enumerate([('RADIO','Ice Blue'),('MEDIA','White'),('PHONE','White')]):
        legend((1795,-77+i*75,1059),text,38,7,mat)
    legend((1795,0,1018),'SUBARU',115,16,'White')
    for y in range(-90,98,31):
        block('Steel',(1794,y,974),(2,23,2))
    for s in [-1,1]:
        for z in [969,1001,1033,1065]:block('Trim',(1791,s*125,z),(9,14,24),3,segs=1)
        disc('Chrome',(1801,96*s,919),BACK,21,16,21,3)
        disc('Trim',(1813,96*s,919),BACK,18,18,21,3)
        bolt((1822,96*s,919),BACK,4,'Steel')
        for i in range(3):
            block('Polymer',(1791,s*(10+i*20),922),(6,17,17),2,segs=1)
    block('Trim',(1778,0,812),(52,275,114),17)
    block('Red',(1806,0,857),(13,57,17),6)
    for j in [-1,0,1]:
        c=V((1808,87*j,803))
        disc('Brushed',c,BACK,36,16,24,2)
        disc('Gloss',c+BACK*10,BACK,32,25,24,4)
        for a,b in circle(29,23):
            disc('Steel',c+V((17,a,b)),BACK,2,12,5)
        block('White',c+V((22,0,24)),(2,2,8))
        legend(c+BACK*24,['A/C','FAN','TEMP'][j+1],27,7)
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
    block('Satin',(1724,409,794),(65,502,166),27,(0,-.07,0))
    block('Trim',(1751,410,812),(23,473,109),9)
    block('Liner',(1763,359,827),(12,122,53),6)
    block('Leather',(1774,359,832),(18,95,19),6)
    block('Trim',(1667,409,712),(109,485,26),12)
    disc('Cast',(1709,375,715),RIGHT,12,423,12)
    for s in [-1,1]:
        block('Trim',(1665,409+s*231,759),(109,26,116),9,(0,-.147,0))
    section('Cabin fuse cover','electrical',(-53,-253,158),'fuses')
    block('Satin',(1741,-605,776),(43,151,95),12)
    block('Trim',(1765,-605,804),(9,63,16),4)
    section('Dashboard')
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
            rows.append([V((x,s*158+y,z)) for y,z in rounded(
                [(-w,low),(w,low),(w,top),(-w,top)],r,5)])
        grid('Satin',rows,True)
        face('Trim',rows[0],-BACK)
        face('Trim',rows[-1],BACK)
        block('Trim',(1890,s*158,1522),(21,55,41),8,(0,-.24,0))
        disc('Gloss',(1881,s*158,1522),BACK,16.7,6,28,2)
        disc('Optic',(1879,s*158,1522),BACK,13.2,5,26,1)
        ring('Steel',(1876,s*158,1522),BACK,13.3,.93,24,6)
        disc('Dark Glass',(1875,s*158,1522),BACK,10,4,23,1)
    block('Headliner',(2067,0,1571),(181,246,65),23)
    block('Pearl',(2087,0,1534),(48,146,8),4)
    block('Satin',(1824,0,1519),(39,62,47),12,(0,-.51,0))
    pipe('Trim',[(1829,0,1518),(1868,0,1460),(1891,0,1449)],10.6,12)
    block('Gloss',(1904,0,1451),(36,226,66),16,(0,.11,.06))
    block('Mirror glass',(1922,1,1451),(9,208,56),4,(0,.11,.06))


def steering():
    section('Steering column','suspension',(-79,-288,321),'steering')
    c=V((1894,-379,972))
    n=V((1,0,.321)).normalized()
    v=n.cross(RIGHT).normalized()
    u=RIGHT
    rot=(0,-.311,0)
    def p(a,b,d=0):
        return c+u*a+v*b+n*d
    cylinder('Satin',p(0,0,-229),p(0,0,6),48,24,5)
    cylinder('Steel',(1537,-365,908),p(0,0,-150),22,17)
    ring('Leather',c,n,171,19,68,12)
    ring('Thread',c+n*6,n,153,1,56,5)
    for sg in [-1,1]:
        for i in range(14):
            a=.79+pi/2+sg*pi/2+i*.057
            cylinder('Stitch',p(154*cos(a),154*sin(a),9),p(154*cos(a+.014),154*sin(a+.014),9),1,5)
        pipe('Leather',[p(42*sg,-16,-12),p(101*sg,-28,-8),p(153*sg,8)],28)
        pipe('Brushed',[p(42*sg,-42,17),p(144*sg,-38,13),p(151*sg,-22,14),p(132*sg,18,12)],5)
        block('Polymer',p(103*sg,-4,19),(17,69,46),8,rot)
        for i in range(2):
            for j in range(3):
                block('Trim',p((83+j*19)*sg,-13+i*19,29),(6,16,16),3,rot,1)
                block('White',p((83+j*19)*sg,-13+i*19,32.2),(1,7,2))
        tube('Satin',[p(20*sg,6,-123),p(117*sg,36,-118),p(174*sg,38,-72)],12)
        cylinder('Trim',p(157*sg,36,-91),p(195*sg,39,-66),18,14,4)
    block('Satin',p(0,-83,-12),(35,69,130),17,rot)
    tube('Brushed',[p(-54,-54,23),p(-39,-132,13),p(39,-132,13),p(54,-54,23)],7)
    disc('Leather',p(0,0,1),n,84,72,40,11)
    ring('Trim',p(0,0,32),n,75,3,32)
    oval('Brushed',p(0,9,38),(6,44,23),23,9,rot)
    oval('Blue',p(0,9,40),(7,40,20),24,10,rot)
    for x,y,s in [(-13,14,8),(7,19,3),(1,7,4),(21,10,4),(8,0,3),(-9,-1,4)]:
        fan('Chrome',[p(x+a*s,y+b*s,47) for a,b in [(1.5,0),(.2,.2),(0,.77),(-.2,.2),(-1.5,0),(-.2,-.2),(0,-.77),(.2,-.2)]],p(x,y,48),n)
    section('Dashboard')
    block('Leather',(1642,-383,1088),(297,379,163),71,rot,5)
    block('Liner',(1735,-383,1077),(91,334,138),42,rot)
    for sg in [-1,1]:
        q=V((1789,-383+sg*97,1078))
        disc('Brushed',q,n,62,16,36,3)
        disc('Gloss',q+n*7,n,58,14,42)
        for j in range(33):
            a=-.66+j*.14
            direction=u*cos(a)+v*sin(a)
            cylinder('White',q+n*15+direction*(43 if j%4==0 else 49),q+n*15+direction*54,1.3,5)
        tube('Red',[q+n*17,q+n*17-u*41-v*24],2.5)
        disc('Gunmetal',q+n*18,n,8,7,12)
    block('Display',(1792,-383,1085),(14,63,78),4,rot)
    legend((1808,-383,1108),'P',13,18,'Ice Blue')

def luggage():
    section('Luggage tub','body',(0,0,0))
    block('Gunmetal',(3910,0,466),(941,1199,83),39)
    block('Carpet',(3926,0,502),(996,1080,35),14)
    block('Trim',(3461,0,614),(146,1046,221),27)
    block('Liner',(3949,0,477),(832,1088,96),46)
    for s in [-1,1]:
        block('Trim',(3909,s*520,609),(925,148,185),46)
        # The trim covers the entire upper spring seat, even through the hatch.
        block('Carpet',(3665,s*541,785),(412,269,241),72,segs=5)
        block('Trim',(3684,s*547,862),(336,262,142),54,segs=4)
        block('Carpet',(3873,s*622,804),(876,149,459),69)
        block('Trim',(4196,s*561,919),(279,108,354),36)
        block('Satin',(3880,s*563,1085),(809,126,88),36)
        block('Trim',(3838,s*547,895),(294,59,202),24)
        for z in range(856,961,17):block('Liner',(3838,s*516,z),(214,9,6),2,segs=1)
        block('White',(4159,s*504,1021),(86,8,42),4)
        for x in [3648,4191]:
            block('Gunmetal',(x,494*s,721),(69,50,14),6)
            ring('Machined',(x,494*s,727),BACK,18,4,17,6)
            bolt((x+23,494*s,731),UP,4)
        p=V(spec.handed(spec.STAY_BRACKET,s))
        block('Trim',p+RIGHT*s*21,(46,41,67),10)
        pipe('Steel',[p+RIGHT*s*27,p-BACK*26+RIGHT*s*25,p-BACK*36-RIGHT*s*3],8,12)
        disc('Cast',p,RIGHT,13,46,17)
        bolt(p-RIGHT*s*23,-RIGHT*s,7)
        disc('Cast',(3540,421*s,725),RIGHT,15,111,15)
        tube('Liner',[(4411,s*498,713),(4401,s*549,884),(4381,s*558,1107),
                      (4286,s*562,1261),(4109,s*538,1450)],23,13)
        # Pressed return inside the aperture, under the weather seal.
        path=[(4387,500,693),(4414,554,833),(4420,565,1101),(4280,561,1260),(4110,535,1460),(4021,498,1531)]
        grid('Satin',[[V((x+dx,s*(y+dy),z)) for x,y,z in path] for dx,dy in [(44,84),(7,24),(-19,-4),(-93,8),(-138,57)]])
        block('Satin',(4163,s*551,1191),(266,109,104),40)
        block('Headliner',(4157,s*582,1325),(80,95,371),33,(0,-.508,0))
    section('Temporary spare','body',(245,0,141))
    c=V((3937,0,606))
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
        block('Satin',(3930,y,636),(646,99,112),28)
        block('Liner',(3930,y,689),(584,51,23),9)
    tube('Brushed',[(3721,-377,690),(4050,-377,690),(4146,-377,672)],12,9)
    # Scissor jack and screw sit in the foam next to the spare.
    v=V((3986,377,678))
    for s in [-1,1]:
        tube('Steel',[v-BACK*157,v+RIGHT*28*s,v+BACK*157],10)
        disc('Cast',v+RIGHT*28*s,UP,15,27,13)
    disc('Gunmetal',v,BACK,7,411,13)
    for i in range(-22,23):disc('Cast',v+BACK*(7*i),BACK,8,2,9)
    section('Cargo cover','body',(122,0,560))
    block('Carpet',(3942,0,725),(835,1006,42),15)
    block('Liner',(3946,0,703),(822,991,13),6,segs=2)
    disc('Trim',(3540,0,725),RIGHT,15,933,19)
    for s in [-1,1]:
        tube('Trim',[(3546,s*488,746),(4325,s*488,746)],3.8)
        pipe('Thread',[(3558,s*485,747),(4330,s*485,747),(4344,s*440,747)],1.2,6)
    block('Trim',(4277,0,748),(82,169,8),4)
    block('Liner',(4269,0,753),(46,128,6),3)
    block('Steel',(4277,0,758),(13,114,9),4)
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
    block('Carpet',(3099,0,564),(557,1239,254),55)
    block('Upholstery',(3093,0,672),(483,377,111),52)
    for s,hand in [(-1,'L'),(1,'R')]:
        section('Cabin')
        for x,w in [(1799,526),(2723,445)]:
            block('Rubber',(x,s*387,458),(w,409,12),6)
            block('Carpet',(x,s*387,465),(w-22,387,6),3)
            for j in range(-7,8):
                block('Polymer',(x,387*s+23*j,469),(w-46,5,3),1,segs=1)
        block('Headliner',(2001,s*373,1568),(196,363,29),13,(0,-.083,0))
        block('Filter',(2001,s*373,1552),(107,247,4),1,(0,-.083,0))
        # Stowed assist grips nest against the cant rail. End bosses
        # tie into the lining instead of hanging down into the opening.
        for x in (2178,3160):
            for j in (-1,1):
                block('Headliner',(x+j*91,574*s,1578),(45,57,47),14)
            pipe('Headliner',[(x-95,584*s,1575),(x-76,536*s,1561),
                              (x+76,536*s,1561),(x+95,584*s,1575)],10,12)
        armrests(s,hand)
        for row in [0,1]:chair(row,s)
    console()
    dash()
    steering()
    luggage()

