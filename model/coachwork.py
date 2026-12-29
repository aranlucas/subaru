"""Fifth generation Forester SK body panels, glasshouse, and exterior trim."""
from geometry import *


def belt(x):
    return curve([(510,1063),(790,1083),(1210,1118),(1400,1104),(1590,1100),
                  (2280,1132),(2650,1159),(3090,1192),(3500,1214),(3950,1242),(4230,1213)],x)


def sill(x):
    return curve([(510,324),(1000,292),(1430,283),(3050,299),(3600,313),(4230,388)],x)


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
    y += 13.04*bulge
    # Recessed hand pockets keep the pull grips flush with the outer arch.
    for hx,hz in [(2401,1009),(3392,1063)]:
        y-=10.4*exp(-((x-hx)/96)**4-((z-hz)/48)**2)
    low = ease((x-1300)/420)*ease((3430-x)/455)
    zline = 461 + (x-1500)*.064
    y += low*curve([(-120,0),(-30,5),(-12,6),(0,1),(53,-18),(93,-18),(216,0)],z-zline)
    shoulder = curve([(0,-66),(14,-45),(39,-26),(62,-14),(101,-4),(135,.4),
                      (156,2.4),(182,.8),(218,-2.2),(285,-1),(416,0)],waist)
    y += shoulder
    # The rising crease cuts a bright highlight across the door handles.
    swage=980+86*ease((x-1450)/1710)
    y+=6.2*ease((x-1400)/510)*ease((3660-x)/228)*curve(
        [(-78,0),(-24,-.6),(-4,-.38),(0,.34),(12,.58),(43,0)],z-swage)
    # Fade the crease into the rolled fender.
    y -= 2*ease((waist-117)/33)*ease((202-waist)/48)*bulge
    y += 6*exp(-((sqrt(arch_distance(x)**2+max(0,z-AXLE)**2)-502)/83)**2)
    if x>3950:
        y -= (7+34*ease((z-654)/500))*ease((x-3950)/450)
    return y


def head_sweep(z):
    # Taper the upper lamp tip back over the wheel arch. This surface is
    # shared with the hood shut line and the front fender.
    return 181*ease((z-795)/249)


def side(x,z,sg,d=0):
    sweep=head_sweep(z)*ease((1020-x)/510)
    return V((x+sweep,sg*(side_y(x,z)+d),z))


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
                        (631,62),(655,65),(703,56),(813,54),(951,54),(1000,54),
                        (1014,48),(1035,41),(1093,61),(1146,93),(1217,134)],z)
        # Stamped recess. The horizontal reveal casts an actual shadow
        # on the mounting bosses, with a rolled 3D return at each end.
        surround=curve([(777,265),(792,308),(811,338),(852,368),(904,392),
                        (929,398),(948,394),(985,366),(1018,335),(1041,320)],z)
        # A softened intersection of the three walls rolls the stamped
        # corners into the floor of the pocket.
        side_run=(surround+24-w)/78
        vertical_run=min((z-774)/43,(1034-z)/34)
        corner=.5*(side_run+vertical_run-sqrt((side_run-vertical_run)**2+.23))
        indentation=51*ease(corner)
        dx+=indentation
        # Embossed rib over the load sill and the chamfer under the crest.
        line=706-77*ease((w-460)/166)
        dx+=20*ease((line+16-z)/39)*ease((z-618)/19)*ease((657-w)/77)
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
        y+=curve([(315,8),(449,11),(551,25),(703,23),(865,7),(1016,-4),(1146,-11),(1217,-14)],z)*ease((w-492)/432)
    if w>918:
        x = LENGTH-dx if back else dx
        y = mix(y,side_y(x,z),ease((w-918)/182))
    if not back:
        dx+=head_sweep(z)*ease((w-791)/309)
        y+=ease((w-465)/373)*ease((1100-w)/144)*curve(
            [(289,26),(475,28),(606,34),(729,24),(839,18),(1024,1)],z)
    dx -= d*cos(angle)
    y += d*sin(angle)
    y += (1-end)*min(1,w/700)*(curve([(291,-28),(385,-8),(620,1),(830,0),(1080,-10)],z))
    # Match overall length at the faces of the two bumper covers.
    # The accessory registration bracket attaches outside this envelope.
    dx+=(12.14 if back else 12.92)*ease((775-w)/513)
    if back:
        # Recess the corner of the black valance toward the wheel well.
        roll=ease((w-634)/291)*ease((1100-w)/175)*ease((653-z)/171)
        dx+=18*roll
        y-=6*roll
        pocket=ease((w-671)/73)*ease((1021-w)/102)*ease((513-z)/50)*ease((z-326)/66)
        dx+=6*pocket
        y-=12*pocket
    if not back:
        # The grille, lens carriers and fascia use the same forming stations.
        # Recess the outside of the lamps behind the leading edge of the
        # grille. The small return at the hood keeps the shut-line continuous.
        brow=ease((z-640)/180)
        y+=brow*curve([(0,0),(360,-3),(476,-8),(516,21),(572,-7),(719,6),
                       (786,6),(899,-3),(1000,-9),(1100,0)],w)
        dx+=brow*curve([(0,0),(314,-14),(461,-46),(525,-10),(632,14),
                        (763,53),(831,54),(979,24),(1100,0)],w)
        pocket=ease((w-650)/153)*ease((979-w)/156)*ease((680-z)/116)*ease((z-306)/98)
        dx+=25*pocket
        y+=6*pocket
        # Taper the upper frame and lift the sill underneath the projector.
        lift=curve([(0,-16),(390,-16),(458,-9),(528,19),(641,19),(740,23),
                    (993,38),(1085,33),(1100,0)],w)
        foot=curve([(0,17),(344,16),(462,5),(526,14),(602,18),(694,27),
                    (777,29),(874,24),(965,18),(1100,0)],w)
        cutoff=curve([(0,656),(426,683),(559,817),(864,822),(950,834),(1100,946)],w)
        if z>551:
            z+=mix(foot,lift,ease((z-cutoff)/(138 if w>487 else 320)))*ease((z-551)/100)
        else:
            z+=16*ease((510-z)/185)*ease((1100-w)/195)
    return V((LENGTH-dx if back else dx,sg*y,z))


def nose_top(w):
    return curve([(0,1021),(291,1022),(422,1019),(517,1007),(643,1013),(825,1027),(974,1044),(1068,1050),(1100,belt(510))],abs(w))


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
    xe = 1256+144*a**2.45
    x = mix(start.x,xe,t)
    y = mix(start.y,side_y(1400,belt(1400))*a,t)
    y += (side_y(x,belt(x))-mix(side_y(510,belt(510)),side_y(1400,belt(1400)),t))*a**7
    ze = 1163-59*a**2.9
    z = mix(start.z,ze,t) + 29*sin(t*pi)
    # Side shutline follows the swept fender at constant design stations.
    edgeX=mix(510,1400,t)
    edgeZ=belt(edgeX)
    edgeSweep=head_sweep(edgeZ)*ease((1020-edgeX)/510)
    x+=(edgeSweep-head_sweep(belt(510))*(1-t))*a**8
    y+=(side_y(edgeX,edgeZ)-side_y(mix(start.x,xe,t),belt(mix(start.x,xe,t))))*a**8
    z += (edgeZ-mix(belt(510),belt(1400),t)-29*sin(t*pi))*a**7
    line = a-.033*t
    z += (curve([(0,0),(.29,0),(.334,1),(.354,6),(.394,8),(.457,-1),
                 (.533,-15),(.56,-14),(.59,-8),(.69,0),(.8,3),(.9,0),(1,0)],line)
          * (1-a**14)*sin(t*pi)**.6)
    # Two long folded channels catch the edge of the studio close to
    # the grille and taper into the cowl rather than ending at the seam.
    channel=a-.168*t
    z+=curve([(0,0),(.264,-1),(.297,0),(.314,7.4),(.326,9.2),(.353,2.3),
              (.47,-2),(.509,-9),(.52,-5),(.528,1.4),(.55,.3),(1,0)],channel)*sin(pi*t)**.71*(1-a**7)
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
        tube('Gap',[hood(sg,t) for t in seq(68)],spec.HOOD_FENDER/2)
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
        joint = V(motion.pivot('Bonnet')) + RIGHT*(sg*spec.HOOD_BRACKET[1])
        base = underside(sg*.907,.953)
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
        q = V(motion.pivot('Bonnet')) + RIGHT*sg*spec.HOOD_BRACKET[1]
        mount=V(spec.handed(spec.HOOD_BRACKET,sg))
        cylinder('Steel',q,mount,12,12)
        block('Steel',mount-UP*4,(83,47,8),3)
        bolt(mount,UP,8)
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
    base=curve([(0,318),(493,322),(700,336),(932,385),(1100,392),(1248,365)],abs(w))
    gap=abs(w-536)
    return base + curve([(0,102),(41,90),(65,64),(77,21),(88,0)],gap)


# Cut lines on the wrapped nose. Use one continuous set of samples for
# the bumper aperture, light bucket, gasket and polycarbonate cover.
def lamp_edge(w,upper):
    if upper:
        return curve([(500,903),(505,912),(532,921),(567,943),(617,952),
                      (798,990),(933,1011),(1062,1032),(1081,1036),(1090,1032)],w)
    return curve([(500,903),(515,901),(530,893),(542,851),(554,807),
                  (569,802),(671,805),(696,792),(733,789),(856,799),
                  (923,826),(981,866),(1058,961),(1083,1013),(1090,1032)],w)


LAMP_WS = [500,502,505,509,515,521,529,534,540,545,550,554,557,565]+seq(68,570,1060)+[1068,1074,1081,1086,1088,1090]


# Coordinates on the developed (unwrapped) fascia. The same cut is used by
# the painted edge, the return, and the adjacent steel fender. Beyond station
# 1100 the wrap is tangent to the side at x=510 or x=4230 respectively.
def front_joint(w):
    return curve([(979,864),(1059,806),(1100,776),(1160,711),(1214,645),(1260,586)],w)


def rear_joint(w):
    return curve([(840,952),(914,956),(950,969),(979,976),(1005,965),
                  (1052,910),(1097,866),(1128,854),(1173,844),(1306,806),
                  (1407,784),(1459,754),(1500,717)],w)


def grille_lip(w):
    return curve([(0,645),(318,653),(348,657),(371,665),(383,676),
                  (400,710),(439,803),(477,896),(500,903)],abs(w))


def grille_hood(w):
    return curve([(0,996),(384,990),(419,988),(437,982),(453,967),
                  (466,945),(477,920),(478,897),(500,903)],abs(w))


def front_face(band,hem):
    section('Front bumper','body',(-785,0,0),'frontBumper')
    bottom=lambda w:bumper_base(w,False)
    # The intake really is open. Its black inset, vanes and centre bridge
    # are removable and reveal the cooling package behind them.
    def aperture(stations,low,high,edge_bottom,edge_top):
        lower=band(stations,low,edge_bottom,10)
        upper=band(stations,edge_top,high,33)
        for edge in [lower[-1],upper[0]]:
            hem(edge,BACK*51,'Liner')
        for end in (0,-1):
            hem([lower[-1][end],upper[0][end]],BACK*51,'Liner')
        return lower[0],upper[-1]
    w_core=seq(116,-390,390)
    foot,rim=aperture(w_core,bottom,grille_lip,lambda w:359,lambda w:447)
    hem(foot,BACK*100,'Liner')
    hem(rim,BACK*40-UP*8,'Satin')
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Front bumper')
        shoulder=band(seq(34,390*sg,500*sg),bottom,grille_lip,66)
        hem(shoulder[0],BACK*100,'Liner')
        hem(shoulder[-1],BACK*39-RIGHT*sg*13,'Satin')
        def edge(w):
            return lamp_edge(w,False) if w<=979 else front_joint(w)
        def stations(start,end):
            return [sg*w for w in [start]+[s for s in LAMP_WS if start<s<end]+[end]]
        for start,end in [(500,728),(728,876),(876,1100)]:
            ws=stations(start,end)
            if start==728:
                foot,rim=aperture(ws,bottom,edge,lambda w:471,lambda w:562)
            else:
                low=band(ws,bottom,edge,64)
                foot,rim=low[0],low[-1]
            hem(foot,BACK*82-RIGHT*sg*42,'Liner')
            hem(rim,BACK*26-RIGHT*sg*22,'Handle')
        # Retainer slots and clips sit in the ledge below the lamp.
        for w in [562,660,755,865,966]:
            p=fascia(w*sg,edge(w),-9)+BACK*10-UP*3
            block('Satin',p,(22,26,6),2)
            disc('Liner',p+UP*3,UP,4.8,4,12)
        for w in [83,209,328]:
            p=fascia(w*sg,grille_lip(w),-22)-UP*6
            block('Trim',p,(25,36,5),2)
            block('Gap',p+UP*2.6,(9,22,2),.9)
        tube('Gap',[fascia(w*sg,front_joint(w),1) for w in seq(32,979,1100)],1.72,7)
        tube('Gap',[fascia(w*sg,grille_lip(w),1) for w in seq(8,477,500)],2,7)
        # The leading edge above each headlight opens with the hood. The
        # pointed corner extending behind each lamp stays on the fender.
        section('Bonnet')
        brow=band(stations(500,1090),lambda w:lamp_edge(w,True),nose_top,7)
        hem(brow[0],BACK*22-RIGHT*sg*13,'Handle')
        tube('Gap',brow[0],spec.HOOD_LAMP/2,7)
        section('Fender '+hand,'body',(0,sg*326,155))
        tip=band(stations(979,1090),front_joint,lambda w:max(front_joint(w),lamp_edge(w,False)),25)
        end=band(seq(4,1090*sg,1100*sg),front_joint,nose_top,25)
        hem(tip[-1],BACK*14-RIGHT*sg*33,'Trim')
        hem(end[-1],-RIGHT*sg*44,'Handle')
    section('Bonnet')
    caps=[0,71,143,222,294,351,384,403,419,432,440,448,456,462,467,471,474,476,477,478,480,485,490,495,500]
    brow=band([-w for w in caps[:0:-1]]+caps,grille_hood,nose_top,10)
    hem(brow[0],BACK*33+UP*2,'Handle')
    tube('Gap',brow[0],spec.HOOD_BUMPER/2,7)


def rear_corners(sg,hand,upper,strip_patch,hem):
    # Above the step plate the cover continues up beside the entire hatch
    # opening. Evaluate the common edge in (station, height) coordinates.
    # This avoids a straight horizontal cut through both painted corners.
    def seam(u):
        z=902
        for i in range(5):
            z=rear_joint(mix(gate_half(z),1100,u))
        return z
    us=seq(61)
    heights=[seam(u) for u in us]
    def panel(levels):
        return strip_patch([[upper(u,mix(a,b,t),False)
                    for u,(a,b) in zip(us,levels)] for t in seq(49)],True)
    section('Rear bumper')
    lower=panel([(631,z) for z in heights])
    inner=[row[0] for row in lower]
    hem(inner,-BACK*85,'Handle')
    def return_rim(depth):
        return [fascia(w,z,-depth,True) for w,z in [upper(u,z,False) for u,z in zip(us,heights)]]
    grid('Handle',[lower[-1],return_rim(28)])
    tube('Gap',return_rim(-1),1.15,7)
    for p in return_rim(19)[5::15]:
        block('Satin',p-UP*3,(18,18,6),1.7)
        disc('Trim',p,UP,4,6,12)
    section('Quarter '+hand,'body',(220,sg*325,165))
    high=panel([(z,1199) for z in heights])
    inner += [row[0] for row in high[1:]]
    hem([row[0] for row in high],-BACK*112,'Handle')
    tube('Rubber',[q-BACK*76+RIGHT*sg*8 for q in inner],10)


def cover_side(sg,back):
    # Find the exact intersection of the separation line and the wheel
    # opening instead of extending a seam underneath an unrelated panel.
    edge=4230 if back else 510
    direction=-1 if back else 1
    joint=rear_joint if back else front_joint
    distance=lambda x:1100+direction*(x-edge)
    cut=lambda x:joint(distance(x))
    a,b=0,410 if back else 152
    for i in range(23):
        d=(a+b)*.5
        x=edge+direction*d
        if cut(x)>bottom_line(x):a=d
        else:b=d
    stop=edge+direction*a
    xs=seq(40 if back else 16,edge,stop)
    for off in [-.02,0,.25,.7,2,5,10,25,55]:
        x=(REAR+443-off) if back else FRONT-443+off
        if min(edge,stop)<x<max(edge,stop):xs.append(x)
    xs=sorted(xs)
    section('Rear bumper' if back else 'Front bumper')
    rows=outer_skin(xs,sg,hi=cut,divs=41)
    for row in [rows[0],rows[-1]]:
        grid('Handle',[row,[v-RIGHT*sg*32 for v in row]])
    tube('Gap',[p+RIGHT*sg for p in rows[-1]],1.15 if back else 1.55,7)
    for p in rows[-1][3::8]:
        block('Satin',p-RIGHT*sg*20-UP*3,(21,23,5),1.3)
        disc('Rubber',p-RIGHT*sg*20,UP,4.6,3,14)
    def lower(x):
        return max(cut(x),bottom_line(x)) if direction*(x-stop)<0 else bottom_line(x)
    return lower,stop



def fascia_panels():
    def strip_patch(coords,back=False):
        rows = [[fascia(w,z,0,back) for w,z in row] for row in coords]
        normals = [fascia_norm(w,z,back) for row in coords for w,z in row]
        grid('Crystal White Pearl',rows,outside=BACK if back else -BACK,normals=normals)
        return rows
    def hem(line,movement,mat='Trim'):
        grid(mat,[line,[p+movement for p in line]])
    def band(ws,low,high,count):
        rows=strip_patch([[(w,mix(low(abs(w)),high(abs(w)),v)) for w in ws] for v in seq(count)])
        return rows
    front_face(band,hem)
    section('Rear bumper','body',(785,0,0),'rearBumper')
    rows = strip_patch([[(w,mix(bumper_base(w,True),631,t)) for w in seq(252,-1100,1100)]
                       for t in seq(22)],True)
    # The return folds inward around the corner. A constant X extrusion
    # would leave a thin shelf sticking out into the wheel opening.
    for edge,depth,mat in [(rows[0],177,'Liner'),(rows[-1],138,'Satin')]:
        inner=[]
        for p,w in zip(edge,seq(252,-1100,1100)):
            t=ease((abs(w)-678)/389)
            inner.append(p-BACK*depth*(1-t)-RIGHT*(1 if w>0 else -1)*t*76)
        grid(mat,[edge,inner])
    # Only the center panel belongs to the moving liftgate. The rocker,
    # jambs and quarters stay with the body, including the outer lamps.
    for sg,hand in [(-1,'L'),(1,'R')]:
        def upper(u,z,move):
            edge = gate_half(z)
            w = sg*(u*edge if move else mix(edge,1100,u))
            return w,z+ease((z-1030)/169)*(tail_top(w)-1199)
        levels = [631,633,636,641,647]+seq(26,653,768)[:-1]+seq(61,768,1076)[:-1]+seq(15,1076,1199)
        rear_corners(sg,hand,upper,strip_patch,hem)
        section('Liftgate','body',(636,0,409))
        rows = strip_patch([[upper(u,z,True) for u in seq(86)] for z in levels],True)
        edge = [row[-1] for row in rows]
        for line in [edge,rows[0],rows[-1]]:
            tube('Gap',line,(spec.HATCH_SILL if line is rows[0] else spec.HATCH_SIDE)/2)
            hem(line,-BACK*64,'Crystal White Pearl')
        grid('Satin',[[q-BACK*65 for q in row] for row in rows],outside=-BACK)
        tube('Trim',[q-BACK*68 for q in edge],9.5)
        block('Trim',(4448,sg*300,901),(45,558,412),22,rot=(0,-.08,0))
        block('Gloss',(4481,sg*410,695),(36,144,45),14)
        cylinder('Aluminum',(4501,sg*9,627),(4467,sg*9,627),5,8)
    # The liftgate striker and cargo threshold remain on the body.
    section('Underbody')
    block('Liner',(4310,0,529),(229,1320,188),43)
    block('Satin',(4420,0,670),(155,1220,66),15)
    block('Steel',(4420,0,705),(67,119,8),3)
    tube('Machined',[(4420,-24,705),(4420,-24,728),(4420,24,728),(4420,24,705)],5,8)

def bottom_line(x):
    dx = arch_distance(x)
    return max(sill(x),arch_height(dx,443)+(25 if x<2300 else 53)*ease((443-dx)/254)) if dx<=443 else sill(x)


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


def fuel_aperture(lo,stop):
    # Passenger side filler neck with an inset bay, tether, cap, and latch.
    cx,cz=3904,983
    def dz(x):
        return sqrt(max(.01,93**2-(x-cx)**2))
    left,right = cx-93,cx+93
    xs=sorted(set(seq(32,left,right)+[left+k for k in [.3,1,3,6,9]]+[right-k for k in [.3,1,3,6,9]]))
    outer_skin(seq(18,3538,left),1)
    outer_skin(sorted(seq(39,right,4230)+([stop] if stop>right else [])),1,lo=lo)
    outer_skin(sorted(xs+([stop] if stop<right else [])),1,lo=lo,hi=lambda x:cz-dz(x),divs=19)
    outer_skin(xs,1,lo=lambda x:cz+dz(x),divs=19)
    pairs = [(x,cz-dz(x)) for x in xs]+[(x,cz+dz(x)) for x in xs[::-1]]
    rim = [side(x,z,1) for x,z in pairs]
    c = side(cx,cz,1)
    pocket = [V((p.x,807,p.z)) for p in rim]
    grid('Handle',[rim,pocket],True)
    tube('Gap',rim,1.27,8,True)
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
    pipe('Steel',[(cx-86,864,cz),(cx-75,837,cz),(cx-53,850,cz),(cx-53,881,cz)],9)


def side_panels(sg,hand):
    for name,x0,x1,move in [
        ('Fender',510,1433,(0,sg*326,155)),
        ('Front door',1433,2564,(-40,sg*671,192)),
        ('Rear door',2564,3538,(25,sg*671,192)),
        ('Quarter',3538,4230,(220,sg*325,165))]:
        label = name+' '+hand
        door = 'door' in name
        section(label,'body',move)
        xs = seq(int((x1-x0)/13),x0,x1)
        for axle in [FRONT,REAR]:
            for k in [-1,1]:
                xs.extend(axle+k*(443-d) for d in [-.02,0,.25,.7,2,5,10,25,55] if x0<axle+k*(443-d)<x1)
        xs = sorted(set(xs))
        lo,stop=bottom_line,None
        if not door:
            lo,stop=cover_side(sg,name=='Quarter')
            xs=sorted(set(xs+[stop]))
            section(label)
        if name=='Quarter' and sg>0:
            fuel_aperture(lo,stop)
            section(label)
            rows = [[side(x,mix(lo(x),belt(x),t),sg) for x in xs] for t in seq(50)]
        else:
            rows = outer_skin(xs,sg,lo=lo)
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
            x = x1-(163 if name=='Front door' else 146)
            z = belt(x)-(128 if name=='Front door' else 144)
            pos = side(x,z,sg,2)
            oval('Handle',pos,(73,5,42),38,12,rot=(0,-.04,0))
            oval('Satin',pos-UP*11+RIGHT*sg,(55,4.5,26),36,11)
            path = [(x+dx,sg*(side_y(x+dx,z)+dy),z+dx*.051) for dx,dy in
                    [(-97,-3),(-90,7),(-73,11),(-20,14),(42,14),(74,10),(94,7),(95,-2)]]
            tube('Crystal White Pearl',spline(path,5),13.6,14)
            tube('Handle',spline([V(p)+V((0,sg*8,-6)) for p in path[1:-1]],5),3.7)
            for d in [-1,1]:
                tube('Gap',[side(x+55,z+dz+3,sg,dz*d*.23+22.6) for dz in [-7,0,8]],1.1,5)
            block('Gap',side(x-61,z-2,sg,24),(9,3,4),1)
            if hand=='L' and name=='Front door':
                disc('Steel',side(x+72,z+3,sg,19),RIGHT,7,4,16)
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
            seam=spec.FENDER_DOOR if name=='Front door' else spec.DOOR_PAIR
            tube('Gap',[row[0] for row in rows],seam/2,8)
    section('Skirt '+hand,'body',(0,sg*325,-135))
    def rocker(x,t):
        z0 = sill(x)
        z1 = 395 + (x-1400)*.030 + 32*ease((x-1530)/127) - 32*ease((x-2785)/166)
        dy = curve([(0,-55),(.09,6),(.2,25),(.55,28),(.72,17),(.8,9),(.98,9),(1,0)],t)
        return side(x,mix(z0-7,z1,t),sg,dy)
    for a,b in [(1384,2564),(2564,3216)]:
        section(('Front' if a<1500 else 'Rear')+' door '+hand)
        patch('Trim',rocker,seq(53,a,b),[0,.06,.09,.2,.47,.55,.68,.76,.82,.94,.99,1],RIGHT*sg)
        patch('Satin',lambda x,t:rocker(x,t)+RIGHT*sg*2,seq(37,max(1596,a),min(b,3050)),seq(3,.22,.48),RIGHT*sg)
        tube('Gap',[rocker(x,.988) for x in seq(37,a,b)],2)
    tube('Gap',[rocker(2564,t) for t in seq(14)],2.65)
    for ax,where in [(FRONT,'F'),(REAR,'R')]:
        def arch(r,d=0,portion=0):
            arr = []
            join = math_acos_signed((3538-ax)/r)
            start, stop = (pi,join) if portion==-1 else ((join,0) if portion==1 else (pi,0))
            for a in seq({-1:31,1:43,0:74}[portion],start,stop):
                x = ax + r*pow(abs(cos(a)),2/2.32)*(1 if cos(a)>0 else -1)
                z = AXLE + r*pow(max(0,sin(a)),2/2.32)
                z+=(25 if ax==FRONT else 53)*ease((r-abs(x-ax))/254)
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
        for x in [FRONT,REAR]:
            block('Satin',(x,sg*394,278),(142,302,102),27)
        # Subframe bushings and pressed rails share the body datums used
        # by the engine cradle and both upper suspension mounts.
        mid,front,rear=[V(spec.handed(spec.CROSS[k],sg)) for k in (79,90,91)]
        block('Steel',mid+UP*14,(116,98,28),7)
        bolt(mid,-UP,10)
        beam=[front,front+V((66,-113*sg,-41)),V((3635,sg*389,349)),
              rear+V((-82,-36*sg,-79)),rear]
        pipe('Gunmetal',beam,41,16)
        for base in (front,rear):
            disc('Steel',base-UP*26,UP,48,65,28,8)
            disc('Rubber',base-UP*27,UP,32,76,28,5)
            bolt(base-UP*66,-UP,13)
        top=V(spec.tower(False,sg))
        block('Gunmetal',top+UP*5,(207,119,23),11)
        for point in spec.TOWER_BOLTS[1]:
            bolt(V(spec.handed(point,sg))+UP*17,UP,9)
    for i in (79,90,91):
        x,y,z=spec.CROSS[i]
        h=23 if i==79 else 37
        block('Gunmetal',(x,0,z+h*.25),(89,2*y,2*h),h*.81)



def glass_y(x,z):
    # Tumblehome and the higher beltline at the back of the DLO.
    t = clamp((z-belt(x))/(1644-belt(x)))
    y = side_y(x,belt(x))
    # A smooth shoulder line avoids copying the fender bulges onto the glass.
    belt_radius=mix(y,810-14*ease((x-3465)/775),ease(t/.47))
    station=ease((x-3370)/547)
    return (mix(belt_radius,609,t) + 10*sin(t*pi) - 28*t**4 -
            (20*t+19*sin(t*pi))*station)


def wind(u,t):
    a = abs(u)
    bottom = bonnet(u,1)
    z = mix(bottom.z,1632-21*a*a-17*a**6,t) + 19*sin(t*pi)+262*t**7*(1-t)
    x = mix(bottom.x,1947+45*a**2.35,t) - (9+18*(1-a*a))*sin(t*pi)
    edgez = mix(1104,1594,t) + 19*sin(t*pi)+262*t**7*(1-t)
    edgex = mix(1400,1992,t) - 9*sin(t*pi)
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
    z = mix(start.z,1616-22*b*b,t)+6*sin(t*pi)+174*t**8*(1-t)
    y = mix(start.y,520*b,t)+6*b*sin(t*pi)
    x = mix(start.x,4142-52*b*b,t)+16*sin(t*pi)
    if a>.85:
        v=clamp((a-.85)/.15)
        outer=fascia(mix(722,1100,v),tail_top(mix(722,1100,v)),0,True)
        edge_x=mix(4230,4036,t)+22*sin(pi*t)
        edge_z=mix(1213,1543,t)+7*sin(t*pi)+123*t**8*(1-t)
        yt=glass_y(4036,1543)
        x=mix(outer.x,mix(4090,4036,v),t)+mix(16,22,v)*sin(t*pi)
        z=mix(outer.z,1594-29*v-22*v*v,t)+mix(6,7,v)*sin(t*pi)+mix(174,123,v)*t**8*(1-t)
        y=mix(outer.y,mix(520,yt,1-(1-v)**1.55),t)
        y+=mix(6*sin(t*pi),glass_y(edge_x,edge_z)-mix(glass_y(4230,1213),yt,t),v)
    return V((x,h*y,z))


def roof(u,t):
    p = mix(wind(u,1),rear_window(u,1),t)
    # Convex cross-bow, rounded cant rails and a slightly falling rear.
    arch=pow(max(0,sin(t*pi)),.82)
    p.z+=(54+17*u*u-8*abs(u)**7)*arch
    edge=mix(wind(1,1),rear_window(1,1),t)
    edge.z+=63*arch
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
        return [V((x+152+w*1.21*u,h*v,z-6*ease((z-1635)/75))) for u,v in circle(1,40)]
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
            return p + UP*(-8+lift*61.75)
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
        def edge(t):
            return .919+.009*ease((t-.23)/.63) - .058*(1-ease(t/.103)) - .056*ease((t-.837)/.161)
        def pane(u,t):
            return wind(sg*mix(edge(t),1,u),t)+V((-1.35,0,1.48))
        patch('Blackout',lambda u,t:wind(sg*mix(edge(t)-.053,edge(t)+.001,u),t)+V((-1,0,1)),5,55,(-1,0,1))
        section('Pillars '+('L' if sg<0 else 'R'),'body',(0,sg*391,373))
        patch('Crystal White Pearl',pane,8,55,(-1,0,1))
        section('Windshield')
        tube('Rubber',[wind(sg,t) for t in seq(50)],3.2)
        tube('Headliner',[wind(sg,t)+V((35,-sg*22,-23)) for t in seq(40)],34,10)
    for t0,t1 in [(0,.039),(.881,1)]:
        patch('Blackout',lambda u,t:wind(u*(edge(t)-.013),t)+V((-1,0,1)),
              seq(60,-1,1),seq(9,t0,t1),(-1,0,1))
    # Painted windscreen header rolls into the roof and meets the A pillars.
    def header(u,t):
        return wind(u*(edge(t)+.002),t) + V((-1.64,0,1.91))
    tube('Rubber',[header(u,.939) for u in seq(68,-1,1)],2.1,8)
    section('Roof panel')
    patch('Crystal White Pearl',header,seq(76,-1,1),seq(11,.941,1),(-1,0,1))
    # EyeSight camera frit, rearview mirror mount.
    patch('Gloss',lambda u,t:wind(u,t)+V((1,0,-1)),seq(22,-.132,.132),seq(7,.821,1),(-1,0,1))
    section('Liftgate')
    patch('Rear tint',rear_window,seq(96,-.85,.85),seq(38,0,.870),(1,0,1))
    inset = V((-1.65,0,-1.55))
    # Bonded ceramic edge is below the glass. Its rounded corners blend
    # into the upper shade strip and the broad, curved lower surround.
    for sg in [-1,1]:
        def margin(t):
            return .764-.102*(1-ease(t/.182))-.087*ease((t-.698)/.121)
        patch('Blackout',lambda u,t:rear_window(sg*mix(margin(t),.85,u),t)+BACK*1.9,9,seq(52,0,.871),BACK)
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
        patch('Blackout',lambda u,t:rear_window(u,t)+BACK*1.4,seq(84,-.85,.85),seq(7,t0,t1),BACK)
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
        p=V(spec.handed(spec.STAY_EYE,sg))
        block('Handle',p+BACK*23,(57,41,51),7)
        disc('Cast',p,RIGHT,11,42,12)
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
    root = V((1674,sg*850,1064))
    a = [(x,sg*y,z) for x,y,z in [(1665,839,1059),(1672,871,1061),(1681,893,1075),(1690,908,1114)]]
    tube('Satin',spline(a,5),28,12)
    block('Trim',(1698,sg*904,1110),(98,72,42),20,(0,0,sg*.25))
    disc('Gloss',(1697,sg*906,1119),UP,37,9,24,3)
    c=V((1749,sg*920.10,1184))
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
        return curve([(1400,0),(1655,34),(2190,64),(2564,98),(3538,-102),(3810,-26),(4036,0)],x)
    def sel(x,t):
        return x+shift(x)*t
    def surface(x,v,d=0):
        k=sel(x,v)
        return side_glass(k,mix(belt(k),topline(k),v),sg,d)
    def upper(x):
        z = curve([(1486,1117),(1510,1158),(1739,1342),(1944,1471),(2066,1538),
                   (2270,1585),(2577,1601),(2929,1614),(3469,1602),(3710,1582),(3826,1552),
                   (3917,1483),(4007,1413),(4029,1389),(4034,1374),(4036,1361)],x)
        return min(topline(x)-27,z)
    def lower(x):
        return belt(x)+9+curve([(1486,2),(1550,0),(3370,0),(3510,2),(3710,18),
                                (3954,78),(4012,95),(4033,108),(4036,113)],x)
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
    for x0,x1,label in [(1486,2564,'Front door '),(2564,3538,'Rear door '),(3538,4036,'Quarter ')]:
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
            end=x+({2564:53,3538:34}.get(x,10)*w)
            patch('Blackout',lambda a,v:sash(a,v,6),seq(5,x,end),21,RIGHT*sg)
            patch('Satin',lambda a,v:sash(a,v,-29),seq(3,x,end),14,-RIGHT*sg)
            tube('Rubber',[sash(end,t,2) for t in seq(21)],5.4)
            start=[sash(x,t,9) for t in seq(21)]
            tube('Gap',start,spec.PILLAR_COVERS/2 if x==2564 else 2.1,7)
            grid('Satin',[start,[p-RIGHT*sg*39 for p in start]])
        if label=='Front door ':
            patch('Side tint',lambda x,v:sash(x,v,-3),seq(19,1491,1662),18,RIGHT*sg)
            tube('Gloss',[sash(1661,v,1) for v in seq(17)],10)
            x0=1611
        if label!='Quarter ':
            section(label.split()[0]+' window '+hand,'body',(0,sg*660,315))
        a,b=x0+(32 if x0==3538 else 51),x1-({4036:3,3538:32}.get(x1,51))
        patch('Side tint' if label.startswith('Front') else 'Rear tint',
              lambda x,v:sash(x,v,-3),seq(34,a,b),25,RIGHT*sg)
        tube('Dark Glass',[sash(x,1,-3) for x in seq(34,a,b)],2.1,6)
    section('Front door '+hand)
    patch('Crystal White Pearl',lambda x,t:surface(x,t),seq(8,1433,1486),seq(3,0,.05),RIGHT*sg)
    tube('Gap',[side(x,belt(x),sg) for x in seq(7,1433,1486)],2.6)
    section('Pillars '+hand)
    # Pillars run down to the rocker, with inner seals, hinge plates and strikers.
    for x,dx,w in [(1445,40,96),(2564,124,79),(3538,39,59)]:
        pts = [V((x,sg*712,405)),V((x,sg*707,800)),V((x,sg*699,belt(x)))]
        pts += [surface(x,t,-80) for t in seq(14,.06,1)]
        if x==1445:
            pts = [q+BACK*17*ease((q.z-900)/162) for q in pts]
        grid('Trim',[[p+V((a,b*sg,0)) for a,b in rounded([(-w/2,-35),(w/2,-35),(w/2,35),(-w/2,35)],13,3)]
                     for p in pts],True)
        tube('Rubber',[q+RIGHT*sg*36 for q in pts],10)
        for u in [-1,1]:
            # Keep the leading door seal inside the screen surround at the cowl.
            inset = 24 if x==1445 and u<0 else 0
            tube('Rubber',[q+V((u*w/2+inset,sg*26,0)) for q in pts],9)
        if x!=3538:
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
    for u,v,t in [(-.816,-.055,.009),(-.05,.818,.011)]:
        def blade(a):
            return wind(mix(u,v,a),t-.012*sin(a*pi)+.011*a)+V((-5,0,3))
        tube('Rubber',[blade(a) for a in seq(24)],8.3)
        tube('Satin',[blade(a)+UP*7 for a in seq(24)],4.8)
        pipe('Satin',[wind(v-.064,.01),wind(v-.18,.051)-BACK*10,blade(.5)+UP*9],6.4)
        block('Trim',blade(.5),(22,89,25),7)
    section('Rear wiper','filters',(583,0,304),'rearWiper')
    # Park position is inclined toward the right, in the lower viewing area.
    def edge(a):
        base=rear_window(a,0).z
        return rear_window(a,(1169+286*a-base)/(rear_window(a,1).z-base))
    tube('Rubber',[edge(a)+BACK*7 for a in seq(36,.083,.509)],6.1,9)
    pipe('Satin',[edge(0)+BACK*23,edge(.11)+BACK*31,edge(.26)+BACK*24,edge(.315)+BACK*12],12.5)
    tube('Trim',[edge(a)+BACK*34+UP*5 for a in seq(15,.015,.161)],7.8,9)
    block('Satin',edge(.306)+BACK*20,(20,44,23),6,(.315,0,0))
    tube('Trim',[edge(a)+BACK*15 for a in seq(19,.085,.51)],6.5,9)
    disc('Trim',edge(0)+BACK*15,BACK,21,30,22,3)
