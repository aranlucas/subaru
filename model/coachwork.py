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
    y += 17*bulge
    low = ease((x-1300)/420)*ease((3430-x)/455)
    zline = 454 + (x-1500)*.024
    y += low*curve([(-120,0),(-30,4),(-12,4),(0,1),(48,-14),(82,-13),(216,0)],z-zline)
    shoulder = curve([(0,-66),(14,-45),(39,-26),(62,-14),(101,-4),(135,.4),
                      (156,2.4),(182,.8),(218,-2.2),(285,-1),(416,0)],waist)
    y += shoulder
    # Fade the crease into the rolled fender.
    y -= 2*ease((waist-117)/33)*ease((202-waist)/48)*bulge
    y += 6*exp(-((sqrt(arch_distance(x)**2+max(0,z-AXLE)**2)-502)/83)**2)
    if x>3950:
        y -= (7+34*ease((z-654)/500))*ease((x-3950)/450)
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
        if w>1100:
            return side(4230-(w-1100),z,sg,d)
        dx = curve([(0,0),(300,8),(590,34),(760,62),(867,93),(970,189),(1100,395)],w)
        y = curve([(0,0),(450,447),(635,620),(759,728),(867,800),(960,845),(1100,860)],w)
        offset = curve([(295,65),(350,24),(431,11),(502,5),(568,4),(600,9),(620,36),
                        (631,62),(655,65),(700,57),(813,54),(951,54),(1000,54),
                        (1014,48),(1035,41),(1093,61),(1146,93),(1217,134)],z)
        # Stamped recess. The horizontal reveal casts an actual shadow
        # on the mounting bosses, with a rolled 3D return at each end.
        surround=curve([(777,304),(801,335),(856,366),(914,410),(938,423),(978,390),(1018,361),(1041,309)],z)
        indentation=50*ease((z-785)/32)*ease((1031-z)/35)*ease((surround+17-w)/89)
        dx+=indentation
        # Embossed rib over the load sill and the chamfer under the crest.
        line=718-85*ease((w-478)/165)
        dx+=17*ease((line+18-z)/39)*ease((z-622)/17)*ease((659-w)/71)
        dx-=6.8*ease((z-1014)/14)*ease((1128-z)/22)*ease((825-w)/105)
    else:
        dx = curve([(0,0),(240,12),(470,51),(606,86),(735,138),(852,197),(957,305),(1100,510)],w)
        y = curve([(0,0),(238,236),(470,458),(612,592),(732,699),(848,790),(957,847),(1100,870)],w)
        offset = curve([(293,54),(320,30),(355,24),(425,30),(524,13),(594,0),(623,1),
                        (675,16),(748,36),(783,56),(856,66),(922,72),(1005,97),(1060,121)],z)
    end = ease((w-720)/380)
    angle = (pi/2)*curve([(0,0),(500,.17),(773,.31),(880,.49),(980,.77),(1100,1)],w)
    dx += (1-end)*offset
    if not back:
        # Molded bumper creases run into the fog-light housings.
        s0 = max(0,(w-460)/575)
        amount = ease(s0*3.4)*ease((1070-w)/190)
        dx += amount * curve([(-171,0),(-79,2),(-33,4),(-17,4),(14,-2),(48,-1.2),(106,0)],z-647-104*s0)
    # Evaluate the actual adjacent section at each point of the wrap. Both
    # patches share the same tangent plane, including over the shoulder line.
    if back:
        # Flare the lower corners into the cladding and tuck the
        # combination lamps inward at the belt line.
        y+=curve([(315,6),(449,12),(551,17),(703,12),(865,2),(1016,-7),(1146,-11),(1217,-14)],z)*ease((w-492)/432)
    if w>918:
        x = LENGTH-dx if back else dx
        y = mix(y,side_y(x,z),ease((w-918)/182))
    dx -= d*cos(angle)
    y += d*sin(angle)
    y += (1-end)*min(1,w/700)*(curve([(291,-28),(385,-8),(620,1),(830,0),(1080,-10)],z))
    return V((LENGTH-dx if back else dx,sg*y,z))


def nose_top(w):
    return curve([(0,1004),(291,1005),(422,997),(517,978),(643,987),(825,1005),(974,1020),(1100,belt(510))],abs(w))


def tail_top(w):
    # Sill of the backlight, shared with the moving liftgate pressing.
    return curve([(0,1143),(232,1144),(356,1149),(485,1160),(610,1179),
                  (680,1194),(710,1201),(722,1205),(827,1192),(959,1195),
                  (1100,belt(4230))],abs(w))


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


def shell_norm(x,z,sg):
    return V(((side_y(x-1,z)-side_y(x+1,z))*.5,sg,(side_y(x,z-1)-side_y(x,z+1))*.5))


def fascia_norm(w,z,back):
    if abs(w)>1098:
        return shell_norm(4230 if back else 510,z,1 if w>0 else -1)
    fw = fascia(w+1,z,0,back)-fascia(w-1,z,0,back)
    fz = fascia(w,z+1,0,back)-fascia(w,z-1,0,back)
    return fw.cross(fz) * (1 if back else -1)


def hood(u,t):
    return bonnet(u,t*(.985-.169*abs(u)**3))


def hood_shell():
    section('Bonnet','engine',(-146,0,875))
    patch('Crystal White Pearl',hood,seq(138,-1,1),48,UP)
    for sg in [-1,1]:
        tube('Gap',[hood(sg,t) for t in seq(68)],1.8)
        tube('Gap',[hood(sg*a,0) for a in seq(79,.486,1)],1.75)
        border = [hood(sg,t) for t in seq(55)]
        grid('Crystal White Pearl',[border,[p-UP*14-RIGHT*sg*5 for p in border]])
    tube('Gap',[hood(a,1) for a in seq(76,-1,1)],2.5)
    for t in [0,1]:
        rim = [hood(a,t) for a in seq(88,-1,1)]
        grid('Handle',[rim,[p-UP*14 for p in rim]])
    # Stamped underside, perimeter crimp, sound insulation and retaining clips.
    def underside(u,t):
        return hood(u,t)-UP*(13.5+10*sin(pi*t)*(1-u**4))
    patch('Handle',underside,seq(69,-1,1),25,-UP)
    def pad(u,t):
        return underside(u*(.67+.16*sin(pi*t)),mix(.107,.895,t))-UP*12
    patch('Carpet',pad,seq(36,-1,1),22,-UP)
    for sg in [-1,1]:
        for r in [.845,.916]:
            tube('Crystal White Pearl',[underside(sg*r,t)-UP for t in seq(28,.1,.9)],9)
        tube('Liner',[pad(sg,t) for t in seq(28)],7)
        for t in [.13,.46,.84]:
            disc('Satin',pad(sg*.91,t)-UP*2,UP,13,7,16,2)
        for r in [.02,.98]:
            tube('Liner',[pad(sg*t,r) for t in seq(21)],5)
        for p in [hood(sg*.85,.96),hood(sg*.45,.097)]:
            disc('Rubber',p-UP*22,UP,14,19,14,2)
        # Hinge arm and inner mounting plate actually meet at the pin.
        joint = V(motion.pivot('Bonnet')) + RIGHT*(sg*622)
        base = underside(sg*.787,.952)
        block('Steel',base,(116,34,9),3,rot=(0,-.07,0))
        pipe('Handle',[base-BACK*51,base+BACK*25,joint-BACK*9,joint],8)
        disc('Cast',joint,RIGHT,14,32,18,2)
        for d in [-36,26]:
            bolt(base+BACK*d-UP*4,-UP,7)
    p = hood(0,.055)
    tube('Steel',[p+RIGHT*25-UP*14,p+RIGHT*24-UP*75,p-RIGHT*24-UP*75,p-RIGHT*25-UP*14],5,10)
    section('Cowl','body')
    patch('Crystal White Pearl',lambda u,t:bonnet(u,mix(.985-.169*abs(u)**3,1,t)),seq(92,-1,1),8,UP)
    for sg in [-1,1]:
        q = V(motion.pivot('Bonnet')) + RIGHT*sg*622
        cylinder('Steel',q,q+BACK*73-UP*96,12,12)
        disc('Steel',q,RIGHT,9,50,16)
        bolt(q+RIGHT*24*sg,RIGHT*sg,8)
    rail = [hood(u,1)-UP*28 for u in seq(55,-1,1)]
    grid('Liner',[rail,[v+BACK*132-UP*106 for v in rail]])
    tube('Rubber',rail,11)
    for x in [275,1130]:
        pts = [V((x,sg*640,919)) for sg in [-1,1]]
        tube('Satin',pts,22,8)


def gate_half(z):
    return curve([(631,608),(634,642),(641,673),(661,710),(690,745),
                  (728,780),(805,823),(912,852),(1021,864),(1120,862),(1199,858)],z)


def bumper_base(w,back):
    if not back:
        return curve([(0,303),(610,293),(920,297),(1100,317)],abs(w))
    # The tailpipe passes through a scallop in the right-hand corner.
    # The heat shield, cover and moulded valance share its edge.
    base=curve([(0,319),(493,314),(700,318),(932,331),(1100,362)],abs(w))
    gap=abs(w-536)
    return base + curve([(0,102),(41,90),(65,64),(77,21),(88,0)],gap)


# Cut lines on the wrapped nose. Use one continuous set of samples for
# the bumper aperture, light bucket, gasket and polycarbonate cover.
def lamp_edge(w,upper):
    if upper:
        return curve([(500,903),(505,912),(532,921),(567,943),(617,952),
                      (798,978),(933,998),(1062,1017),(1081,1018),(1090,1013)],w)
    return curve([(500,903),(515,901),(530,893),(542,851),(554,807),
                  (569,802),(671,805),(696,792),(733,789),(856,799),
                  (923,822),(981,865),(1058,952),(1083,994),(1090,1013)],w)


LAMP_WS = [500,502,505,509,515,521,529,534,540,545,550,554,557,565]+seq(68,570,1060)+[1068,1074,1081,1086,1088,1090]


def fascia_panels():
    def strip_patch(coords,back=False):
        rows = [[fascia(w,z,0,back) for w,z in row] for row in coords]
        normals = [fascia_norm(w,z,back) for row in coords for w,z in row]
        grid('Crystal White Pearl',rows,outside=BACK if back else -BACK,normals=normals)
        return rows
    def hem(line,movement,mat='Trim'):
        grid(mat,[line,[p+movement for p in line]])
    section('Front bumper','cooling',(-601,0,22))
    def band(ws,low,high,count):
        rows=strip_patch([[(w,mix(low(abs(w)),high(abs(w)),v)) for w in ws] for v in seq(count)])
        return rows
    bottom=lambda w:bumper_base(w,False)
    middle=band(seq(104,-500,500),bottom,nose_top,80)
    hem(middle[0],BACK*153,'Liner')
    hem(middle[-1],BACK*54-UP*11,'Trim')
    for sg in [-1,1]:
        ws=[w*sg for w in LAMP_WS]
        low=band(ws,bottom,lambda w:lamp_edge(w,False),75)
        high=band(ws,lambda w:lamp_edge(w,True),nose_top,6)
        end=band(seq(3,1090*sg,1100*sg),bottom,nose_top,72)
        for row in [low[0],end[0]]:
            hem(row,BACK*153,'Liner')
        for row in [high[-1],end[-1]]:
            hem(row,BACK*37-UP*12,'Satin')
        for edge in [low[-1],high[0]]:
            grid('Trim',[edge,[p+V((36,-sg*23,0)) for p in edge]])
    section('Rear bumper','body',(536,0,48))
    rows = strip_patch([[(w,mix(bumper_base(w,True),631,t)) for w in seq(252,-1100,1100)]
                       for t in seq(22)],True)
    hem(rows[0],-BACK*177,'Liner')
    hem(rows[-1],-BACK*138,'Satin')
    # Only the center panel belongs to the moving liftgate. The rocker,
    # jambs and quarters stay with the body, including the outer lamps.
    for sg,hand in [(-1,'L'),(1,'R')]:
        def upper(u,z,move):
            edge = gate_half(z)
            w = sg*(u*edge if move else mix(edge,1100,u))
            return w,z+ease((z-1030)/169)*(tail_top(w)-1199)
        levels = [631,633,636,641,647]+seq(26,653,768)[:-1]+seq(61,768,1076)[:-1]+seq(15,1076,1199)
        section('Quarter '+hand,'body',(220,sg*325,165))
        rows = strip_patch([[upper(u,z,False) for u in seq(39)] for z in levels],True)
        inner = [v[0] for v in rows]
        hem(inner,-BACK*112,'Handle')
        tube('Rubber', [q-BACK*68+RIGHT*sg*8 for q in inner],12)
        section('Liftgate','body',(636,0,409))
        rows = strip_patch([[upper(u,z,True) for u in seq(86)] for z in levels],True)
        edge = [row[-1] for row in rows]
        for line in [edge,rows[0],rows[-1]]:
            tube('Gap',line,2.65)
            hem(line,-BACK*64,'Crystal White Pearl')
        grid('Satin',[[q-BACK*65 for q in row] for row in rows],outside=-BACK)
        tube('Trim',[q-BACK*68 for q in edge],9.5)
        block('Trim',(4448,sg*300,901),(45,558,412),22,rot=(0,-.08,0))
        block('Gloss',(4481,sg*410,695),(36,144,45),14)
        cylinder('Aluminum',(4501,sg*9,627),(4467,sg*9,627),5,8)
    section('Rear bumper')
    block('Liner',(4360,0,551),(324,1320,192),56)
    block('Satin',(4420,0,670),(155,1220,66),15)
    block('Steel',(4420,0,705),(67,119,8),3)
    tube('Machined',[(4420,-24,705),(4420,-24,728),(4420,24,728),(4420,24,705)],5,8)

def bottom_line(x):
    dx = arch_distance(x)
    return max(sill(x),arch_height(dx,443)) if dx<=443 else sill(x)


def outer_skin(xs,sg,lo=bottom_line,hi=belt,divs=56):
    # Keep the upper loops parallel to the swage line. Parametric normals
    # preserve the tangent right across independent swinging panel surfaces.
    rows,normals = [],[]
    for t in seq(divs):
        row = []
        for x in xs:
            z = mix(lo(x),hi(x),t*(1.39-.39*t))
            row.append(side(x,z,sg))
            normals.append(shell_norm(x,z,sg))
        rows.append(row)
    grid('Crystal White Pearl',rows,outside=RIGHT*sg,normals=normals)
    return rows


def fuel_aperture():
    # Passenger side filler neck with an inset bay, tether, cap, and latch.
    cx,cz=3777,1031
    def dz(x):
        return sqrt(max(.01,93**2-(x-cx)**2))
    left,right = cx-93,cx+93
    xs=sorted(set(seq(32,left,right)+[left+k for k in [.3,1,3,6,9]]+[right-k for k in [.3,1,3,6,9]]))
    outer_skin(seq(18,3512,left),1)
    outer_skin(seq(31,right,4230),1)
    outer_skin(xs,1,hi=lambda x:cz-dz(x),divs=19)
    outer_skin(xs,1,lo=lambda x:cz+dz(x),divs=19)
    pairs = [(x,cz-dz(x)) for x in xs]+[(x,cz+dz(x)) for x in xs[::-1]]
    rim = [side(x,z,1) for x,z in pairs]
    c = side(cx,cz,1)
    pocket = [V((p.x,807,p.z)) for p in rim]
    grid('Handle',[rim,pocket],True)
    tube('Gap',rim,3.3,8,True)
    face('Satin',pocket,RIGHT)
    for y,r,mat in [(812,63,'Liner'),(820,48,'Machined'),(833,44,'Rubber'),(846,40,'Trim')]:
        disc(mat,(cx+6,y,cz),RIGHT,r,16,36,3)
    for i in range(20):
        a=i*tau/20
        disc('Satin',(cx+6+39*cos(a),847,cz+39*sin(a)),RIGHT,3.8,14,8)
    block('Satin',(cx+6,858,cz),(75,20,17),5,(0,.17,0))
    pipe('Rubber',[(cx+40,841,cz),(cx+48,842,cz-48),(cx-19,841,cz-69),(cx-76,837,cz-29)],3)
    disc('Satin',(cx+73,836,cz),RIGHT,9,59,12,2)
    section('Fuel door','body',(59,413,120))
    rows = [[side(x,cz+dz(x)*t,1) for x in xs] for t in seq(16,-1,1)]
    grid('Crystal White Pearl',rows,outside=RIGHT,normals=[shell_norm(p.x,p.z,1) for row in rows for p in row])
    grid('Handle',[rim,[p-RIGHT*8 for p in rim]],True)
    grid('Handle',[[p-RIGHT*8 for p in row] for row in rows],outside=-RIGHT)
    block('Satin',c-RIGHT*13,(83,6,45),2)
    pipe('Steel',[(3691,864,cz),(3702,837,cz),(3724,850,cz),(3724,881,cz)],9)


def side_panels(sg,hand):
    for name,x0,x1,move in [
        ('Fender',510,1433,(0,sg*326,155)),
        ('Front door',1433,2518,(-40,sg*671,192)),
        ('Rear door',2518,3512,(25,sg*671,192)),
        ('Quarter',3512,4230,(220,sg*325,165))]:
        label = name+' '+hand
        door = 'door' in name
        section(label,'body',move)
        xs = seq(int((x1-x0)/13),x0,x1)
        for axle in [FRONT,REAR]:
            for k in [-1,1]:
                xs.extend(axle+k*(443-d) for d in [-.02,0,.25,.7,2,5,10,25,55] if x0<axle+k*(443-d)<x1)
        xs = sorted(set(xs))
        if name=='Quarter' and sg>0:
            fuel_aperture()
            section(label)
            rows = [[side(x,mix(bottom_line(x),belt(x),t),sg) for x in xs] for t in seq(50)]
        else:
            rows = outer_skin(xs,sg)
        # Folded seams, inner skins and outer weatherstrip. The trailing
        # edge of the rear door follows the arch instead of cutting through it.
        if door:
            def inner(p):
                depth = 118 - 42*ease((p.x-3112)/163)
                return V((p.x,sg*min(742,abs(p.y)-depth),p.z))
            grid('Satin',[[inner(p) for p in row] for row in rows[::4]],outside=-RIGHT*sg)
            corners=[rows[0],[row[-1] for row in rows],rows[-1][::-1],[row[0] for row in rows][::-1]]
            for edge in corners:
                grid('Crystal White Pearl',[edge,[inner(p) for p in edge]])
                tube('Rubber',[inner(p)+sg*RIGHT*9 for p in edge],7)
            x = x1-148
            z = belt(x)-126
            pos = side(x,z,sg,-3)
            oval('Steel',pos,(60,7,38),38,12,rot=(0,-.04,0))
            oval('Handle',pos-UP*4,(57,9,31),36,11)
            path = [(x+dx,sg*(side_y(x+dx,z)+dy),z+dx*.051) for dx,dy in
                    [(-97,-3),(-90,9),(-73,17),(-20,23),(42,21),(74,16),(94,9),(95,-2)]]
            tube('Crystal White Pearl',spline(path,5),13.1,12)
            tube('Handle',spline([V(p)+V((0,sg*9,-6)) for p in path[1:-1]],5),3.7)
            for d in [-1,1]:
                tube('Gap',[side(x+55,z+dz+3,sg,dz*d*.23+30) for dz in [-7,0,8]],1.1,5)
            block('Gap',side(x-61,z-2,sg,31),(9,3,4),1)
            if hand=='L' and name=='Front door':
                disc('Steel',side(x+72,z+3,sg,30),RIGHT,7,4,16)
            # Edge latch and the pivot knuckles.
            q = V(motion.pivot(label))
            for h in [520,953]:
                j = V((q.x,q.y,h))
                disc('Steel',j,UP,14,73,16,2)
                disc('Machined',j,UP,9,96,14)
                block('Handle',j+BACK*34-RIGHT*sg*18,(72,46,30),7)
            block('Gloss',(x1,sg*791,939),(7,65,66),3)
            disc('Steel',(x1+4,sg*790,942),BACK,17,9,18,2)
            for h in [-22,22]:
                bolt((x1+5,sg*813,942+h),BACK,4)
        else:
            for edge in [rows[0],rows[-1]]:
                grid('Trim',[edge,[p-V((0,sg*40,8)) for p in edge]])
            end = -1 if name=='Fender' else 0
            edge = [row[end] for row in rows]
            grid('Handle',[edge,[p-V((0,sg*109,0)) for p in edge]])
        if name!='Fender':
            tube('Gap',[row[0] for row in rows],2.25,8)
        else:
            tube('Gap',side_path([(510,776),(570,711),(624,645)],sg,1.5),2.1)
    section('Skirt '+hand,'body',(0,sg*325,-135))
    def rocker(x,t):
        z0 = sill(x)
        z1 = 374 + (x-1400)*.015 + 25*ease((x-1540)/101) - 25*ease((x-3000)/115)
        dy = curve([(0,-55),(.09,6),(.2,25),(.55,28),(.72,17),(.8,9),(.98,9),(1,0)],t)
        return side(x,mix(z0-7,z1,t),sg,dy)
    for a,b in [(1384,2518),(2518,3216)]:
        section(('Front' if a<1500 else 'Rear')+' door '+hand)
        patch('Trim',rocker,seq(53,a,b),[0,.06,.09,.2,.47,.55,.68,.76,.82,.94,.99,1],RIGHT*sg)
        patch('Satin',lambda x,t:rocker(x,t)+RIGHT*sg*2,seq(37,max(1596,a),min(b,3050)),seq(3,.22,.48),RIGHT*sg)
        tube('Gap',[rocker(x,.988) for x in seq(37,a,b)],2)
    tube('Gap',[rocker(2518,t) for t in seq(14)],2.65)
    for ax,where in [(FRONT,'F'),(REAR,'R')]:
        def arch(r,d=0,portion=0):
            arr = []
            join = math_acos_signed((3512-ax)/r)
            start, stop = (pi,join) if portion==-1 else ((join,0) if portion==1 else (pi,0))
            for a in seq({-1:31,1:43,0:74}[portion],start,stop):
                x = ax + r*pow(abs(cos(a)),2/2.32)*(1 if cos(a)>0 else -1)
                z = AXLE + r*pow(max(0,sin(a)),2/2.32)
                arr.append(side(x,z,sg,d))
            if portion!=1:
                x = arr[0].x
                arr.insert(0,side(x,sill(x)-2,sg,d))
            if portion!=-1:
                x = arr[-1].x
                arr.append(side(x,sill(x)-2,sg,d))
            return arr
        for portion in ([-1,1] if ax==REAR else [0]):
            if portion==-1:
                section('Rear door '+hand)
            else:
                section('Arch '+where+hand,'body',(0,sg*379,125))
            grid('Trim',[arch(r,d,portion) for r,d in [(423,-69),(423,2),(427,8),(432,10),(464,6),(470,3),(472,-2)]],
                 outside=RIGHT*sg)
            tube('Satin',arch(468,5,portion),2.1,6)
        section('Wheelhouse '+where+hand,'body')
        a = arch(431,-24)
        b = [V((p.x,sg*560,p.z)) for p in a]
        grid('Liner',[a,b])
        face('Shadow',b,RIGHT*sg)
        for p in a[::10]:
            bolt(p,RIGHT*sg,5,'Satin')


def math_acos_signed(x):
    from math import acos
    return acos((1 if x>=0 else -1)*min(1,abs(x))**1.16)


def body():
    hood_shell()
    fascia_panels()
    for sg,hand in [(-1,'L'),(1,'R')]:
        side_panels(sg,hand)
    section('Underbody','body')
    block('Liner',(2307,0,392),(1868,1425,88),27)
    block('Liner',(1324,0,770),(121,1375,647),43)
    for sg in [-1,1]:
        block('Liner',(2290,sg*687,344),(1837,191,139),32)
        block('Satin',(2300,sg*571,281),(2162,94,96),21)
        block('Trim',(2375,sg*732,407),(2035,92,65),22)
        block('Liner',(3850,sg*671,646),(829,219,352),77)
        block('Satin',(3778,sg*716,983),(755,111,355),34)
        block('Liner',(1044,sg*664,785),(435,185,113),28)
        for x in [965,3635]:
            block('Satin',(x,sg*394,278),(142,302,102),27)



def glass_y(x,z):
    # Tumblehome and the higher beltline at the back of the DLO.
    t = clamp((z-belt(x))/(1644-belt(x)))
    y = side_y(x,belt(x))
    # A smooth shoulder line avoids copying the fender bulges onto the glass.
    belt_radius=mix(y,810-14*ease((x-3465)/775),ease(t/.47))
    return mix(belt_radius,631,t) + 19*sin(t*pi) - 25*t**4 - 22*t*ease((x-3420)/720)


def wind(u,t):
    a = abs(u)
    bottom = bonnet(u,1)
    z = mix(bottom.z,1623-29*a*a-19*a**6,t) + 22*sin(t*pi)+296*t**7*(1-t)
    x = mix(bottom.x,1813+201*a**2.35,t) - 16*sin(t*pi)
    edgez = mix(1135,1575,t) + 22*sin(t*pi)+296*t**7*(1-t)
    edgex = mix(1400,2014,t) - 16*sin(t*pi)
    y = glass_y(edgex,edgez)*u
    return V((x,y,z))


def rear_window(u,t):
    # At the glass edge u=.85 the aperture, frit, jamb and roof spoiler
    # all use the same section. Only the white shoulder wraps around the
    # corner. The flat middle of the glass is a shallow cylindrical bow.
    a = abs(u)
    h = -1 if u<0 else 1
    b = min(a/.85,1)
    w = 722*b
    start = fascia(w,tail_top(w),0,True)
    z = mix(start.z,1605-22*b*b,t)+6*sin(t*pi)+174*t**8*(1-t)
    y = mix(start.y,520*b,t)+6*b*sin(t*pi)
    x = mix(start.x,4142-52*b*b,t)+16*sin(t*pi)
    if a>.85:
        v=clamp((a-.85)/.15)
        outer=fascia(mix(722,1100,v),tail_top(mix(722,1100,v)),0,True)
        edge_x=mix(4230,4036,t)+22*sin(pi*t)
        edge_z=mix(1213,1543,t)+7*sin(t*pi)+123*t**8*(1-t)
        yt=glass_y(4036,1543)
        x=mix(outer.x,mix(4090,4036,v),t)+mix(16,22,v)*sin(t*pi)
        z=mix(outer.z,1583-18*v-22*v*v,t)+mix(6,7,v)*sin(t*pi)+mix(174,123,v)*t**8*(1-t)
        y=mix(outer.y,mix(520,yt,1-(1-v)**1.55),t)
        y+=mix(6*sin(t*pi),glass_y(edge_x,edge_z)-mix(glass_y(4230,1213),yt,t),v)
    return V((x,h*y,z))


def roof(u,t):
    p = mix(wind(u,1),rear_window(u,1),t)
    # Convex cross-bow, rounded cant rails and a slightly falling rear.
    arch=pow(max(0,sin(t*pi)),.82)
    p.z+=(43+20*u*u-8*abs(u)**7)*arch
    edge=mix(wind(1,1),rear_window(1,1),t)
    edge.z+=55*arch
    p.y+=(glass_y(edge.x,edge.z)-edge.y)*u
    return p


def side_glass(x,z,sg,d=0):
    return V((x,sg*(glass_y(x,z)+d),z))


def glazing():
    section('Roof panel','body',(0,0,712))
    # Factory solid roof, matching the Base Plus configuration.
    patch('Crystal White Pearl',roof,seq(66,-1,1),68,UP)
    patch('Headliner',lambda u,t:roof(u,t)-UP*41,seq(36,-1,1),43,-UP)
    for sg in [-1,1]:
        tube('Trim',[roof(sg*.89,t) for t in seq(64)],5)
        tube('Crystal White Pearl',[roof(sg,t)-UP*3-RIGHT*sg*2 for t in seq(68)],4,12)
        tube('Headliner',[roof(sg,t)-UP*37-RIGHT*sg*31 for t in seq(68)],20,10)
        for v in [.172,.346,.521,.697]:
            tube('Crystal White Pearl',[roof(sg*v,t)-UP*5 for t in seq(56,.29,.91)],6.3,9)
    # Roof-mounted antenna. The shell flares out to a gasket at its
    # base and has a rounded spine when viewed directly from behind.
    def fin(x,w,z,h):
        return [V((x+w*u,h*v,z)) for u,v in circle(1,40)]
    antenna=[fin(*s) for s in [(3718,92,1624,35),(3718,97,1635,36),(3719,93,1641,35),
                               (3730,76,1653,29),(3741,61,1668,23),(3754,44,1688,15),
                               (3767,26,1710,10),(3774,14,1718,8),(3776,6,1721,5)]]
    grid('Rubber',antenna[:2],True)
    grid('Crystal White Pearl',antenna[1:],True)
    face('Crystal White Pearl',antenna[-1],UP,True)
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Roof rail '+hand,'body',(0,sg*142,938))
        def foot(t):
            p = roof(sg*.871,t)
            lift = min(ease((t-.071)/.128),ease((.965-t)/.113))
            return p + UP*(-8+lift*65)
        rails = [foot(t) for t in seq(68,.071,.965)]
        # Low oval extrusions with shaped, tapered end feet.
        rail_rows=[[p+V((0,y,z)) for y,z in circle(24,21,13)] for p in rails]
        grid('Trim',rail_rows,True)
        for k in (0,-1):
            face('Trim',rail_rows[k])
        tube('Gunmetal',[p+RIGHT*sg*18+UP*7 for p in rails],1.8,7)
        for a,b in [(.066,.216),(.491,.526),(.835,.972)]:
            ts=seq(24,a,b)
            paths=[]
            for r in [-1,1]:
                lip = [foot(t)+RIGHT*r*22 for t in ts]
                base = [roof(sg*.871,t)+RIGHT*r*31-UP*6 for t in ts]
                grid('Satin',[lip,base])
                tube('Rubber',base,4)
                paths.extend([lip,base])
            for i in [0,-1]:
                face('Satin',[paths[k][i] for k in [0,1,3,2]])
    section('Windshield','body',(-342,0,465))
    patch('Windshield',wind,seq(70,-1,1),33,(-1,0,1))
    for sg in [-1,1]:
        patch('Gloss',lambda u,t:wind(sg*u,t)+V((-1,0,1)),seq(3,.957,1),30,(-1,0,1))
        tube('Rubber',[wind(sg,t) for t in seq(50)],6)
        tube('Headliner',[wind(sg,t)+V((35,-sg*22,-23)) for t in seq(40)],34,10)
    for t0,t1 in [(0,.072),(.944,1)]:
        patch('Gloss',lambda u,t:wind(u,t)+V((-1,0,1)),seq(45,-1,1),seq(3,t0,t1),(-1,0,1))
    tube('Rubber',[wind(u,1) for u in seq(60,-1,1)],4.5,8)
    # EyeSight camera frit, rearview mirror mount.
    patch('Gloss',lambda u,t:wind(u,t)+V((1,0,-1)),seq(22,-.132,.132),seq(7,.821,1),(-1,0,1))
    section('Liftgate')
    patch('Rear tint',rear_window,seq(96,-.85,.85),seq(38,0,.870),(1,0,1))
    inset = V((-1.65,0,-1.55))
    # Bonded ceramic edge is below the glass. Its rounded corners blend
    # into the upper shade strip and the broad, curved lower surround.
    for sg in [-1,1]:
        def margin(t):
            return .767-.105*(1-ease(t/.182))-.093*ease((t-.698)/.121)
        patch('Gloss',lambda u,t:rear_window(sg*mix(margin(t),.85,u),t)+BACK*1.9,9,seq(52,0,.871),BACK)
        lip=[rear_window(sg*.85,t) for t in seq(52,0,.866)]
        tube('Rubber',lip,4.5,9)
        tube('Gap',[p+BACK*3 for p in lip],2.4,7)
        inner=[p-BACK*45-RIGHT*sg*25-UP*9 for p in lip]
        grid('Trim',[lip,inner])
        tube('Trim',inner,16,12)
        tube('Copper',[rear_window(sg*(margin(t)-.003),t)+inset*.8 for t in seq(31,.12,.832)],1.1,6)
    for t in seq(12,.149,.766):
        # Horizontal heater conductors follow constant world-height lines.
        def conductor(u):
            a=rear_window(u,0).z
            b=rear_window(u,1).z
            return rear_window(u,clamp((mix(1143,1614,t)-a)/(b-a)))+inset*.58
        tube('Copper',[conductor(u) for u in seq(53,-.783,.783)],.54,5)
    for t0,t1 in [(0,.052),(.795,.873)]:
        patch('Gloss',lambda u,t:rear_window(u,t)+BACK*1.4,seq(84,-.85,.85),seq(7,t0,t1),BACK)
    tube('Rubber',[rear_window(u,0) for u in seq(96,-.85,.85)],3.3,8)
    tube('Trim',[rear_window(u,.950)-BACK*60-UP*18 for u in seq(48,-.84,.84)],26,10)
    for sg,hand in [(-1,'L'),(1,'R')]:
        opening=.85+.15*(858-722)/378
        for begin,end,assembly in [(.85,opening,'Liftgate'),(opening,1,'Quarter '+hand)]:
            section(assembly)
            shoulder=[]
            highlights=[]
            for t in seq(36):
                path=[]
                for u in seq(21,begin,end):
                    p = rear_window(u*sg,t)
                    a=rear_window(min(1,u+.002)*sg,t)-rear_window(max(.85,u-.002)*sg,t)
                    b=rear_window(u*sg,min(1,t+.002))-rear_window(u*sg,max(0,t-.002))
                    n = a.cross(b).normalized()*sg
                    w = 722+378*(u-.85)/.15
                    lower=fascia_norm(sg*w,tail_top(w),True).normalized()
                    highlights.append(mix(lower,n,ease(t/.12)).normalized())
                    path.append(p)
                shoulder.append(path)
            grid('Crystal White Pearl',shoulder,outside=BACK,normals=highlights)
        tube('Handle',[rear_window(sg,t) for t in seq(52)],.75,8)
        sill=[rear_window(opening*sg,t) for t in seq(48)]
        tube('Handle',sill,1.33,8)
        back=[p-BACK*81-UP*27-RIGHT*sg*27 for p in sill]
        grid('Handle',[sill,back])
        tube('Trim',back,16,9)
        tube('Rubber',[p-BACK*69-UP*14-RIGHT*sg*23 for p in sill],10.5)
        p = V(motion.pivot('Liftgate')) + sg*RIGHT*425
        cylinder('Steel',p-BACK*106,p,15,12)
        disc('Cast',p,RIGHT,15,74,12)
        section('Liftgate')
        tube('Gunmetal',[p,p+BACK*43-UP*9,rear_window(sg*.712,.918)-BACK*75-UP*49],11)
        bolt(p+RIGHT*sg*41,RIGHT*sg,8)
        # Matching clevis pins. Viewer computes the telescoping shaft between them.
        disc('Cast',(4270,sg*582,1364),RIGHT,11,42,12)
    # Short, body-color header on the US base trim. A continuous return
    # from the roof replaces a separate overhanging wing.
    def header(u,t):
        top=rear_window(u,1)
        end=rear_window(u,.850-.068*ease((abs(u)-.728)/.122))
        return mix(top,end,t)+V((12,0,9))*sin(pi*t*.96)+BACK*5*t
    patch('Crystal White Pearl',header,seq(72,-.85,.85),18,(1,0,1))
    grid('Gloss',[[header(u,1)-UP*h for u in seq(72,-.85,.85)] for h in [0,6]])
    tube('Gap',[header(u,0)-UP*1 for u in seq(76,-opening,opening)],1.5,8)
    for sg in [-1,1]:
        grid('Crystal White Pearl',[[header(sg*.85,t) for t in seq(22)],
              [rear_window(sg*.862,1-.218*t) for t in seq(22)]])
    def third(u,t):
        return header(u*(.349-.064*t),.268+.56*t)+BACK*4+UP*1
    patch('Red lens',third,seq(54,-1,1),8,BACK)
    grid('Gap',[[third(u,t) for u in seq(49,-1,1)] for t in [.95,1.08]])
    for i in range(17):
        p=third(i/8.7-.922,.44)
        block('Stop',p,(6,19,9),2,rot=(0,.32,0))
    tube('Ruby',[third(u,.08)+BACK*2 for u in seq(28,-.988,.988)],2.6,8)
    block('Gloss',third(.68,.77)+BACK*3,(11,32,6),2)
    disc('Trim',third(.68,.78)+BACK*9,BACK,3,4,10)


def mirror(sg,hand):
    section('Front door '+hand)
    # Two-stage base is secured to the door below the triangular quarterlight.
    mount = [(1577,1116),(1587,1058),(1671,1080),(1701,1126),(1647,1133)]
    shape = rounded(mount,16)
    slab('Satin',[side(x,z,sg,-6) for x,z in shape],RIGHT*sg*35)
    root = V((1626,sg*859,1099))
    a = [(x,sg*y,z) for x,y,z in [(1615,844,1094),(1622,878,1095),(1631,904,1113),(1640,927,1146)]]
    tube('Satin',spline(a,5),28,12)
    block('Trim',(1648,sg*916,1144),(98,72,42),20,(0,0,sg*.25))
    disc('Gloss',(1647,sg*921,1152),UP,37,9,24,3)
    c=V((1657,sg*915,1217))
    def local(x,y,z):
        return c+V((x+.23*y,sg*(y-.1*x),z-.069*y))
    # Molded cap, lower shell, split line, convex mirror and retaining lip.
    profile=rounded([(-98,-51),(-89,54),(-51,76),(55,65),(101,46),
                     (108,2),(101,-40),(82,-59),(-67,-59)],[32,22,26,28,21,30,18,17,25],6)
    def row(x,r):
        return [local(x,y*r,z*r) for y,z in profile]
    rings=[row(x,r) for x,r in [(-84,.052),(-82,.25),(-77,.49),(-66,.71),(-47,.91),
                                (-31,.98),(-6,1),(24,1.013),(53,1),(59,.973),(55,.922),(47,.901)]]
    for j,p in enumerate(profile):
        k=(j+1)%len(profile)
        mat='Trim' if .5*(p.y+profile[k].y)>-18 else 'Satin'
        grid(mat,[[r[j],r[k]] for r in rings[:9]],outside=local(-27,p.x,p.y)-c)
    grid('Trim',rings[8:],True)
    face('Trim',rings[0],-BACK)
    face('Gloss',rings[-1],BACK)
    tube('Rubber',row(47,.862),4,7,True)
    grid('Reflector',[row(52-8*r*r,r) for r in seq(8,.001,.867)],True,outside=BACK)
    block('Trim',root,(48,41,51),11)


def windows(sg,hand):
    # The A and D pillar edges are sampled on the adjacent windshield and
    # hatch surfaces. Each moving pane has its own slot under the belt rail.
    lookup = [wind(1,t) for t in seq(58)[:-1]]+[roof(1,t) for t in seq(99)[:-1]]+[
        rear_window(1,t) for t in seq(43,1,0)]
    top_keys = [(p.x,p.z) for p in lookup]
    def topline(x):
        return curve(top_keys,x)
    def shift(x):
        return curve([(1400,0),(1655,19),(2190,59),(2518,124),(3512,39),(3810,0)],x)
    def sel(x,t):
        return x+shift(x)*t
    def surface(x,v,d=0):
        k=sel(x,v)
        return side_glass(k,mix(belt(k),topline(k),v),sg,d)
    def upper(x):
        z = curve([(1486,1147),(1510,1171),(1739,1342),(1944,1483),(2066,1535),
                   (2270,1567),(2577,1581),(2929,1583),(3469,1573),(3710,1553),(3826,1525),
                   (3917,1450),(4007,1366),(4029,1338),(4034,1326),(4036,1316)],x)
        return min(topline(x)-32,z)
    def lower(x):
        return belt(x)+9+curve([(1486,2),(1550,0),(3370,0),(3510,2),(3710,18),
                                (3954,47),(4012,57),(4033,68),(4036,79)],x)
    def zfrac(x,fn):
        t=.5
        for _ in range(3):
            ax=sel(x,t)
            t=clamp((fn(ax)-belt(ax))/max(1,topline(ax)-belt(ax)))
        return t
    def sash(x,t,d=0):
        return surface(x,mix(zfrac(x,lower),zfrac(x,upper),t),d)
    section('Pillars '+hand,'body',(0,sg*391,373))
    for x0,x1 in [(1400,1486),(4036,4230)]:
        patch('Crystal White Pearl',lambda x,t:surface(x,t),seq(22,x0,x1),19,RIGHT*sg)
        patch('Headliner',lambda x,t:surface(x,t,-45),seq(22,x0,x1),12,-RIGHT*sg)
    for x0,x1,label in [(1486,2518,'Front door '),(2518,3512,'Rear door '),(3512,4036,'Quarter ')]:
        section('Pillars '+hand)
        xs=seq(round((x1-x0)/17),x0,x1)
        if label=='Quarter ':
            xs=xs[:-3]+[3990,4002,4012,4020,4026,4030,4033,4035,4036]
        for bottom in [False,True]:
            if bottom:
                section(label+hand)
            af = [zfrac(x,lower if bottom else upper) for x in xs]
            def line(t,d):
                return [surface(x,a*t if bottom else mix(a,1,t),d) for a,x in zip(af,xs)]
            grid('Crystal White Pearl',[line(v,0) for v in seq(6)],outside=RIGHT*sg)
            if not bottom:
                inner = line(0,-61)
                grid('Headliner',[inner,line(1,-61)],outside=-RIGHT*sg)
                grid('Liner',[line(0,0),inner])
                tube('Rubber',line(0,-38),11)
            else:
                grid('Trim',[line(1,0),line(1,-54)])
        section(label+hand)
        if label=='Quarter ':
            # A single unbroken extrusion goes around the quarterlight.
            # Both rails meet at the radiused tip with no overlapping caps.
            path=[sash(x,0,3) for x in xs[:-1]]+[sash(x,1,3) for x in reversed(xs)]
            tube('Gloss',path,8.2,11)
            tube('Satin',[p-RIGHT*sg*16 for p in path],10,10)
            tube('Rubber',[p-RIGHT*sg*6 for p in path],8.5,9)
        else:
            for v in [0,1]:
                path=[sash(x,v,3) for x in xs]
                tube('Gloss',path,9.3 if v else 9,9)
                tube('Rubber',[p+UP*(10 if not v else -11)-RIGHT*sg*4 for p in path],6.5,9)
                tube('Satin',[p-RIGHT*sg*18 for p in path],12,9)
                if v:
                    tube('Handle',[p+UP*6+RIGHT*sg*4 for p in path],2.8,7)
        for x,w in [(x0,1),(x1,-1)]:
            if x==4036:
                continue
            end=x+({2518:53,3512:34}.get(x,10)*w)
            patch('Gloss',lambda a,v:sash(a,v,6),seq(5,x,end),21,RIGHT*sg)
            patch('Satin',lambda a,v:sash(a,v,-29),seq(3,x,end),14,-RIGHT*sg)
            tube('Rubber',[sash(end,t,2) for t in seq(21)],5.4)
            start=[sash(x,t,9) for t in seq(21)]
            tube('Gap',start,2.1,7)
            grid('Satin',[start,[p-RIGHT*sg*39 for p in start]])
        if label=='Front door ':
            patch('Side tint',lambda x,v:sash(x,v,-3),seq(19,1491,1662),18,RIGHT*sg)
            tube('Gloss',[sash(1661,v,1) for v in seq(17)],10)
            x0=1611
        if label!='Quarter ':
            section(label.split()[0]+' window '+hand,'body',(0,sg*660,315))
        a,b=x0+(32 if x0==3512 else 51),x1-({4036:3,3512:32}.get(x1,51))
        patch('Side tint' if label.startswith('Front') else 'Rear tint',
              lambda x,v:sash(x,v,-3),seq(34,a,b),25,RIGHT*sg)
        tube('Dark Glass',[sash(x,1,-3) for x in seq(34,a,b)],2.1,6)
    section('Front door '+hand)
    patch('Crystal White Pearl',lambda x,t:surface(x,t),seq(8,1433,1486),seq(3,0,.05),RIGHT*sg)
    tube('Gap',[side(x,belt(x),sg) for x in seq(7,1433,1486)],2.6)
    section('Pillars '+hand)
    # Pillars run down to the rocker, with inner seals, hinge plates and strikers.
    for x,dx,w in [(1445,40,96),(2518,124,79),(3512,39,59)]:
        pts = [V((x,sg*712,405)),V((x,sg*707,800)),V((x,sg*699,belt(x)))]
        pts += [surface(x,t,-80) for t in seq(14,.06,1)]
        grid('Trim',[[p+V((a,b*sg,0)) for a,b in rounded([(-w/2,-35),(w/2,-35),(w/2,35),(-w/2,35)],13,3)]
                     for p in pts],True)
        tube('Rubber',[q+RIGHT*sg*36 for q in pts],10)
        for u in [-1,1]:
            tube('Rubber',[q+V((u*w/2,sg*26,0)) for q in pts],9)
        if x!=3512:
            joint = V(motion.pivot(('Front' if x==1445 else 'Rear')+' door '+hand))
            for h in [520,953]:
                q=V((joint.x,joint.y,h))
                block('Handle',q-RIGHT*sg*86-BACK*13,(53,176,63),8)
                for z in [-25,25]:
                    disc('Steel',q+UP*z,UP,17,16,17,2)
                    bolt(q+UP*z-RIGHT*sg*62,RIGHT*sg,6)
        if x!=1445:
            block('Handle',(x,sg*756,940),(45,24,82),6)
            tube('Steel',[(x,sg*758,918),(x,sg*803,918),(x,sg*803,958),(x,sg*758,958)],5)
    mirror(sg,hand)


def cabin():
    glazing()
    for sg,hand in [(-1,'L'),(1,'R')]:
        windows(sg,hand)

    from interior import interior
    interior()
    section('Front wipers','filters',(-115,0,330),'wipers')
    for u,v,t in [(-.92,-.055,.102),(-.05,.866,.087)]:
        def blade(a):
            return wind(mix(u,v,a),t-.022*sin(a*pi)+.021*a)+V((-8,0,7))
        tube('Rubber',[blade(a) for a in seq(24)],8.3)
        tube('Satin',[blade(a)+UP*7 for a in seq(24)],4.8)
        pipe('Satin',[wind(v-.064,.01),wind(v-.18,.051)-BACK*10,blade(.5)+UP*9],6.4)
        block('Trim',blade(.5),(22,89,25),7)
    section('Rear wiper','filters',(583,0,304),'rearWiper')
    # Park position is inclined toward the right, in the lower viewing area.
    def edge(a):
        base=rear_window(a,0).z
        return rear_window(a,(1169+247*a-base)/(rear_window(a,1).z-base))
    tube('Rubber',[edge(a)+BACK*7 for a in seq(36,.083,.509)],6.1,9)
    pipe('Satin',[edge(0)+BACK*23,edge(.11)+BACK*31,edge(.26)+BACK*24,edge(.315)+BACK*12],12.5)
    tube('Trim',[edge(a)+BACK*34+UP*5 for a in seq(15,.015,.161)],7.8,9)
    block('Satin',edge(.306)+BACK*20,(20,44,23),6,(.315,0,0))
    tube('Trim',[edge(a)+BACK*15 for a in seq(19,.085,.51)],6.5,9)
    disc('Trim',edge(0)+BACK*15,BACK,21,30,22,3)
