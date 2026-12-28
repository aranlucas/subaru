"""Fifth generation Forester SK body panels, glasshouse, and exterior trim."""
from geometry import *


def belt(x):
    return curve([(510,1036),(790,1080),(1210,1115),(1400,1135),(1590,1131),
                  (2280,1150),(3090,1185),(3500,1200),(3950,1232),(4230,1213)],x)


def sill(x):
    return curve([(510,317),(1000,268),(1430,263),(3050,278),(3600,304),(4230,362)],x)


def arch_distance(x):
    return min(abs(x-FRONT),abs(x-REAR))


def arch_height(dx, radius):
    return AXLE+(max(0.,radius**2.32-dx**2.32))**(1/2.32)


def side_y(x,z):
    # Character line below the glass, a broad concave lower door crease, and
    # the shoulders bulging out over both wheel wells.
    top = belt(x)
    waist = top - z
    bulge = exp(-(arch_distance(x)/479)**2)
    y = curve([(0,800),(270,817),(338,846),(410,859),(455,861),(511,870),
               (602,876),(770,880),(903,877),(1300,868)],z)
    y += 21*bulge
    low = ease((x-1300)/420)*ease((3430-x)/455)
    zline = 454 + (x-1500)*.024
    y += low*curve([(-120,0),(-30,4),(-12,4),(0,1),(48,-14),(82,-13),(216,0)],z-zline)
    shoulder = curve([(0,-82),(18,-45),(49,-17),(81,-5),(105,0),(150,4),
                      (161,4.5),(169,1),(194,-3),(279,0),(391,0)],waist)
    y += shoulder
    y += 6*exp(-((sqrt(arch_distance(x)**2+max(0,z-AXLE)**2)-502)/83)**2)
    if x>3950:
        y -= 29*ease((x-3950)/450)
    return y


def side(x,z,sg,d=0):
    return V((x,sg*(side_y(x,z)+d),z))


def side_path(points,sg,d=0,step=16):
    return [side(x,z,sg,d) for x,z in densify(points,step)]


def fascia(s,z,d=0,back=False):
    """Wrap the bumper skin all the way to its tangent on the fender."""
    w = abs(s)
    sg = -1 if s < 0 else 1
    edge = 4230 if back else 510
    if back:
        dx = curve([(0,0),(300,8),(590,37),(760,77),(867,131),(972,244),(1100,395)],w)
        y = curve([(0,0),(450,447),(635,620),(759,728),(867,800),(960,845),(1100,860)],w)
        offset = curve([(320,49),(388,12),(502,0),(568,4),(600,12),(622,42),(648,55),
                        (710,62),(870,60),(1030,64),(1130,92),(1220,146)],z)
    else:
        dx = curve([(0,0),(240,12),(470,51),(606,86),(735,138),(852,197),(957,305),(1100,510)],w)
        y = curve([(0,0),(238,236),(470,458),(612,592),(732,699),(848,790),(957,847),(1100,870)],w)
        offset = curve([(293,54),(320,30),(355,24),(425,30),(524,13),(594,0),(623,1),
                        (675,16),(748,36),(783,56),(856,66),(922,72),(1005,97),(1060,121)],z)
    end = ease((w-720)/380)
    angle = (pi/2)*curve([(0,0),(500,.17),(773,.31),(880,.49),(980,.77),(1100,1)],w)
    dx += (1-end)*offset - d*cos(angle)
    y += d*sin(angle)
    y += end*(side_y(edge,z)-(860 if back else 870))
    y += (1-end)*min(1,w/700)*(curve([(291,-28),(385,-8),(620,1),(830,0),(1080,-10)],z))
    return V((LENGTH-dx if back else dx,sg*y,z))


def nose_top(w):
    return curve([(0,1004),(291,1005),(422,997),(517,978),(643,987),(825,1005),(974,1020),(1100,belt(510))],abs(w))


def tail_top(w):
    return curve([(0,1201),(505,1198),(745,1201),(905,1212),(1100,belt(4230))],abs(w))


def bonnet(u,t):
    # The hood has a subtle raised central volume and two tapered power lines.
    a = abs(u)
    # The front edge runs around the curved nose. Interpolate the span by
    # distance to keep the shoulder line straight in the top view.
    w = curve([(0,0),(.39,330),(.58,509),(.78,708),(.9,847),(.97,986),(1,1100)],a)
    start = fascia(w,nose_top(w))
    xe = 1110+290*a**2.25
    x = mix(start.x,xe,t)
    y = mix(start.y,side_y(1400,belt(1400))*a,t)
    y += (side_y(x,belt(x))-mix(side_y(510,belt(510)),side_y(1400,belt(1400)),t))*a**7
    ze = 1163-28*a**2
    z = mix(start.z,ze,t) + 37*sin(t*pi)
    z += (belt(x)-mix(belt(510),belt(1400),t)-37*sin(t*pi))*a**7
    line = a-.1*t
    z += (curve([(0,0),(.29,0),(.334,1),(.354,6),(.394,8),(.457,-1),
                 (.533,-15),(.56,-14),(.59,-8),(.69,0),(.8,3),(.9,0),(1,0)],line)
          * (1-a**14)*sin(t*pi)**.6)
    return V((x,(-1 if u<0 else 1)*y,z))


def body():
    section('Bonnet','engine',(-170,0,833))
    patch('Ice Silver',bonnet,seq(136,-1,1),41,UP)
    for sg in [-1,1]:
        tube('Gap',[bonnet(sg,t) for t in seq(50)],2.2)
        tube('Gap',[bonnet(sg*a,0) for a in seq(60,.51,1)],2.8)
    tube('Gap',[bonnet(a,1) for a in seq(72,-1,1)],4)
    # The cowl, striker panel and inside lip also read in the exploded view.
    for t in [0,1]:
        rim = [bonnet(a,t) for a in seq(72,-1,1)]
        grid('Trim',[rim,[p-UP*13 for p in rim]])
    section('Front bumper','cooling',(-585,0,22))
    section_z = [(0,0),(.08,.025),(.18,.091),(.31,.214),(.39,.302),(.5,.428),
                 (.61,.535),(.8,.769),(1,1)]
    for back in [False, True]:
        if back:
            section('Rear bumper','body',(536,0,48))
        for mat,lo,hi in [('Ice Silver',0,1)]:
            def panel(w,v):
                bottom = (curve([(0,359),(760,350),(1100,362)],abs(w)) if back else
                          curve([(0,303),(610,293),(920,297),(1100,317)],abs(w)))
                top = tail_top(w) if back else nose_top(w)
                return fascia(w, mix(bottom,top,curve(section_z,v)),0,back)
            patch(mat,panel,seq(154,-1100,1100),seq(54,lo,hi), BACK if back else -BACK)
            lip = [panel(w,0) for w in seq(100,-1100,1100)]
            grid('Liner',[lip,[p+BACK*(-187 if back else 187) for p in lip]])
    for sg,hand in [(-1,'L'),(1,'R')]:
        for name,x0,x1,move,sys in [
            ('Fender',510,1433,(0,sg*315,155),'suspension'),
            ('Front door',1433,2518,(-40,sg*625,200),'filters'),
            ('Rear door',2518,3512,(25,sg*625,200),'drivetrain'),
            ('Quarter',3512,4230,(220,sg*325,165),'suspension')]:
            section(name+' '+hand,sys,move)
            def surface(x,t):
                dx = arch_distance(x)
                bottom = max(sill(x),arch_height(dx,443)) if dx<=443 else sill(x)
                top = belt(x)
                z = mix(bottom,top,t)
                return side(x,z,sg)
            xs = seq(int((x1-x0)/16),x0,x1)
            for axle in [FRONT,REAR]:
                for u in [-1,1]:
                    xs.extend(axle+u*(443-d) for d in [-.01,0,.7,2,5,10,25,55] if x0<axle+u*(443-d)<x1)
            xs = sorted(set(xs))
            # Follow the feature lines in the upper half of the panel.
            rows = []
            for t in seq(43):
                row = []
                for x in xs:
                    bottom = surface(x,0).z
                    top = belt(x)
                    z = mix(bottom,top,t)
                    row.append(side(x,z,sg))
                rows.append(row)
            grid('Ice Silver',rows,outside=(0,sg,0))
            for edge in [rows[0],rows[-1]]:
                grid('Trim',[edge,[p-V((0,sg*45,9)) for p in edge]])
            for end in [0,-1]:
                edge = [row[end] for row in rows]
                grid('Satin',[edge,[p-V((0,sg*49,0)) for p in edge]])
            if name in ('Front door','Rear door','Quarter'):
                seam = [row[0] for row in rows]
                tube('Gap',seam,2.25,7)
            if name in ('Front door','Rear door'):
                x = x1-151
                z = belt(x)-129
                # Recess and pull handle.
                pos = side(x,z,sg,-4)
                oval('Steel',pos,(65,10,39),32,10,rot=(0,-.04,0))
                oval('Handle',pos+V((0,0,-4)),(62,11,33),32,10)
                path = [(x+dx,sg*(side_y(x+dx,z)+dy),z+dx*.069) for dx,dy in
                    [(-103,-10),(-96,9),(-72,17),(-21,23),(42,22),(74,15),(92,8),(94,0)]]
                tube('Handle',spline(path,5),13,12)
                tube('Chrome',spline([V(p)+V((0,sg*9,6)) for p in path[1:-1]],5),3.8)
                block('Gap',side(x+47,z+3,sg,35),(6,3,5),1)
        section('Skirt '+hand,'body',(0,sg*325,-135))
        def rocker(x,t):
            z0 = sill(x)
            z1 = 374 + (x-1400)*.015 + 25*ease((x-1540)/101) - 25*ease((x-3000)/115)
            dy = curve([(0,-55),(.09,6),(.2,25),(.55,28),(.72,17),(.8,9),(.98,9),(1,0)],t)
            return side(x,mix(z0-7,z1,t),sg,dy)
        patch('Trim',rocker,seq(83,1384,3216),[0,.06,.09,.2,.47,.55,.68,.76,.82,.94,.99,1],(0,sg,0))
        patch('Gunmetal',lambda x,t:rocker(x,t)+V((0,sg*2,0)),seq(55,1630,2998),seq(3,.22,.48),(0,sg,0))
        tube('Gap',[rocker(2518,t) for t in seq(14)],2.65)
        for ax,where in [(FRONT,'F'),(REAR,'R')]:
            section('Arch '+where+hand,'wheels',(0,sg*379,125))
            def arch(r,d=0):
                arr = []
                for a in seq(66,pi,0):
                    x = ax + r*pow(abs(cos(a)),2/2.32)*(1 if cos(a)>0 else -1)
                    z = AXLE + r*pow(max(0,sin(a)),2/2.32)
                    arr.append(side(x,z,sg,d))
                for end,i in [(0,0),(-1,len(arr)+1)]:
                    x = arr[end].x
                    arr.insert(i,side(x,sill(x)-2,sg,d))
                return arr
            grid('Trim',[arch(r,d) for r,d in [(423,-77),(423,2),(427,9),(432,12),(466,8),(472,3),(474,-2)]],
                 outside=(0,sg,0))
            tube('Satin',arch(469,7),2.1,6)
            section('Wheelhouse '+where+hand,'suspension')
            a = arch(431,-17)
            b = [V((p.x,sg*560,p.z)) for p in a]
            grid('Liner',[a,b])
            face('Shadow',b,(0,sg,0))
    section('Underbody','drivetrain')
    block('Liner',(2335,0,302),(3798,1290,129),32)
    for sg in [-1,1]:
        block('Liner',(2290,sg*688,330),(1820,242,112),25)
        block('Liner',(2210,sg*722,709),(1640,65,710),20)
        block('Satin',(2300,sg*570,272),(3390,85,94),23)
        block('Liner',(3940,sg*506,785),(707,380,606),28)
        block('Liner',(925,sg*519,808),(970,290,199),28)
    block('Liner',(1370,0,758),(117,1450,615),35)
    block('Liner',(4030,0,796),(640,1380,610),30)


def glass_y(x,z):
    # Tumblehome and the higher beltline at the back of the DLO.
    t = (z-belt(x))/(1644-belt(x))
    y = side_y(x,belt(x))
    return mix(y,640,t) + 21*sin(t*pi) - 15*t*ease((x-3620)/530)


def wind(u,t):
    a = abs(u)
    bottom = bonnet(u,1)
    z = mix(bottom.z,1633-23*a*a,t) + 22*sin(t*pi)
    x = mix(bottom.x,1813+201*a**2.35,t) - 16*sin(t*pi)
    edgez = mix(1135,1610,t) + 22*sin(t*pi)
    edgex = mix(1400,2014,t) - 16*sin(t*pi)
    y = glass_y(edgex,edgez)*u
    return V((x,y,z))


def rear_window(u,t):
    a = abs(u)
    y0 = side_y(4230,belt(4230))
    z = mix(1201+12*a**2,1614-19*a*a,t)+7*sin(t*pi)
    x = mix(4479-249*a**4,4184-148*a**3,t)+22*sin(pi*t)
    y = glass_y(mix(4230,4036,t)+22*sin(pi*t),mix(1213,1595,t)+7*sin(t*pi))*u
    return V((x,y,z))


def roof(u,t):
    a = abs(u)
    p = mix(wind(u,1),rear_window(u,1),t)
    p.z += (30+28*a**2)*pow(sin(t*pi),.62)
    p.y += 17*sin(t*pi)*u
    return p


def side_glass(x,z,sg,d=0):
    return V((x,sg*(glass_y(x,z)+d),z))


def cabin():
    section('Roof panel','body',(0,0,715))
    patch('Ice Silver',roof,seq(60,-1,1),60,UP)
    patch('Privacy',lambda u,t:roof(u,t)+UP*2.6,seq(34,-.725,.725),seq(24,.095,.561),UP)
    for t in [.095,.561]:
        tube('Rubber',[roof(u,t)+UP*2.5 for u in seq(32,-.725,.725)],6)
    for sg in [-1,1]:
        tube('Rubber',[roof(.725*sg,t)+UP*2.5 for t in seq(20,.095,.561)],6)
        tube('Trim',[roof(sg*.9,t) for t in seq(44)],6.4)
        tube('Ice Silver',[roof(sg,t) for t in seq(62)],12.2,12)
    # Low-profile shark fin and painted spoiler.
    fin = rounded([(3660,1655),(3760,1731),(3791,1732),(3835,1651)],16)
    slab('Ice Silver',[(x,-15,z) for x,z in fin],(0,30,0))
    def wing(u,t):
        a = abs(u)
        p = roof(u,1)
        p.x += mix(-54,174+61*a*a,t)
        p.y += u*t*45
        p.z += 8 - 18*t**2 + 19*sin(t*pi)
        return p
    patch('Ice Silver',wing,seq(30,-1,1),10,UP)
    patch('Gloss',lambda u,t:wing(u,t)-UP*(40-29*t),seq(30,-1,1),10,-UP)
    for sg in [-1,1]:
        grid('Ice Silver',[[wing(sg,t)-UP*(f*(40-29*t)) for t in seq(17)] for f in [0,1]])
    grid('Ice Silver',[[wing(u,1)-UP*d for u in seq(30,-1,1)] for d in (0,12)])
    tube('Ruby',[wing(u,1)-UP*11 for u in seq(18,-.27,.27)],8.5)
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Roof rail '+hand,'body',(0,sg*142,938))
        for off in [1]:
            rails=[]
            for t in seq(47,.103,.935):
                support = min(ease((t-.103)/.091),ease((.935-t)/.092))
                p = roof(sg*.877,t)
                p.z += 9+support*56
                rails.append(p)
            tube('Trim',rails,19,12)
            for a,b in [(.096,.2),(.489,.53),(.843,.941)]:
                def foot(t, v):
                    p = roof(sg*.877,mix(a,b,t))
                    lift = min(ease((mix(a,b,t)-.093)/.09),ease((.947-mix(a,b,t))/.097))
                    p.y += sg*24*v
                    p.z += (9+lift*56)*off - 1
                    return p
                patch('Satin',foot,14,2)
                for d in (-1,1):
                    path = [foot(t,d) for t in seq(20)]
                    grid('Satin',[path,[V((p.x,p.y,roof(sg*.877,mix(a,b,t)).z-4)) for p,t in zip(path,seq(20))]])
            break
    section('Windshield','filters',(-342,0,465))
    patch('Windshield',wind,seq(66,-1,1),33,(-1,0,1))
    # Screen-printed border and encapsulated glass gasket.
    for sg in [-1,1]:
        patch('Gloss',lambda u,t:wind(sg*u,t)+V((-1,0,1)),seq(3,.963,1),30,(-1,0,1))
        tube('Rubber',[wind(sg,t) for t in seq(40)],7)
    for t0,t1 in [(0,.077),(.937,1)]:
        patch('Gloss',lambda u,t:wind(u,t)+V((-1,0,1)),seq(45,-1,1),seq(3,t0,t1),(-1,0,1))
    tube('Rubber',[wind(u,1) for u in seq(60,-1,1)],4.5,8)
    # The raised hatch glass and wraparound D pillars.
    section('Tailgate glass','body',(449,0,391))
    patch('Privacy',rear_window,seq(52,-1,1),24,(1,0,1))
    edge1 = [fascia(s,tail_top(s),0,True) for s in seq(58,-1100,1100)]
    edge2 = [rear_window(u,0) for u in seq(58,-1,1)]
    grid('Ice Silver',[edge1,edge2],outside=UP)
    for sg in [-1,1]:
        patch('Gloss',lambda u,t:rear_window(sg*u,t)+BACK*2,seq(6,.885,1),26,BACK)
        tube('Trim',[rear_window(sg,t) for t in seq(26)],9)
    for t in seq(11,.15,.85):
        tube('Gunmetal',[rear_window(u,t)+BACK for u in seq(31,-.87,.87)],.55,4)
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Pillars '+hand,'body',(0,sg*388,405))
        # Parametric glasshouse skin meeting windshield side, roof and hatch.
        def greenhouse(u,t):
            a,b = wind(sg,t),rear_window(sg,t)
            p = mix(a,b,u)
            r = roof(sg,u)
            p.z += (1-t)*(belt(p.x)-mix(belt(a.x),belt(b.x),u))
            p.z += t*(r.z-mix(1610,1595,u))
            p.y = sg*glass_y(p.x,p.z)
            p.y += (r.y-sg*glass_y(r.x,r.z))*t**5
            return p
        patch('Ice Silver',greenhouse,90,40,(0,sg,0))
        # Single continuous chrome daylight opening with an inset, tinted
        # quarter pane. All perimeter curves are projected onto the same skin.
        outline = [(1482,1119),(1510,1157),(1614,1236),(1780,1372),(1940,1481),
                   (2066,1536),(2240,1566),(2445,1583),(2799,1590),(3160,1582),
                   (3508,1567),(3706,1557),(3828,1532),(3915,1474),(4018,1381),
                   (4033,1342),(3978,1310),(3797,1256),(3593,1201),(3440,1182),
                   (3081,1158),(2577,1132),(2104,1119),(1659,1107),(1519,1106)]
        contour = spline(outline,5,True)
        c = V((2810,1340))
        def project(p,d):
            x,z = p
            return side_glass(x,z,sg,d+14*ease((z-1430)/165))
        def step(p,scale):
            return c+(p-c)*scale
        for mat,r0,r1,h in [('Chrome',1.016,1.0,9),('Gloss',1.,.972,13),('Privacy',.972,.004,13.5)]:
            count = 21 if mat=='Privacy' else 1
            grid(mat,[[project(step(p,r),h) for p in contour] for r in seq(count,r0,r1)],True,outside=(0,sg,0))
        for r,mat,th,d in [(1.021,'Gap',3.6,7),(1.011,'Chrome',4.9,11),(.978,'Gloss',3.8,14)]:
            tube(mat,[project(step(p,r),d) for p in contour],th,8,True)
        for x0,z0,x1,z1,wide in [(1652,1116,1684,1287,19),(2526,1132,2605,1583,109),(3461,1185,3396,1570,108)]:
            patch('Gloss',lambda u,v:project((mix(x0,x1,v)+u*wide,mix(z0,z1,v)),18),
                  seq(4,-.5,.5),16,(0,sg,0))
            for edge in [-.5,.5]:
                tube('Rubber',[project((mix(x0,x1,t)+wide*edge,mix(z0,z1,t)),19) for t in seq(14)],4,7)
        for x0,x1,z1 in [(2518,2618,1634),(3512,3455,1615)]:
            tube('Gap',[project((mix(x0,x1,t),mix(belt(x0)-1,z1,t)),20) for t in seq(22)],2.7)
        tube('Ice Silver',[greenhouse(.003,t) for t in seq(40)],11,12)
        # Door-mounted side mirror with separate lower shell and indicator.
        section('Front door '+hand)
        pipe('Satin',[(1610,sg*811,1074),(1639,sg*859,1118),(1667,sg*945,1166)],29,12)
        oval('Trim',(1694,sg*949,1185),(70,107,58),36,18,rot=(0,.03,-sg*.19))
        oval('Ice Silver',(1692,sg*950,1202),(70,107,51),36,18,rot=(0,.03,-sg*.19))
        oval('Gloss',(1726,sg*954,1193),(49,99,54),36,18,rot=(0,0,-sg*.19))
        oval('Reflector',(1748,sg*954,1195),(26,91,47),36,18,rot=(0,0,-sg*.19))
        pipe('Reflector',[(1634,sg*916,1186),(1623,sg*962,1191),(1631,sg*1012,1194),
                         (1650,sg*1040,1193),(1681,sg*1055,1190)],5,7)
    # Seats, head restraints, dashtop, EyeSight housings, steering wheel.
    section('Cabin','body')
    for row,x in enumerate([2215,3247]):
        for sg in [-1,1]:
            y = sg*392
            block('Leather',(x,y,684),(534,508,186),80)
            block('Leather',(x+222,y,973),(161,518,648),77,(0,.176,0),6)
            block('Leather',(x+143,y,972),(79,361,521),37,(0,.176,0))
            for off in [-74,74]:
                cylinder('Steel',(x+256,y+off,1261),(x+270,y+off,1388),8)
            block('Leather',(x+256,y,1360),(152,268,214),73,(0,.12,0),6)
            pipe('Thread',[(x+146,y-207,792),(x+170,y-214,1090),(x+208,y-178,1241),
                           (x+207,y+181,1242),(x+169,y+218,1082),(x+146,y+211,796)],1.8)
    block('Leather',(1494,0,926),(557,1509,373),101)
    block('Trim',(1507,0,1100),(310,348,97),33)
    block('Gloss',(1660,0,1038),(77,315,259),18,(0,-.25,0))
    ring('Leather',(1822,-403,1028),(1,0,.45),174,17,48,9)
    block('Leather',(1822,-403,1028),(102,187,135),43,(0,-.41,0))
    for sg in [-1,1]:
        cylinder('Leather',(1822,-403,1028),(1822,-403+sg*165,1028),24)
        block('Satin',(1849,sg*160,1544),(218,156,112),22,(0,-.21,0))
    block('Gloss',(1894,0,1469),(68,238,77),21)
    block('Liner',(2570,0,500),(1725,1498,240),16)
    section('Front wipers','filters',(-115,0,330),'wipers')
    for u,v,t in [(-.92,-.055,.102),(-.05,.866,.087)]:
        def blade(a):
            return wind(mix(u,v,a),t-.022*sin(a*pi)+.021*a)+V((-8,0,7))
        tube('Rubber',[blade(a) for a in seq(24)],8.3)
        tube('Satin',[blade(a)+UP*7 for a in seq(24)],4.8)
        pipe('Satin',[wind(v-.064,.01),wind(v-.18,.051)-BACK*10,blade(.5)+UP*9],6.4)
        block('Trim',blade(.5),(22,89,25),7)
    section('Rear wiper','filters',(583,0,304),'rearWiper')
    tube('Rubber',[rear_window(a,.073)+BACK*16 for a in seq(19,-.59,.11)],10.5)
    pipe('Satin',[rear_window(0,.055),rear_window(0,.074)+BACK*31,rear_window(-.29,.086)+BACK*20],11)
    disc('Trim',rear_window(0,.052)+BACK*21,BACK,22,27)
