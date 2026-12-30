"""Fifth generation Forester SK body panels, glasshouse, and exterior trim."""
from geometry import *
from profiles import Cubic, openings, front_run, front_span, rear_run, rear_span
from functools import lru_cache
from math import hypot


def belt(x):
    return curve([(510,1063),(790,1083),(1210,1118),(1400,1104),(1590,1100),
                  (2280,1132),(2650,1159),(3090,1192),(3500,1214),(3950,1242),(4230,1213)],x)


def sill(x):
    return curve([(510,324),(1000,292),(1430,301),(3050,310),(3600,313),(4230,388)],x)


# Continuous sections keep a long reflected line straight across independent
# panels. The shoulder turns inward progressively as it meets the belt seal.
body_section = Cubic([(250,829),(406,860),(620,878),(796,879),(975,875),
                      (1115,868),(1250,859)])
shoulder_section = Cubic([(-40,-65),(0,-64),(30,-28),(73,-6),(134,0),
                          (216,-1.1),(362,0),(650,0)],0,0)
# A pressed crease rises along the lower doors. Its upper face falls away
# quickly, then recovers over the broad flat panel below the handles.
rocker_section = Cubic([(-184,0),(-97,.2),(-44,2.2),(-14,5.6),(-3,6.2),(8,4.4),
                        (24,-2.6),(46,-9.6),(72,-12.6),(112,-11),(180,-5.2),(280,-.8),(390,0)],0,0)
door_fold = Cubic([(-170,0),(-69,0),(-21,2.1),(-5,3.7),(8,3.4),(45,-.9),
                   (133,-1.4),(206,0),(316,0)],0,0)
GRIPS = ((2380,1008),(3362,1059))


fender_z=Cubic([(510,1048.6),(590,1055),(670,1059.5),(750,1062.8),(830,1066.1),
                (910,1070.3),(980,1075.2),(1080,1086),(1160,1102.5),(1230,belt(1230))],
               .099,(belt(1231)-belt(1229))/2)

fender_flare=Cubic([(510,18.4),(550,17.1),(590,15.8),(630,14.8),(670,13.9),
                    (750,12.4),(830,11.4),(910,10.1),(1000,9.1),(1080,7.3),
                    (1180,2.4),(1250,0)],-.033,0)

# Inset the upper lamp pocket and crown together so the adjoining
# panels continue to share the same seam and normal at the wheel.
pocket_inset=Cubic([(510,32.4),(615,32.5),(745,31.2),(885,26.2),
                    (990,18.2),(1090,13),(1210,0)],0,0)

# Near the lamp, tuck the crown progressively into the sweep. The offsets
# are measured down from the moving hood seam, which remains fixed.
fender_tuck=Cubic([(0,0),(11,1.8),(20,.8),(30,-2.6),(45,-6.4),
                   (60,-7.5),(90,-5.2),(120,-2.3),(145,-.6),(180,0)],.2,0)


def fender_edge(x):
    return belt(x) if x>=1230 else fender_z(x)


def pocket_taper(z):
    # Retain width on the wall below the lamps, then roll into
    # the upper lens corner and the fender shut line.
    return mix(ease((z-812)/226),ease((z-973)/68),.68)


def side_y(x,z):
    waist = belt(x)-z
    axle = FRONT if x<2300 else REAR
    dx = x-axle
    flare = exp(-(dx/505)**2)
    y = body_section(z) + shoulder_section(waist)
    y += flare*(12.9+1.1*ease((z-427)/308))
    if 480<x<1250 and z>813:
        depth=fender_edge(x)-z
        y+=(shoulder_section(depth)-shoulder_section(waist)
            +fender_flare(x)*ease((z-882)/159))*ease((x-480)/30)*ease((z-813)/107)
        if x<696:
            y+=fender_tuck(depth)*((696-x)/186)**3*ease((x-480)/30)
        # Match the closing slope of the painted cowl. Run the small
        # relief out above the swage with zero slope and curvature.
        if 0<depth<42:
            turn=.022+.052*ease((1025-x)/154)
            y-=depth*(turn+.029*depth)*(1-depth/42)**3*ease((x-580)/258)*ease((1250-x)/173)
    # Broad shoulder drawn over the arch. The crown moves rearward on
    # both axles. The stamping flattens as it runs down the sill.
    radial = hypot(dx-26,max(0,z-355)*(.979 if axle==FRONT else .946))
    y += 4.7*exp(-((radial-484)/94)**2)
    # The lower recess fans out toward the rear wheel while the
    # shoulder line passes immediately below both pull handles.
    run = clamp((x-1480)/1640)
    sweep = 423+55*run+56*run**3
    y += rocker_section((z-sweep)/(1+.38*run))*ease((x-1430)/246)*ease((3210-x)/217)
    y += door_fold(waist-145)*ease((x-935)/854)*ease((3840-x)/596)
    for hx,hz in GRIPS:
        # Roll the finger cup into the surrounding skin with matching
        # curvature at both edges. The feet sit on the flat of the door.
        if abs(x-hx)<83 and abs(z-hz)<68:
            dx=abs(x-hx)/63
            dz=abs(z-hz-(x-hx)*.068)/44
            u=clamp(((dx**2.6+dz**2.6)**(1/2.6)-.15)/1.08)
            y-=22.5*(1-u**3*(10+u*(-15+6*u)))
    y += (12-42*ease((z-705)/470))*ease((x-3990)/284)
    y -= 15*ease((x-4005)/217)*ease((z-760)/157)*ease((1212-z)/128)
    if x<1210 and z>812:
        y-=pocket_inset(x)*pocket_taper(z)
    return y


def head_sweep(z):
    # Taper the upper lamp tip back over the wheel arch. This surface is
    # shared with the hood shut line and the front fender.
    return 196*ease((z-826)/241)+23.7*ease((z-819)/204)


def side(x,z,sg,d=0):
    sweep=head_sweep(z)*ease((1020-x)/510)
    return V((x+sweep,sg*(side_y(x,z)+d),z))


def side_path(points,sg,d=0,step=16):
    return [side(x,z,sg,d) for x,z in densify(points,step)]


def linear(keys,x):
    for (a,p),(b,q) in zip(keys,keys[1:]):
        if x<=b:return mix(p,q,clamp((x-a)/(b-a)))
    return keys[-1][1]


def fold(x,k=.11):
    """A ramp from zero whose corner is rounded over plus or minus k."""
    if abs(x)<k:return (x+k)**2/(4*k)
    return max(0,x)


def fascia(s,z,d=0,back=False):
    """Wrap the bumper skin all the way to its tangent on the fender."""
    w = abs(s)
    sg = -1 if s < 0 else 1
    edge = 4230 if back else 510
    if w>1100:
        return side(edge+(1100-w if back else w-1100),z,sg,d)
    if back:
        dx, y = rear_run(w,z), rear_span(w,z)
        # The step extends just aft of the gate. The shallow return
        # belongs at sill height, below the recess around the plate.
        dx += 47*ease((z-652)/126)*ease((993-w)/232)
        # Stamped recess. The horizontal reveal casts an actual shadow
        # on the mounting bosses, with a rolled 3D return at each end.
        # Flat facets meet at folded edges. The outline is widest just
        # above the plate, while the floor narrows towards the handle.
        surround=linear([(780,326),(794,333),(918,414),(1013,374),(1041,362)],z)
        floor=linear([(780,322),(794,326),(990,304),(1041,300)],z)
        side_run=(surround+4-w)/max(38,surround-floor)
        vertical_run=min((z-782)/40,(1034-z)/34)
        # Round each fold by a few millimetres. A sheet cannot crease. The
        # blend is exactly zero outside, where this skin joins the quarters.
        corner=.5*(side_run+vertical_run-sqrt((side_run-vertical_run)**2+.03))
        dx+=51*(fold(corner) if corner<.5 else 1-fold(1-corner))
        # Embossed rib over the load sill and the chamfer under the crest.
        line=703-74*ease((w-462)/154)
        dx+=18*ease((line+19-z)/39)*ease((z-631)/21)*ease((657-w)/77)
        dx-=5.8*ease((z-1014)/14)*ease((1128-z)/22)*ease((825-w)/105)
    else:
        # Taper the upper frame and lift the sill underneath the projector.
        lift=curve([(0,-16),(390,-16),(458,-12),(528,6),(641,10),(758,9),
                    (862,11),(976,17),(1071,11),(1100,0)],w)
        foot=curve([(0,17),(344,16),(462,5),(526,9),(602,13),(694,27),
                    (777,29),(874,27),(965,18),(1100,0)],w)
        cutoff=curve([(0,656),(426,683),(559,817),(864,822),(950,834),(1100,946)],w)
        if z>551:
            z+=mix(foot,lift,ease((z-cutoff)/(320-182*ease((w-395)/177))))*ease((z-551)/100)
        else:
            z+=12*ease((548-z)/218)*ease((1100-w)/174)
        dx, y = front_run(w,z), front_span(w,z)
        # The light housing wraps farther back than the fog-light bezel.
        dx += head_sweep(z)*ease((w-858)/242)
        y -= pocket_inset(510)*pocket_taper(z)*ease((w-810)/244)
        lip = z-(646+56*ease((w-626)/322))
        # Slight ledge over the lower opening, feathered into the broad
        # corner instead of carrying a constant section into the arch.
        shoulder=ease((w-547)/98)*ease((1056-w)/182)
        dx -= 11.1*exp(-((lip-1)/14)**2)*shoulder
        dx += 4.6*exp(-((lip+33)/26)**2)*shoulder
        # Pull the inboard return of the fog opening forward under
        # the ledge. Blend into the apron and die out below the lamp.
        dx -= 4.1*ease((w-530)/96)*ease((738-w)/102)*ease((z-424)/90)*ease((703-z)/84)
        # The indicator cutout leans back toward the grille at its foot.
        y -= 25*exp(-((w-551)/66)**2)*ease((916-z)/84)*ease((z-682)/98)
    # Blend into the adjacent door-side surface with a shared tangent.
    # Details are offset along the local horizontal normal, so returns
    # around the corner turn from fore/aft to lateral with the cover.
    # side() offsets X for the lamp wrap after sampling the transverse
    # section. Match the same underlying station on the bumper side.
    station = LENGTH-dx if back else front_run(w,z)
    y = mix(y,side_y(station,z),ease((w-992)/108))
    if d:
        run,span=(rear_run,rear_span) if back else (front_run,front_span)
        u = run(min(w+1,1100),z)-run(max(0,w-1),z)
        v = span(min(w+1,1100),z)-span(max(0,w-1),z)
        a = mix(atan2(u,v),pi/2,ease((w-1022)/78))
        dx -= d*cos(a)
        y += d*sin(a)
    return V((LENGTH-dx if back else dx,sg*y,z))


def nose_top(w):
    return curve([(0,1021),(291,1022),(422,1019),(517,1009),(643,1015),(825,1031),(974,1047),(1068,1053),(1100,belt(510))],abs(w))


def tail_top(w):
    # Sill of the backlight, shared with the moving liftgate pressing.
    return curve([(0,1143),(232,1144),(356,1149),(485,1160),(610,1178),
                  (680,1191),(710,1199),(722,1202),(827,1190),(959,1192),
                  (1100,belt(4230))],abs(w))


# The shut line continues on the same sweep from the roof to the lens.
# X is measured along the vehicle, Z is the height before fitting the
# quarter panel. The shoulder turns into the back well past the 4230
# station where the side and rear surface grids meet.
hatch_x = Cubic([(1144,4291),(1213,4250),(1300,4194),(1400,4129),
                 (1490,4073),(1551,4040),(1599,4024)],-.57,-.28)
corner_y = Cubic([(1064,839),(1114,827),(1144,814),(1177,794),
                  (1213,side_y(hatch_x(1213),1213))],-.11,-.524)


def brow(p):
    """Carry the shoulder over the lens on both sides of the shut line."""
    x,y,z=p
    if z<=1064 or x<=4020 or x>=4410:
        return p
    t=ease((z-1064)/76)*ease((x-4036)/194)*ease((4410-x)/180)
    # Measure down from the sloping beltline at each station. Clamping
    # the entire quarter at a single height left a crease below the glass.
    h=z+1213-belt(min(x,4230))
    width=corner_y(h)-.524*max(0,h-1213)
    sign=1 if y>0 else -1
    return p+V((hatch_x(z)-4230,sign*(width-side_y(4230,h)),0))*t


def quarter_side(x,z,sg):
    return brow(side(x,z,sg))


def quarter_normal(x,z,sg):
    if z<=1064 or x<=4020:
        return shell_norm(x,z,sg)
    along=quarter_side(x+1,z,sg)-quarter_side(x-1,z,sg)
    up=quarter_side(x,z+1,sg)-quarter_side(x,z-1,sg)
    return up.cross(along)*sg


def lamp_crown(u):
    return curve([(0,1156),(.35,1161),(.66,1152),(1,1144)],u)


def lamp_seat(u):
    # Carry the return under the entire housing. Tapering it to zero at
    # the D-pillar let the painted edge poke through the black top seal.
    return lamp_crown(u)-6


def lamp_draw(w,z):
    # Sink the shared bumper and quarter flange behind the inner edge of
    # the fixed housing. The return curls back up under the case gasket.
    return 18*ease((942-abs(w))/55)*ease((z-902)/21)*ease((1149-z)/8)


def lamp_shoulder(u,z):
    w=mix(gate_half(z),1100,u)
    return w,z+ease((z-1030)/169)*(tail_top(w)-1199)


# Flatten the crest over the lamp as it passes the side of the glass.
# Keep a single, gradual highlight along the D-pillar.
shoulder_width=Cubic([(858,778),(881,787.3),(913,794.3),(949,796.7),
                      (995,794.1),(1046,783.9),(1082,774.3),
                      (1100,corner_y(1213))],.60,-.091)


@lru_cache(maxsize=1024)
def shoulder_offset(w):
    baseline=brow(fascia(w,tail_top(w),0,True))
    return (shoulder_width(w)-baseline.y)*ease((w-858)/31)


def rear_brow(w,z):
    p=brow(fascia(w,z,0,True))
    a=abs(w)
    p.x-=lamp_draw(w,z)
    if a>858 and z>1150:
        blend=ease((z-1150)/(tail_top(a)-1150))
        p.y+=shoulder_offset(a)*blend*(1 if w>0 else -1)
    return p


def brow_normal(w,z):
    if abs(w)>=1099:
        return quarter_normal(4230,z,1 if w>0 else -1)
    return (rear_brow(w+1,z)-rear_brow(w-1,z)).cross(rear_brow(w,z+1)-rear_brow(w,z-1))


# Fair the pressed shoulder in vehicle coordinates. The bonnet lip
# and the fender travel at different rates around the lamp corner.
hood_crown=Cubic([(136,1011),(250,1031.6),(350,1049),(480,1073),(645,1104.5),
                  (810,1131),(935,1147),(1060,1157),(1147,1160),(1240,1156),
                  (1400,1151)],.18,-.06)


def shoulder_ratio(x,y):
    crest=600+57*ease((x-205)/603)
    return (max(0,abs(y)-crest)/181)**2.85


@lru_cache(maxsize=1)
def hood_roll():
    # Derive the depth and width from the two actual adjoining components.
    lamps=[leading_lip(u) for u in (.94,.956,.97,.982,.99,1)]
    edge=[side(x,fender_edge(x),1) for x in seq(38,510,1400)]
    crown=Cubic([(204,13),(283,17),(342,21)]+[
        (x,(hood_crown(x)-z)/shoulder_ratio(x,y)) for x,y,z in lamps+edge])
    return crown,Cubic([(x,y) for x,y,z in edge]),Cubic([(x,z) for x,y,z in edge])


def rolled_height(x,y):
    crown,width,top=hood_roll()
    rise=hood_crown(x)
    if x<=755:
        return rise-crown(x)*shoulder_ratio(x,y)
    # Tighten the shoulder around the foot of the windshield. The
    # closing slope follows the crown on the adjacent fixed steel.
    span=width(x)-657
    drop=rise-top(x)
    a=max(0,abs(y)-657)/span
    k=ease((x-755)/327)
    n=2.85+4.85*k
    m=mix(2.85,1.32*span/drop,k)
    return rise-drop*a**n*(1+(n-m)*(1-a))


def leading_width(a):
    return curve([(0,0),(.39,330),(.58,509),(.78,708),(.90,844),(.97,960),(1,1061)],a)


def leading_lip(u,rise=0):
    w=leading_width(abs(u))
    z=grille_hood(w) if w<=523 else lamp_edge(w,True)
    return fascia(-w if u<0 else w,z+rise)


@lru_cache(maxsize=1024)
def hood_section(u):
    # The folded edge above the lamps and the upper skin share a tangent.
    # The last section is also the line that the fender follows.
    a=leading_lip(u)
    b=bonnet(u,0)
    along=(bonnet(u,.002)-b).normalized()
    lower=(leading_lip(u,1)-a).normalized()
    d=b-a
    tip=ease((abs(u)-.926)/.074)
    first=mix(lower*d.length,d,tip)
    last=along*(d.x*(1.05-.08*tip))
    return a,b,first,last


def hood_turn(u,t):
    a,b,first,last=hood_section(u)
    p=mix(a,b,ease(t))+t*(1-t)*(first*(1-t)-last*t)
    if .874<abs(u)<1:
        lift=rolled_height(p.x,p.y)
        lift+=(a.z-rolled_height(a.x,a.y))*(1-t)**2
        lift+=(b.z-rolled_height(b.x,b.y))*ease(t)
        p.z=mix(p.z,lift,ease((abs(u)-.874)/.089)*ease((1-abs(u))/.007))
    return p


FOLD_STEPS=16


def bonnet(u,t):
    # The hood has a subtle raised central volume and two tapered power lines.
    a = abs(u)
    # The front edge runs around the curved nose. Interpolate the span by
    # distance to keep the shoulder line straight in the top view.
    w = curve([(0,0),(.39,330),(.58,509),(.78,708),(.9,847),(.97,986),(1,1100)],a)
    start = fascia(w,nose_top(w))
    xe = 1248+22*a*a+130*a**42
    x = mix(start.x,xe,t)
    y = mix(start.y,side_y(1400,belt(1400))*a,t)
    y += (side_y(x,belt(x))-mix(side_y(510,belt(510)),side_y(1400,belt(1400)),t))*a**7
    ze = 1146+24*a**3-66*a**34
    z = mix(start.z,ze,t) + 13*sin(t*pi)
    # Side shutline follows the swept fender at constant design stations.
    edgeX=mix(510,1400,t)
    edgeZ=belt(edgeX)
    edgeSweep=head_sweep(edgeZ)*ease((1020-edgeX)/510)
    x+=(edgeSweep-head_sweep(belt(510))*(1-t))*a**8
    y+=(side_y(edgeX,edgeZ)-side_y(mix(start.x,xe,t),belt(mix(start.x,xe,t))))*a**8
    z += (edgeZ-mix(belt(510),belt(1400),t)-13*sin(t*pi))*a**7
    # One shoulder and one pressed valley per side. The tangent is
    # continuous through the channel so long reflections remain smooth.
    u0=a-.099*t
    r=exp(-((u0-.346)/.055)**2)
    valley=exp(-((u0-.497)/.112)**2)
    roll=exp(-((a-.798)/.116)**2)
    z+=(12.7*r-18.3*valley+9.1*roll)*sin(pi*t)**.91*(1-a**14)
    # Roll the power lines into one raised edge above the parked arms.
    # Let the fixed scuttle drop back to the base of the screen behind it.
    crown=(26.5-17*ease((a-.315)/.503))*(1-ease((a-.76)/.21))
    z+=(crown+6*valley-4.5*r)*ease((t-.18)/.623)*(1-ease((t-.811)/.189))
    edge=side(edgeX,fender_edge(edgeX),1)
    x+=(edge.x-edgeX-edgeSweep)*a**8
    if a>.62:
        width=hood_roll()[1]
        span=(1-a)*(818+396*ease((a-.875)/.125))
        y=mix(y,width(x)-span+(edge.y-width(edge.x))*a**14,ease((a-.702)/.141))
        roll=ease((y-544)/103)*ease((x-206)/129)
        rise=rolled_height(x,y)+(edge.z-rolled_height(edge.x,edge.y))*a**23
        z=mix(z,rise,roll)
    return V((x,(-1 if u<0 else 1)*y,z))


def shell_norm(x,z,sg):
    if x<1021 and z>813:
        # At the nose seam only the rearward derivative belongs to the
        # side panel. Sampling the clamped section ahead kinks its normal.
        if x==510:
            z=min(z,fender_edge(x)-1)
            across=side(x+1,z,sg)-side(x,z,sg)
        else:
            across=side(x+1,z,sg)-side(x-1,z,sg)
        vertical=side(x,z+1,sg)-side(x,z-1,sg)
        return vertical.cross(across)*sg
    return V(((side_y(x-1,z)-side_y(x+1,z))*.5,sg,(side_y(x,z-1)-side_y(x,z+1))*.5))


def fascia_norm(w,z,back):
    if abs(w)>1098:
        return shell_norm(4230 if back else 510,z,1 if w>0 else -1)
    fw = fascia(w+1,z,0,back)-fascia(w-1,z,0,back)
    fz = fascia(w,z+1,0,back)-fascia(w,z-1,0,back)
    return fw.cross(fz) * (1 if back else -1)


def hood_rear(u):
    # Parameterize the last bend by root distance. This rounds off
    # the corner where the cowl cut meets the lengthwise fender gap.
    a=abs(u)
    # The centre ends forward of the hinges. The recessed cowl remains
    # on the body and the wipers stay on the glass when the hood lifts.
    shoulder=curve([(0,.447),(.034,.518),(.071,.571),(.10,.623),
                  (.14,.700),(.17,.757),(.204,.809),(.24,.850),
                  (.28,.882),(.316,.903),(.36,.926),(.425,.958),
                  (.5,.979),(.65,.987),(1,.987)],sqrt(1-a))
    return shoulder-(.189-.044*a*a)*(1-ease((a-.677)/.251))


@lru_cache(maxsize=1)
def hood_stations():
    # Sample the grille corners and the forward tip of the light. Keep
    # the sides dense enough to follow the radius at the cowl.
    us=[sin(a) for a in seq(88,0,pi/2)]
    for w in (395,410,423,431,439,447,453,458,462,464,465,466,467,469,
              473,481,491,501,512,523,532,1053,1056,1058,1060):
        lo,hi=0,1
        for _ in range(27):
            mid=(lo+hi)/2
            if leading_width(mid)<w:lo=mid
            else:hi=mid
        us=[a for a in us if abs(leading_width(a)-w)>.43]+[hi]
    us=[a for a in us if abs(a-.804)>.002]+[.804]
    us.sort()
    return [-a for a in reversed(us[1:])]+us


def hood(u,t):
    return bonnet(u,t*hood_rear(u))


def scuttle(u,t):
    roll=1-ease((abs(u)-.71)/.18)
    inset=(20*(1-t)+16*sin(pi*t)**.84)*roll
    return bonnet(u,mix(hood_rear(u),1,t))-UP*inset


def press_normal(p):
    # Use the transverse section itself at the tight turn beside the
    # cowl. Faces here run nearly parallel with the long cut.
    x,y,_=p
    if x<335 or abs(y)<649:
        return None
    return V((rolled_height(x-1,y)-rolled_height(x+1,y),
              rolled_height(x,y-1)-rolled_height(x,y+1),2)).normalized()


def fender_cap(sg,xs,join):
    # The steel aft of the curved hood cut is part of the wing. Reuse
    # its exact upper vertices, including the rake of the door edge.
    us=[u for u in hood_stations() if u>=.804]
    rows,normals=[],[]
    for t,x,tip in zip(seq(len(xs)-1),xs,join):
        row=[scuttle(sg*u,t) for u in us[:-1]]+[tip]
        end=shell_norm(door_x(x,tip.z),tip.z,sg).normalized()
        for p,u in zip(row,us):
            n=press_normal(p) if u>.89 else None
            normals.append(mix(n,end,ease((u-.984)/.016)) if n else None)
        rows.append(row)
    grid('Crystal White Pearl',rows,outside=UP,normals=normals)


HINGE_Y=642


def hood_rim(rows,inner_skin):
    # Walk continuously from one lamp, across the cowl and back to
    # the other lamp. Offsets here are measured along the sheet.
    last,end=len(rows)-1,len(rows[0])-1
    rim=([(j,end) for j in range(last)]+[(last,i) for i in range(end,-1,-1)]
         +[(j,0) for j in range(last-1,-1,-1)])
    boundary=[rows[j][i] for j,i in rim]
    across,frames={},[]
    for k,((j,i),p) in enumerate(zip(rim,boundary)):
        tangent=(boundary[min(k+1,len(rim)-1)]-boundary[max(0,k-1)]).normalized()
        n=press_normal(p)
        if n is None:
            n=(rows[j-1][i]-p).cross(tangent).normalized()
        inward=tangent.cross(n).normalized()
        frames.append((p,n,inward))
        across[j,i]=inward*(spec.HOOD_FENDER+1.4)
    # Blend the setback into both directions at the two rounded corners.
    # Keep the transverse join on the lens and grille at its own stations.
    stations=hood_stations()
    for j,row in enumerate(rows):
        t=ease((j-last+12)/12)
        for i,p in enumerate(row):
            side=end if i>end//2 else 0
            s=ease((abs(stations[i])-.831)/.165)
            row[i]=p+t*across[last,i]+s*(across[j,side]-t*across[last,side])
    arc,normals=[],[]
    for a in seq(4,0,pi/2):
        arc.append([p+inner*(spec.HOOD_FENDER+1.4*(1-sin(a)))-n*(1.4*(1-cos(a)))
                    for p,n,inner in frames])
        normals.extend(n*cos(a)-inner*sin(a) for _,n,inner in frames)
    grid('Crystal White Pearl',arc,outside=UP,normals=normals)
    # Crimp the outer panel over the inset flange of the inner stamping.
    folded=[p-n*3+v*4.5 for p,(_,n,v) in zip(arc[-1],frames)]
    def flange(j,i):
        k,r=divmod(j*(len(inner_skin)-1),last)
        a=inner_skin[k][i]
        return mix(a,inner_skin[k+1][i],r/last) if r else a
    inner=[flange(j,i) for j,i in rim]
    grid('Handle',[arc[-1],folded,inner])
    # The groove sits below the paint and stays on the fixed aperture.
    gasket=[[p+inner*d-n*h for p,n,inner in frames] for d,h in
            [(0,0),(.4,1.6),(.9,2.4),(.9,4.5)]]
    # Keep each run with its mounting flange when the body comes apart.
    cut=last+stations.index(-.804)
    for sg,span in [(1,slice(0,cut+1)),(-1,slice(-cut-1,None))]:
        section('Fender '+('R' if sg>0 else 'L'),'body',(0,sg*326,155))
        grid('Liner',[row[span] for row in gasket])
    section('Cowl','body')
    # End each section of the fixed return at the hinge slot.
    lip=[row[cut:-cut] for row in gasket]
    k=next(i for i,p in enumerate(lip[0]) if p.y<HINGE_Y+6)
    j=next(i for i,p in enumerate(lip[0]) if p.y<HINGE_Y-6)
    for span in (slice(None,k),slice(j,-j),slice(-k,None)):
        grid('Liner',[row[span] for row in lip])
    section('Bonnet')
    return [[row[i] for row in arc]+[folded[i],inner[i]] for i in (-1,0)]


def hood_shell():
    section('Bonnet','engine',(-146,0,875))
    us=hood_stations()
    # The outer bulb seals against the rolled hem. Follow the slope
    # of the painted edge as the cut turns the corner of the light.
    def setback(u):
        w=leading_width(abs(u))
        amount=mix(spec.HOOD_BUMPER,spec.HOOD_LAMP,ease((w-542)/106))
        inner=UP
        if w>860:
            edge=leading_lip(min(1,u+.0016))-leading_lip(max(-1,u-.0016))
            tangent=edge.cross(press_normal(leading_lip(u))).normalized()
            inner=mix(UP,tangent,ease((w-860)/82))
        step=mix(inner*amount,BACK*4,ease((w-973)/52))
        return step*ease((w-460)/8)
    shifts=[setback(u) for u in us]
    lip=[[hood_turn(a,t)+d*(1-t)**2 for a,d in zip(us,shifts)] for t in seq(FOLD_STEPS)[:-1]]
    rows=lip+[[hood(a,t) for a in us] for t in seq(60)]

    def underside(u,t):
        return hood(u,t)-UP*(13.5+10*sin(pi*t)*(1-u**4))
    # Start the inner skin behind the outboard lamp housing. One
    # stamping section spans four rows of the exterior highlight.
    inner=[[underside(u*.977,mix(.23*u**22,.965,t)) for u in us]
           for t in seq((len(rows)-1)//4)]
    ends=hood_rim(rows,inner)
    normals=[press_normal(p) if p.x>480 else None for row in lip for p in row]
    normals.extend(press_normal(p) for row in rows[len(lip):] for p in row)
    grid('Crystal White Pearl',rows,outside=UP,normals=normals)
    front=rows[0]
    def fold(u,p):
        a=abs(u)
        height=6*ease((a-.48)/.09)*(1-ease((a-.78)/.12))
        return p+BACK*7+UP*height-RIGHT*(8*u)
    hem=[fold(u,p) for u,p in zip(us,front)]
    grid('Liner',[front,hem])
    grid('Handle',[hem,inner[0]])
    for end,p in zip(ends,(hem[0],hem[-1])):
        face('Liner',end+[p])
    tube('Gap',[p for u,p in zip(us,front) if leading_width(abs(u))<466],spec.HOOD_BUMPER*.5,8)
    # Stamped underside, perimeter crimp, sound insulation and retaining clips.
    grid('Handle',inner,outside=-UP)
    def pad(u,t):
        # The front of the insulator is scalloped around both rubber
        # stops on the tie bar. The metal inner skin sits above them.
        relief=.043*ease((.081-abs(abs(u)*.67-.455))/.049)
        return underside(u*(.67+.16*sin(pi*t)),mix(.107+relief,.895,t))-UP*12
    patch('Hood blanket',pad,seq(72,-1,1),28,-UP)
    # Flanged lip, weather seal and the fastener holes across the back.
    def return_edge(u):
        return underside(u,.954)-UP*6
    lip=[return_edge(u) for u in seq(104,-.735,.735)]
    tube('Crystal White Pearl',lip,8.1,9)
    tube('Duct resin',[p+BACK*9-UP*4 for p in lip],4.4,8)
    for s in (-1,1):
        for t,r in [(.207,3.3),(.412,3.2),(.565,14.6),(.739,4.2)]:
            a=underside(s*t,.947)-UP*3
            disc('Garnish',a,UP,r,7,24,1)
            ring('Handle',a-UP*3,UP,r+1.8,1.86,24,6)
        for t in (.153,.454,.765):
            p=pad(t*s,.993)
            block('Satin',p,(37,48,19),6)
            disc('Dash grain',p-UP*8,UP,8,6,18)
        for t in (.2,.46,.63,.817):
            q=underside(s*.873,t)
            disc('Instrument',q-UP*6,UP,14,9,24,2)
            ring('Crystal White Pearl',q-UP*7,UP,14,3,24,6)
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
        # The stamped arm drops around the end of the firewall. The
        # bend keeps it below the glass even at full bonnet travel.
        joint=V(motion.pivot('Bonnet'))+RIGHT*(sg*HINGE_Y)
        base=underside(sg*.776,.894)-UP*3
        block('Steel',base,(110,35,8),3,rot=(0,-.07,0))
        for d in (-35,32):
            bolt(base+BACK*d-RIGHT*(sg*6)+UP*(.07*d-4),-UP,7)
        path=[V((x,joint.y,z)) for x,z in [
            (995,1125),(1055,1129),(1118,1123),(1164,1108),(1195,1088),
            (1225,1075),(1240,1069),(1259,1050),(1279,1045),(1305,1081)]]
        spine=spline(path+[joint-BACK*8-UP*8],5)
        arm=[]
        for i,p in enumerate(spine):
            tangent=spine[min(i+1,len(spine)-1)]-spine[max(0,i-1)]
            normal=tangent.cross(RIGHT).normalized()
            h=6-1.8*ease((p.x-1200)/37)+4*ease((p.x-1296)/30)
            edge=rounded([(-2.8,-h),(2.8,-h),(2.8,h),(-2.8,h)],1.3,2)
            arm.append([p+RIGHT*w+normal*d for w,d in edge])
        grid('Handle',arm,True)
        face('Handle',arm[0][::-1])
        face('Handle',arm[-1])
        lathe('Cast',joint,RIGHT,[(7.8,-7),(12,-7),(14,-5),
                                  (14,5),(12,7),(7.8,7)],24)
    p = hood(0,.069)
    loop=rounded([(15,-13),(15,-56),(-15,-56),(-15,-13)],[0,8,8,0],5)
    tube('Steel',[p+RIGHT*y+UP*z for y,z in loop],4.2,12)
    section('Cowl','body')
    # Narrow slots in the detachable plastic cover follow the arms.
    inside,outside=.7805,.7965
    patch('Duct resin',scuttle,seq(96,-inside,inside),29,UP)
    for sg in [-1,1]:
        patch('Duct resin',scuttle,[sg*outside,sg*.804],29,UP)
        patch('Duct resin',scuttle,[sg*inside,sg*outside],seq(2,27/29,1),UP)
        edge=[scuttle(sg*u,t) for u in (inside,outside)
              for t in (seq(27,0,27/29) if u==inside else seq(27,27/29,0))]
        grid('Liner',[edge,[p-UP*4 for p in edge]])
        tube('Trim',[scuttle(sg*.804,t) for t in seq(30)],3.5,7)
        # The vented end caps overlap the exposed steel at each hinge.
        patch('Duct resin',lambda u,t:scuttle(sg*(.797+u*(.04+.096*t)),t)+UP*4,
              17,seq(12,.381,1),UP)
        tube('Garnish',[scuttle(sg*(.827+.064*t),t)+UP*5 for t in seq(18,.43,.97)],2.2,6)
        for a in (.47,.769):
            q=scuttle(sg*a,.136)+UP*2
            disc('Trim',q,UP,10,13,20,2)
            disc('Gunmetal',q+UP*7,UP,6,3,17,1)
    tube('Rubber',[scuttle(u,.973)+UP*1.7 for u in seq(86,-.871,.871)],3.3,8)
    # Two rows of louvres between the wiper pivots.
    for j in range(-62,26):
        a=j*.011
        grid('Vent black',[[scuttle(a+k,t)+UP*1.8 for k in [0,.0084]] for t in seq(6,.259,.678)],outside=UP)
    for t in (.242,.451,.69):
        tube('Garnish',[scuttle(u,t)+UP*2 for u in seq(59,-.696,.289)],1.47,5)
    for sg in [-1,1]:
        q = V(motion.pivot('Bonnet')) + RIGHT*sg*spec.HOOD_BRACKET[1]
        mount=V(spec.handed(spec.HOOD_BRACKET,sg))
        cylinder('Steel',q,mount,12,12)
        block('Steel',mount-UP*4,(83,47,8),3)
        bolt(mount,UP,8)
        center=V(motion.pivot('Bonnet'))+RIGHT*(sg*HINGE_Y)
        cylinder('Steel',q+RIGHT*(sg*25),center-RIGHT*(sg*9),7,20,1)
        cylinder('Cast',q,center+RIGHT*(sg*8),12,20,1)
        bolt(center-RIGHT*(sg*9),-RIGHT*sg,8)
        bolt(q+RIGHT*24*sg,RIGHT*sg,8)
    # Interrupt the rubber bead and lower shield around each arm.
    for us in (seq(5,-1,-.804),seq(44,-.77,.77),seq(5,.804,1)):
        rail=[hood(u,1)-UP*28 for u in us]
        grid('Liner',[rail,[v+BACK*132-UP*106 for v in rail]])
        tube('Rubber',rail,11)
    for s in [-1,1]:
        q=V((1074,s*619,1061))
        block('Trim',q,(87,124,39),19)
        disc('Satin',q+UP*18,UP,13,12,16,1)
    for x in [275,1130]:
        pts = [V((x,sg*640,919)) for sg in [-1,1]]
        tube('Satin',pts,22,8)


def gate_half(z):
    return curve([(631,608),(634,642),(641,673),(661,710),(690,745),
                  (728,780),(805,823),(912,852),(1021,864),(1120,862),(1199,858)],z)


def bumper_base(w,back):
    if not back:
        return curve([(0,303),(520,300),(675,315),(794,327),(926,314),(1100,sill(510))],abs(w))
    # The tailpipe passes through a scallop in the right-hand corner.
    # The heat shield, cover and moulded valance share its edge.
    base=curve([(0,314),(493,319),(696,337),(813,354),(935,383),(1036,390),
                (1100,383),(1187,370),(1248,353)],abs(w))
    gap=abs(w-536)
    return base + curve([(0,104),(41,92),(65,71),(86,24),(96,0)],gap)


# Cut lines on the wrapped nose. Use one continuous set of samples for
# the bumper aperture, light bucket, gasket and polycarbonate cover.
def lamp_edge(w,upper):
    if upper:
        # The upper lens turns toward the wheel before the painted
        # shoulder. The loft controls the setback as well as the height.
        return curve([(523,903),(532,914),(568,936),(602,952),(661,972),
                      (715,985),(798,1001),(870,1012),(936,1022),(1008,1029),
                      (1046,1035),(1055,1036),(1061,1033)],w)
    return curve([(523,903),(542,903),(553,900),(555,854),(557,812),
                  (564,806),(670,804),(700,797),(736,789),(827,798),
                  (909,817),(975,856),(1023,918),(1046,966),(1057,1008),(1061,1033)],w)


LAMP_WS = [523,526,530,532,537,543,547,550,553,555,557,559,561,565]+seq(73,570,988)+[992,998,1004,1006,1010,1016,1022,1026,1030,1035,1040,1045,1050,1053,1056,1058,1060,1061]


# Coordinates on the developed (unwrapped) fascia. The same cut is used by
# the painted edge, the return, and the adjacent steel fender. Beyond station
# 1100 the wrap is tangent to the side at x=510 or x=4230 respectively.
# Start on the lower rim of the corner lamp. The longitudinal
# section turns under the lamp wrap, then carries on to the arch.
FRONT_SPLIT=1006
front_joint=Cubic([(FRONT_SPLIT,lamp_edge(FRONT_SPLIT,False)),(1038,878.2),
                   (1066,867.4),(1100,850.9),(1129,832.2),(1155,809),
                   (1210,754.5),(1260,705)],-.43,-.965)


# The cut drops below the clear lens, rolls through one knee and runs
# almost straight to the arch once the rear quarter is fitted. These
# stations compensate for the change in height across the wheelhouse.
rear_joint = Cubic([(840,952),(910,955),(953,947),(984,924),(1011,887),
                    (1037,844),(1055,818),(1074,802),(1090,797),
                    (1118,794.3),(1160,794.1),(1230,797.8),(1265,799),
                    (1303,797.1),(1357,789.6),(1400,781.4),(1440,771),
                    (1500,739)],0,-.72)


def grille_lip(w):
    return curve([(0,645),(318,653),(348,657),(371,665),(383,676),
                  (398,710),(433,803),(466,896),(523,903)],abs(w))


def grille_hood(w):
    return curve([(0,996),(374,990),(410,988),(428,982),(443,967),
                  (457,945),(465,920),(466,897),(523,903)],abs(w))


# Section through the aperture under the headlight. The perimeter is
# shared by the painted cover, return flange and removable black bezel.
insert_high = [(616,598),(616.4,602),(618,607),(624,617),(641,622),(709,624),
               (789,627),(833,631),(851,627),(869,610),(880,576),(888,534),
               (894,473),(896.5,444),(897,431)]
insert_low = [(616,598),(616.3,593),(618,586),(628,564),(650,526),(685,462),
              (715,416),(733,393),(760,379),(785,376),(833,376),(857,382),
              (878,394),(894,416),(896.5,425),(897,431)]
insert_ws = [616,616.3,616.6,617.2,618,620,624]+seq(60,628,890)+[892,894,895,896,896.5,896.8,897]
insert_center = (779,506)


def insert_edge(profile):
    # Use the same points for both sides of the rolled edge. Projecting
    # only the flange's extra samples left pinholes at the tight corners.
    return densify([(w,curve(profile,w)) for w in insert_ws],5.6)


def bezel_path():
    return insert_edge(insert_high)[:-1]+insert_edge(insert_low)[:0:-1]


def bezel_point(sg,point,scale,depth):
    w,z=point
    # The inboard tip is nearly flush. Around the outside, the painted
    # shoulder rolls over the insert, leaving a visible white return even
    # in a grazing view across the other side of the car.
    setback=(4.6*ease((w-752)/143)+3.4*ease((535-z)/119))*ease((1-scale)/.034)
    return fascia(sg*mix(insert_center[0],w,scale),mix(insert_center[1],z,scale),depth-setback)


def fasteners(points):
    # Subaru H4510SJ000, ten clips and three guides. Choose locations by
    # distance along the bezel, shared between tongues and sockets.
    distance=[0.]
    for a,b in zip(points,points[1:]):
        distance.append(distance[-1]+(b-a).length)
    loop=distance[-1]+(points[-1]-points[0]).length
    nearest=lambda t:min(range(len(points)),key=lambda i:abs(distance[i]-loop*t))
    clips=[nearest(t) for t in (.038,.143,.257,.342,.423,.534,.62,.733,.839,.931)]
    guides=[nearest(t) for t in (.087,.38,.79)]
    return clips,guides


def clip_scale(point):
    # Narrow the flange under the round blank and carry the fastening
    # tabs down with their sockets to clear the deep lower collar.
    return .844+.037*ease((493-point.y)/82)


def insert_flange(sg):
    section('Front bumper')
    points=bezel_path()
    clips,guides=fasteners(points)
    def rim(scale,d):
        return [bezel_point(sg,p,scale,d) for p in points]
    grid('Crystal White Pearl',[rim(k,d) for k,d in
         [(1,0),(.985,-1),(.966,-5),(.95,-15),(.927,-23),(.91,-25)]],True)
    # The horizontal shelf carries the retaining slots. Leave each cut
    # open through the sheet, with a turned-down inner lip.
    def ledge(scale,depth):
        return [bezel_point(sg,p,scale+(clip_scale(p)-.844)*min(1,(.91-scale)/.036),depth)
                for p in points]
    a,b,c,e=[ledge(k,-25) for k in [.91,.874,.814,.762]]
    grid('Handle',[a,b],True)
    grid('Handle',[c,e],True)
    grid('Trim',[e,ledge(.753,-32),ledge(.756,-48)],True)
    # The corner sample spacing varies. Clear each 13 mm tongue or
    # 7.2 mm post at both sides of the slot, including a fitting margin.
    slots=[(k,7.5) for k in clips]+[(k,4.6) for k in guides]
    for i in range(len(points)):
        j=(i+1)%len(points)
        if any((row[p]-row[k]).length<half for k,half in slots
               for row in (b,c) for p in (i,j)):
            continue
        face('Handle',[b[i],b[j],c[j],c[i]],-BACK)
    for idx in (guides[0],guides[2]):
        anchor=bezel_point(sg,points[idx],.76,-48)
        block('Gunmetal',anchor,(13,24,17),2)
        disc('Steel',anchor-BACK*7,-BACK,6.1,3,16,1)


def fender_row(t,sg,a):
    z0=mix(front_joint(1061),lamp_edge(1061,True),t)
    z1=mix(front_joint(1100),fender_edge(510),t)
    b=side(510,z1,sg)
    n0=fascia_norm(1061*sg,z0,False)
    n1=shell_norm(510,z1,sg)
    # For fixed run and rise, each end plane determines the change in width.
    span=b-a
    def tangent(n):
        return span-RIGHT*(span.dot(n)/n.y)
    m0,m1=tangent(n0),tangent(n1)
    row=[]
    for s in seq(FOLD_STEPS):
        p=mix(a,b,ease(s))+s*(1-s)*(m0*(1-s)-m1*s)
        if t<.25:
            w=mix(1061,1100,s)
            z=mix(front_joint(w),mix(lamp_edge(1061,True),fender_edge(510),s),t)
            p=mix(fascia(w*sg,z),p,ease(t/.25))
        row.append(p)
    row[0],row[-1]=a,b
    return row,n0,n1


def front_face(band,hem,strip_patch):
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
        def edge(w):
            return lamp_edge(w,False) if w<=FRONT_SPLIT else front_joint(w)
        def stations(start,end):
            return [sg*w for w in [start]+[s for s in LAMP_WS if start<s<end]+[end]]
        inner,outer=insert_ws[0],insert_ws[-1]
        # Carry the 23 lower and 33 upper rows all the way across each
        # corner. Match the intake on the inside and the arch at x=510.
        def column(s):
            w=abs(s)
            lo=bottom(w)
            hi=grille_lip(w) if w<=523 else edge(w)
            if w<=inner:
                t=ease((w-390)/(inner-390))
                split=mix(447,insert_low[0][1],t)
                mid=mix(359,mix(lo,split,10/23),t)
                levels=seq(10,lo,mid)[:-1]+seq(13,mid,split)[:-1]+seq(33,split,hi)
            else:
                t=ease((w-outer)/(1100-outer))
                split=insert_low[-1][1]
                base=seq(23,lo,split)[:-1]+seq(33,split,hi)
                levels=[mix(z,mix(lo,hi,u*(1.39-.39*u)),t) for z,u in zip(base,seq(56))]
            return [(s,z) for z in levels]
        # Sample the full return to the arch. The last lamp station is
        # 63 mm short of it, too far for interpolation of contact shade.
        shoulder=seq(34,390*sg,523*sg)
        left=[column(s) for s in shoulder[:-1]+stations(523,inner)]
        right=[column(s) for s in stations(outer,1061)+seq(9,1061*sg,1100*sg)[1:]]
        def surround(profile,start,count,end):
            path=insert_edge(profile)
            rows=[]
            for i,t in enumerate(seq(count)):
                across=t if start else 1-t
                row=[p[start+i] for p in left]
                for j,(w,z) in enumerate(path[1:-1],1):
                    # Fan out the close samples at the lip as the rows
                    # approach the lamp and valance on either side.
                    u=mix(w,mix(inner,outer,j/(len(path)-1)),.42*ease(across))
                    row.append((sg*u,mix(z,end(u),across)))
                rows.append(row+[p[start+i] for p in right])
            return strip_patch(rows)
        foot=surround(insert_low,0,23,bottom)[0]
        rim=surround(insert_high,23,33,edge)[-1]
        a=len(shoulder)
        hem(foot[:a],BACK*100,'Liner')
        hem(rim[:a],BACK*39-RIGHT*sg*13,'Satin')
        hem(foot[a-1:],BACK*82-RIGHT*sg*42,'Liner')
        hem(rim[a-1:],BACK*26-RIGHT*sg*22,'Handle')
        insert_flange(sg)
        # Retainer slots and clips sit in the ledge below the lamp.
        for w in [562,660,755,865,966]:
            # The last two clips turn the corner with the lamp. Recess
            # their outer edges behind the paint as the ledge narrows.
            inset=9+6*ease((w-755)/211)
            p=fascia(w*sg,edge(w),-inset)+BACK*10-UP*3
            block('Satin',p,(22,26,6),2)
            disc('Liner',p+UP*3,UP,4.8,4,12)
        for w in [83,209,328]:
            p=fascia(w*sg,grille_lip(w),-22)-UP*6
            block('Trim',p,(25,36,5),2)
            block('Gap',p+UP*2.6,(9,22,2),.9)
        tube('Gap',[fascia(w*sg,front_joint(w),1) for w in seq(32,FRONT_SPLIT,1100)],1.25,7)
        tube('Gap',[fascia(w*sg,grille_lip(w),1) for w in seq(9,466,523)],2,7)
        section('Fender '+hand,'body',(0,sg*326,155))
        levels=[t*(1.39-.39*t) for t in seq(56)]
        tip=band(stations(FRONT_SPLIT,1061),front_joint,lambda w:max(front_joint(w),lamp_edge(w,False)),levels)
        hem(tip[-1],BACK*14-RIGHT*sg*33,'Trim')
        # Loft from the lens to the side on their actual tangent planes.
        # The first and last columns share all samples and normals with
        # the neighbouring steel. The bonnet sets the upper boundary.
        rows,normals=[],[]
        for t,edge in zip(levels,tip):
            row,n0,n1=fender_row(t,sg,edge[-1])
            rows.append(row)
            normals.extend([n0]+[None]*(len(row)-2)+[n1])
        crown=[hood_turn(sg,s) for s in seq(FOLD_STEPS)]
        adjust=[p-q for p,q in zip(crown,rows[-1])]
        for row,t in zip(rows,levels):
            for p,d in zip(row[1:-1],adjust[1:-1]):
                p+=d*ease(t)
        grid('Crystal White Pearl',rows,outside=RIGHT*sg,normals=normals)
        hem(crown,-RIGHT*sg*44-UP*7,'Trim')


def rear_corners(sg,hand,upper,strip_patch,hem):
    # Above the step plate the cover continues up beside the entire hatch
    # opening. Evaluate the common edge in (station, height) coordinates.
    # This avoids a straight horizontal cut through both painted corners.
    def seam(u):
        z=940
        for i in range(5):
            z=rear_joint(mix(gate_half(z),1100,u))
        return z
    us=seq(61)
    heights=[seam(u) for u in us]
    def panel(levels):
        return strip_patch([[upper(u,mix(a,b,t),False)
                    for u,(a,b) in zip(us,levels)] for t in seq(49)],True,shoulder=True)
    section('Rear bumper')
    lower=panel([(631,z) for z in heights])
    hem([row[0] for row in lower],-BACK*85,'Handle')
    def return_rim(depth):
        # Turn the inner end forward inside the lamp pocket. Extruding
        # along the lens normal here cut across the service opening.
        return [mix(fascia(w,z,0,True)-BACK*depth,fascia(w,z,-depth,True),
                    ease((abs(w)-862)/58))-BACK*lamp_draw(w,z)
                for w,z in [upper(u,z,False) for u,z in zip(us,heights)]]
    grid('Handle',[lower[-1],return_rim(28)])
    tube('Gap',return_rim(-1),1.15,7)
    for p in return_rim(19)[5::15]:
        block('Satin',p-UP*3,(18,18,6),1.7)
        disc('Trim',p,UP,4,6,12)
    section('Quarter '+hand,'body',(220,sg*325,165))
    # Above the outboard lamp, the gate has a short horizontal return.
    # Both pressings use the same coordinates along the lens crown.
    crown=[lamp_seat(u) for u in us]
    high=panel(list(zip(heights,crown)))
    hem([row[0] for row in high],-BACK*112,'Handle')
    section('Liftgate')
    # Sweep down from the glass with the same tangent on both sides
    # of the sill. A second independent interpolation in Y made a
    # small concave patch in an otherwise convex painted corner.
    ts=seq(12)
    ws=seq(61,858,1100)
    cap=[[gate_apron(w,t,sg) for w in ws] for t in ts]
    normals=[gate_normal(w,t,sg,apron=True) for t in ts for w in ws]
    grid('Crystal White Pearl',cap,outside=BACK,normals=normals)
    cut=[row[-1] for row in cap]
    inside=gate_fold(cut,[0]*len(cut),sg)
    back=[[gate_lining(p,u,0,sg)+UP*(18*(1-ease(t)))
           for p,u in zip(row,us)] for row,t in zip(cap,ts)]
    grid('Satin',[cap[0],back[0]])
    grid('Crystal White Pearl',back,outside=-BACK)
    grid('Satin',[inside,[row[-1] for row in back]])


def cover_split(back):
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
    return edge+direction*a,cut


def cover_side(sg,back):
    stop,cut=cover_split(back)
    edge=4230 if back else 510
    direction=-1 if back else 1
    xs=seq(40 if back else 16,edge,stop)
    for off in [-.02,0,.4,1,2,4,7,12,18,25,40,55]:
        x=openings[REAR].edges[1]-off if back else openings[FRONT].edges[0]+off
        if min(edge,stop)<x<max(edge,stop):xs.append(x)
    xs=sorted(xs)
    section('Rear bumper' if back else 'Front bumper')
    rows=outer_skin(xs,sg,hi=cut,divs=41 if back else 56)
    for row in [rows[0],rows[-1]]:
        grid('Handle',[row,[v-RIGHT*sg*32 for v in row]])
    tube('Gap',[p+RIGHT*sg for p in rows[-1]],1.15 if back else 1.25,7)
    for p in rows[-1][3::8]:
        block('Satin',p-RIGHT*sg*20-UP*3,(21,23,5),1.3)
        disc('Rubber',p-RIGHT*sg*20,UP,4.6,3,14)
    def lower(x):
        return max(cut(x),bottom_line(x)) if direction*(x-stop)<0 else bottom_line(x)
    return lower,stop



def fascia_panels():
    def strip_patch(coords,back=False,shoulder=False):
        if shoulder:
            rows=[[rear_brow(w,z) for w,z in row] for row in coords]
            normals=[brow_normal(w,z) for row in coords for w,z in row]
        else:
            rows=[[fascia(w,z,0,back) for w,z in row] for row in coords]
            normals = [fascia_norm(w,z,back) for row in coords for w,z in row]
        grid('Crystal White Pearl',rows,outside=BACK if back else -BACK,normals=normals)
        return rows
    def hem(line,movement,mat='Trim'):
        grid(mat,[line,[p+movement for p in line]])
    def band(ws,low,high,count):
        levels=seq(count) if isinstance(count,int) else count
        rows=strip_patch([[(w,mix(low(abs(w)),high(abs(w)),v)) for w in ws] for v in levels])
        return rows
    front_face(band,hem,strip_patch)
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
        if mat=='Satin':
            # The top lip turns down under the dished loading sill.
            # Follow the bumper all the way to the outside corners,
            # keeping its support flange underneath the body pressing.
            flange=[]
            for t,drop in [(.09,4),(.35,11),(1,19)]:
                flange.append([mix(p,q,t)-UP*drop*(1-ease((abs(p.y)-462)/167))
                               for p,q in zip(edge,inner)])
            grid(mat,[edge,*flange])
        else:
            grid(mat,[edge,inner])
    # Only the center panel belongs to the moving liftgate. The rocker,
    # jambs and quarters stay with the body, including the outer lamps.
    for sg,hand in [(-1,'L'),(1,'R')]:
        def upper(u,z,move):
            if move:
                # The combination lamps nest over the folded outer
                # corners. The metal returns inside their parting wall.
                inset=mix(8.5,24,ease((z-890)/43))
                edge=gate_half(z)-inset*(1-ease((z-1126)/35))
                w=u*edge
                return sg*w,z+ease((z-1030)/169)*(tail_top(w)-1199)
            w,h=lamp_shoulder(u,z)
            return sg*w,h
        # The last twelve rows continue onto the apron with identical
        # vertices. A separate tessellation shows the lamp liner through
        # a diagonal slit in the paint, especially at grazing angles.
        start=lamp_crown(0)+5
        levels=([631,633,636,641,647]+seq(26,653,768)[:-1]+seq(61,768,1076)[:-1]+
                seq(15,1076,start)[:-1]+seq(12,start,1199))
        rear_corners(sg,hand,upper,strip_patch,hem)
        section('Liftgate','body',(636,0,409))
        # Share the glass sill and the 21 intervals of each jamb exactly.
        # Only the hatch perimeter is a shut line. The painted shoulder
        # beside the glass continues to the lamp without a horizontal gap.
        # The folded walls of the plate recess run diagonally across the
        # mesh, so sample that band several times more closely.
        half=gate_half(1199)
        split=722/half
        across=(seq(20,0,284/half)[:-1]+seq(53,284/half,436/half)[:-1]+
                seq(27,436/half,split)[:-1]+seq(21,split,1))
        glass=across.index(split)+1
        rows = strip_patch([[upper(u,z,True) for u in across] for z in levels],True)
        edge = [row[-1] for row in rows]
        # The lamp's own divider takes over behind the clear chamber.
        tube('Gap',[q+RIGHT*(sg*2.5)-BACK*1.9 for q in edge if q.z<977],
             spec.HATCH_SIDE/2)
        tube('Gap',rows[0],spec.HATCH_SILL/2)
        for line in [rows[0],rows[-1][:glass]]:
            hem(line,-BACK*64,'Crystal White Pearl')
        def gate_back(p):
            roll=ease((p.z-713)/178)*ease((abs(p.y)-635)/127)
            return p-BACK*(65-32*roll)-RIGHT*(sg*52*roll)
        back=[[gate_back(q) for q in row] for row in rows]
        inner=[row[-1] for row in back]
        grid('Crystal White Pearl',[edge,inner])
        grid('Satin',back,outside=-BACK)
        tube('Trim',[q-BACK*3 for q in inner],9.5)
        block('Trim',(4448,sg*300,901),(45,558,412),22,rot=(0,-.08,0))
        block('Gloss',(4481,sg*410,695),(36,144,45),14)
        cylinder('Aluminum',(4501,sg*9,627),(4467,sg*9,627),5,8)
    # The liftgate striker and cargo threshold remain on the body.
    section('Underbody')
    block('Liner',(4310,0,529),(229,1320,188),43)


def bottom_line(x):
    opening = openings[FRONT if x<2300 else REAR]
    if opening.edges[0]<x<opening.edges[1]:
        return max(sill(x),opening.cut(x))
    return sill(x)


def door_x(x,z):
    # Slight rearward rake at the belt, blending into a straight lower
    # return. Both door skins and rocker garnishes use the same station.
    r=1-ease((z-552)/593)
    return (x-r*(57*exp(-((x-2564)/309)**2)+31*exp(-((x-1433)/139)**2))
            + 12*exp(-((x-3538)/105)**2-((z-1018)/126)**2)*ease((belt(x)-z)/89))


def outer_skin(xs,sg,lo=bottom_line,hi=belt,divs=56,grip=None):
    # Keep the upper loops parallel to the swage line. Parametric normals
    # preserve the tangent right across independent swinging panel surfaces.
    rows,normals = [],[]
    levels=seq(divs)
    if grip:
        # Sample the pressed radii closely in both directions. At the
        # rear the wheel cutout shifts the handle down through the loops.
        x=grip[0]
        xs=sorted([a for a in xs if abs(a-x)>101]+seq(48,x-97,x+97))
        a,b,steps=(36,52,3) if x<2600 else (16,44,2)
        levels=levels[:a]+seq((b-a)*steps,levels[a],levels[b])+levels[b+1:]
    for t in levels:
        row = []
        for x in xs:
            z = mix(lo(x),hi(x),t*(1.39-.39*t))
            sx=door_x(x,z)
            row.append(quarter_side(sx,z,sg))
            normals.append(quarter_normal(sx,z,sg))
        rows.append(row)
    grid('Crystal White Pearl',rows,outside=RIGHT*sg,normals=normals)
    return rows


FILLER=(3932,977,104,88)


def quarter_stations(stop):
    # Shared between the quarter skin, the D-pillar and the window sill.
    # In particular, do not let either side of the filler opening end in
    # the middle of another patch's edge.
    cx,_,rx,_=FILLER
    left,right=cx-rx,cx+rx
    xs=seq(26,3538,left)+seq(40,left,right)+seq(38,right,4230)+[stop]
    for k in [.3,1,3,6,9]:
        xs.extend((left+k,right-k))
    return sorted(set(xs))


def quarter_skin(lo,stop,sg):
    cx,cz,rx,rz=FILLER
    def dz(x):
        return rz*sqrt(max(0,1-((x-cx)/rx)**2)) if sg>0 else 0
    xs=quarter_stations(stop)
    lower=outer_skin(xs,sg,lo=lo,hi=lambda x:cz-dz(x),divs=35)
    upper=outer_skin(xs,sg,lo=lambda x:cz+dz(x),divs=31)
    return lower+upper


def fuel_aperture(stop):
    # Passenger side filler neck with an inset bay, tether, cap, and latch.
    cx,cz,rx,rz=FILLER
    def dz(x):
        return rz*sqrt(max(0,1-((x-cx)/rx)**2))
    left,right = cx-rx,cx+rx
    xs=[x for x in quarter_stations(stop) if left<=x<=right]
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
    pipe('Steel',[(cx-102,864,cz),(cx-90,837,cz),(cx-73,850,cz),(cx-73,881,cz)],9)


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
        for opening in openings.values():
            for edge in opening.edges:
                xs.extend(edge+d for d in [-22,-14,-6,-3,-1,0,1,3,6,14,22] if x0<edge+d<x1)
        xs = sorted(set(xs))
        lo,stop=bottom_line,None
        if not door:
            lo,stop=cover_side(sg,name=='Quarter')
            xs=sorted(set(xs+[stop]))
            section(label)
        if name=='Quarter':
            rows=quarter_skin(lo,stop,sg)
            if sg>0:
                fuel_aperture(stop)
                section(label)
        elif name=='Fender':
            # Above the wheelhouse the cowl and fender are continuous.
            # Share every station here, including the end of the moving edge.
            edge=mix(510,1400,hood_rear(1))
            stations=seq(38,edge,1400)
            start=len([x for x in xs if x<edge])
            xs=[x for x in xs if x<edge]+stations+[x for x in xs if x>1400]
            rows=outer_skin(xs,sg,lo=lo,hi=fender_edge)
            fender_cap(sg,stations,rows[-1][start:start+len(stations)])
        else:
            rows = outer_skin(xs,sg,lo=lo,grip=GRIPS[0 if name=='Front door' else 1] if door else None)
        # Folded seams, inner skins and outer weatherstrip. The trailing
        # edge of the rear door follows the arch instead of cutting through it.
        if door:
            def inner(p):
                depth = 118 - 42*ease((p.x-3112)/163)
                return V((p.x,sg*min(742,abs(p.y)-depth),p.z))
            grid('Satin',[[inner(p) for p in row] for row in rows[::4]],outside=-RIGHT*sg)
            corners=[rows[0],[row[-1] for row in rows],rows[-1][::-1],[row[0] for row in rows][::-1]]
            for j,edge in enumerate(corners):
                grid('Satin' if j==0 else 'Crystal White Pearl',[edge,[inner(p) for p in edge]])
                tube('Rubber',[inner(p)+sg*RIGHT*9 for p in edge],7)
            x,z = GRIPS[0 if name=='Front door' else 1]
            # Recess stamped into the skin by side_y. The grip bridges
            # the well and meets the pressing only at its two feet.
            pos=side(x,z,sg,7.7 if name=='Rear door' else 16)
            shape=rounded([(-12,-14),(7,-18),(14,-9),(14,8),(7,17),(-12,12)],6,5)
            # A rubber gasket follows the two feet, with an actual gap
            # behind the grip and a separate key cylinder on the driver's side.
            for dx,w in [(-98,19),(88,23)]:
                rim=[side(x+dx+u,z+(dx+u)*.068+h,sg,1.1) for u,h in circle(w,28,15)]
                tube('Rubber',rim,1.8,6,True)
                face('Gloss',rim,RIGHT*sg)
            def grip(dx,dy,r):
                center=V((x+1.115*dx,sg*(abs(pos.y)+dy),z+dx*.076))
                return [center+V((0,sg*y*r,h*r)) for y,h in shape]
            anchors=[(-104,-14,.51),(-101,1,.8),(-94,12,.93),(-81,19,1.02),
                     (-65,21,1.05),(-48,22,.99),(-23,23,.94),(7,23,.96),
                     (32,22,.97),(54,20,1),(70,18,1.06),(82,16,1.02),
                     (92,11,.9),(98,5,.73),(99,-9,.52)]
            grip_rows=[grip(*key) for key in anchors]
            grid('Grip',grip_rows,True)
            tube('Gap',grip(54,20,1.005),1.22,6,True)
            tube('Satin',[min(row,key=lambda p:p.z) for row in grip_rows[1:-1]],1.65,6)
            block('Gap',pos+V((-73,sg*35,-4)),(14,3,3.4),1)
            if hand=='L' and name=='Front door':
                at=pos+V((81,sg*33,5))
                disc('Gunmetal',at,RIGHT*sg,9.3,5,28,1.2)
                ring('Machined',at+RIGHT*sg*2.5,RIGHT*sg,8.2,.9,24,6)
                block('Gap',at+RIGHT*sg*3,(2.6,1.5,10),.6)
            # Edge latch and the pivot knuckles.
            q = V(motion.pivot(label))
            for h in [520,953]:
                j = V((q.x,q.y,h))
                disc('Steel',j,UP,14,73,16,2)
                disc('Machined',j,UP,9,96,14)
                block('Handle',j+BACK*34-RIGHT*sg*18,(72,46,30),7)
            catch=door_x(x1,942)
            block('Gloss',(catch,sg*791,939),(7,65,66),3)
            disc('Steel',(catch+4,sg*790,942),BACK,17,9,18,2)
            for h in [-22,22]:
                bolt((catch+5,sg*813,942+h),BACK,4)
        else:
            # The upper wing is a continuous pressed sheet aft of the
            # hood seam. A dark return here would coincide with its skin.
            hems=[rows[0],rows[-1]]
            if name=='Fender':
                hems=[rows[0],rows[-1][:start+1],rows[-1][start+len(stations)-1:]]
            for edge in hems:
                # Under the D-pillar the quarter flange rolls forward
                # into the body. A straight inward flange would emerge
                # through the pressed rain channel above the lamp.
                hem=[]
                for p in edge:
                    turn=ease((p.x-4020)/173)*ease((p.z-1095)/81)
                    hem.append(p-V((turn*88,sg*(40-36*turn),8+turn*12)))
                grid('Trim',[edge,hem])
            end = -1 if name=='Fender' else 0
            edge = [row[end] for row in rows]
            grid('Handle',[edge,[p-V((0,sg*109,0)) for p in edge]])
        if name!='Fender':
            seam=spec.FENDER_DOOR if name=='Front door' else spec.DOOR_PAIR
            tube('Gap',[row[0] for row in rows],seam/2,8)
    section('Skirt '+hand,'body',(0,sg*325,-135))
    def rocker(x,t):
        z0 = sill(x)
        z1 = 387 + (x-1400)*.034 + 33*ease((x-1565)/125) - 37*ease((x-2730)/177)
        dy = curve([(0,-55),(.08,2),(.16,21),(.34,26),(.46,26),(.54,14),
                    (.61,12),(.72,18),(.88,12),(.98,9),(1,0)],t)
        z=mix(z0-10+8*ease((x-2340)/690),z1,t)
        return side(door_x(x,z),z,sg,dy)
    for a,b in [(1414,2564),(2564,3206)]:
        section(('Front' if a<1500 else 'Rear')+' door '+hand)
        patch('Trim',rocker,seq(74,a,b),[0,.05,.08,.12,.16,.34,.46,.50,.54,.61,.67,.72,.82,.94,.99,1],RIGHT*sg)
        patch('Satin',lambda x,t:rocker(x,t)+RIGHT*sg*2,seq(48,max(1596,a),min(b,3050)),seq(3,.17,.43),RIGHT*sg)
        tube('Gap',[rocker(x,.988) for x in seq(37,a,b)],2)
    tube('Gap',[rocker(2564,t) for t in seq(14)],2.65)
    for ax,where in [(FRONT,'F'),(REAR,'R')]:
        opening = openings[ax]
        def arch(depth,offset,portion=0):
            join = opening.station(3538,depth) if portion else 0
            a,b = (0,join) if portion<0 else ((join,opening.length) if portion else (0,opening.length))
            steps = {-1:79,1:93,0:172}[portion]
            return [side(*opening.at(s,depth),sg,offset) for s in seq(steps,a,b)]

        for portion in ([-1,1] if ax==REAR else [0]):
            if portion==-1:
                section('Rear door '+hand)
            else:
                section('Arch '+where+hand,'body',(0,sg*379,125))
            # Nearly flat textured face, a narrow rolled edge and a deep
            # return following the wheelhouse. Avoid a round tube highlight.
            moulding=[(70,-68),(70,-6),(69,4),(67,9),(64,10),(53,10.2),
                      (23,7.8),(10,5.4),(4,4.1),(1,2.7),(0,1),(.4,-3)]
            bevels=[arch(depth,d,portion) for depth,d in moulding]
            grid('Trim',bevels,outside=RIGHT*sg)
            for end in [0,-1]:
                path=[row[end] for row in bevels]
                # Fold the 2 mm end cap along the lip. A solid wedge
                # through the section would cut into the liner below.
                step=(path[-1]-path[1]).normalized()*2
                face('Satin',path+[path[1]+step,path[0]+step])
            if portion==1:
                tube('Gap',[row[0]-RIGHT*sg*1.41 for row in bevels[1:]],1.6,7)
        section('Wheelhouse '+where+hand,'body')
        # Recess the liner behind the 70 mm return. Carry it back to
        # the door jamb on a shallow roll, clear of the moving trim.
        liner=[arch(d,w) for d,w in [(67,-30),(67,-68),(69,-75),(70,-84)]]
        rim=liner[-1]
        # Leave room at the inboard shoulder for the turned front tire.
        wall=[V((p.x,sg*(563 if where=='R' else 500),p.z)) for p in rim]
        grid('Liner',liner+[wall])
        face('Shadow',wall,RIGHT*sg)
        # Seat the screws normal to the liner inside the trim return.
        for i in range(8,len(rim)-7,20):
            tangent=rim[i+1]-rim[i-1]
            bolt(rim[i],RIGHT.cross(tangent),5,'Satin')


def body():
    hood_shell()
    fascia_panels()
    for sg,hand in [(-1,'L'),(1,'R')]:
        side_panels(sg,hand)
    section('Underbody','body')
    block('Liner',(2307,0,392),(1868,1425,88),27)
    block('Liner',(1324,0,770),(121,1375,647),43)
    for sg in [-1,1]:
        block('Liner',(2290,sg*687,364),(1837,191,127),32)
        block('Satin',(2300,sg*571,333),(2162,94,88),21)
        block('Trim',(2375,sg*732,407),(2035,92,65),22)
        block('Liner',(3830,sg*708,608),(822,153,279),66)
        # Keep the luggage-side closeout aft of the C-post. The rear
        # aperture and wheel tub form the visible face ahead of the seam.
        block('Satin',(3852,sg*716,983),(607,111,355),34)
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
            (22*t+38*sin(t*pi))*station+30*t**3*station)


def wind(u,t):
    a = abs(u)
    bottom = bonnet(u,1)
    z = mix(bottom.z,1632-21*a*a-17*a**6,t) + 19*sin(t*pi)+262*t**7*(1-t)
    x = mix(bottom.x,1954+72*a**2.35,t) - (11-10*a**3+8*a**22)*sin(t*pi)
    edgez = mix(1104,1594,t) + 19*sin(t*pi)+262*t**7*(1-t)
    edgex = mix(1400,2026,t) - 9*sin(t*pi)
    # The abrupt sweep at the last corner of the hood rounds off into
    # a broad arc across the glass. Keep the cowl, roof rail and the two
    # door openings fixed while spreading the bend inboard of the A-post.
    bow = ease((t-.031)/.226)*(.33+.67*ease((t-.19)/.54))*(1-t)
    x += 130*(a**3.5-a**42)*bow
    z -= 29*(a**3.7-a**34)*bow
    y = glass_y(edgex,edgez)*u
    return V((x,y,z))


# Both jambs taper up from the ends of the cowl to the front header.
# Use a continuous curvature through the shoulder, then turn the upper
# end out to meet the moulding in the roof ditch.
screen_width=Cubic([(0,.926),(.026,.947),(.067,.958),(.134,.959),
                    (.35,.954),(.61,.952),(.746,.957),(.9,.968),(1,.977)],1.18,.085)


def screen_limits(u):
    a=abs(u)
    return .002+.006*a**4+.024*a**17, .87+.024*a**4-.008*a**23


def screen(u,v):
    return wind(u*screen_width(v),mix(*screen_limits(u),v))


glass_edge=Cubic([(.135,.973),(.214,.976),(.366,.98),(.56,.99),
                  (.715,.995),(.82,.99),(.878,.984)],0,0)


def clear_width(v):
    # The lower corners turn behind the parked wipers. The upper
    # corners disappear into the shade band above the visor ends.
    bottom=clamp((.129-v)/.087)
    top=clamp((v-.855)/.076)
    return glass_edge(v)-.034*bottom**3-.043*top**3


def rear_window(u,t):
    # At the glass edge u=.85 the aperture, frit, jamb and roof spoiler
    # all use the same section. Only the white shoulder wraps around the
    # corner. The flat middle of the glass is a shallow cylindrical bow.
    a = abs(u)
    h = -1 if u<0 else 1
    b = min(a/.85,1)
    w = 722*b
    start = fascia(w,tail_top(w),0,True)
    z = mix(start.z,1630-15*b*b,t)+4*sin(t*pi)+142*t**8*(1-t)
    y = mix(start.y,515*b,t)+8*b*sin(t*pi)
    x = mix(start.x,4167-50*b*b,t)+17*sin(t*pi)
    if a>.85:
        v=clamp((a-.85)/.15)
        w=mix(722,1100,v)
        outer=rear_brow(w,tail_top(w))
        # The upper liftgate wraps out to the side of the outer lamp.
        # Its one shut line is also the rear edge of the fixed D-pillar.
        edge_z=mix(1213,1599,t)+7*sin(t*pi)+104*t**8*(1-t)
        edge_x=hatch_x(edge_z)
        xt=hatch_x(1599)
        yt=glass_y(xt,1599)
        x=mix(outer.x,mix(4117,xt,v),t)+mix(17,0,v)*sin(t*pi)
        x+=(edge_x-mix(hatch_x(1213),xt,t))*v
        z=mix(outer.z,1615-6*v-10*v*v,t)+mix(4,7,v)*sin(t*pi)+mix(142,104,v)*t**8*(1-t)
        y=mix(outer.y,mix(515,yt,1-(1-v)**1.33),t)
        y+=mix(8*sin(t*pi),glass_y(edge_x,edge_z)-mix(glass_y(hatch_x(1213),1213),yt,t),v)
    return V((x,h*y,z))


def gate_gap(w,t=0):
    # The outer radius rolls back 2 mm before it meets the inner skin.
    return mix((spec.HATCH_SIDE+2)*ease((w-1041)/59),10,ease((t-.795)/.205))


# The brow of the lid rolls over the glass. The two curves specify the
# fore-aft and vertical offsets from the backlight, in millimetres.
header_run=Cubic([(.64,0),(.785,2.4),(.853,6.6),(.90,16.8),(.935,19.5),
                  (.971,15.4),(1,10)],0,-212)
header_rise=Cubic([(.64,0),(.806,.2),(.853,1.2),(.902,5.9),(.938,5.7),
                   (.971,2.9),(1,0)],0,-104)


@lru_cache(maxsize=256)
def crown_section(t):
    # Bridge the change in curvature from glass to pillar with one
    # transverse section. Leave the roof cut and the outer hem fixed.
    stations=(.69,.75,.807,.872,.916,.951,.98,1)
    section=[rear_window(a,t) for a in stations]
    return [Cubic(list(zip(stations,axis))) for axis in zip(*section)]


def gate_skin(u,t):
    a=abs(u)
    w=722+378*max(0,a-.85)/.15
    p=rear_window(u,t)
    gap=gate_gap(w,t)
    if a>.736 and a<.948 and t>.49:
        q=V([fn(a) for fn in crown_section(t)])
        if u<0:q.y=-q.y
        p=mix(p,q,ease((a-.736)/.067)*ease((.948-a)/.042)*ease((t-.49)/.25))
    # Stretch the roll down into each top corner of the window.
    v=t+.32*(1-t)*ease((a-.59)/.26)
    roll=ease((.982-a)/.132)
    return p+BACK*mix(gap,header_run(v),roll)+UP*(header_rise(v)*roll)


def gate_shoulder(w,t,sg):
    return gate_skin(sg*(.85+.15*(w-722)/378),t)


@lru_cache(maxsize=768)
def apron_rail(w,sg):
    u=(w-858)/242
    # Extend the side hem down to the narrowing end of the lamp gasket.
    start=lamp_crown(u)+5-6.8*ease((u-.82)/.18)
    a,z=lamp_shoulder(u,start)
    base=rear_brow(sg*a,z)+BACK*gate_gap(a)
    end=gate_shoulder(w,0,sg)
    tangent=gate_shoulder(w,.001,sg)-end
    change=tangent*((end.z-base.z)/tangent.z)-(end-base)
    return base,end,change


def gate_apron(w,t,sg):
    base,end,change=apron_rail(w,sg)
    p=mix(base,end,t)+change*t*(t-1)
    if w<906:
        a,z=lamp_shoulder(0,mix(lamp_crown(0)+5,1199,t))
        root,top,bend=apron_rail(858,sg)
        correction=fascia(sg*a,z,0,True)-(mix(root,top,t)+bend*t*(t-1))
        p+=correction*ease((906-w)/48)
    return p


def gate_normal(w,t,sg,apron=False):
    surface=gate_apron if apron else gate_shoulder
    a=surface(min(1100,w+1),t,sg)-surface(max(858 if apron else 722,w-1),t,sg)
    b=surface(w,min(1,t+.001),sg)-surface(w,max(0,t-.001),sg)
    n=a.cross(b).normalized()*sg
    # Keep the tangent of the centre panel at the inner end of the
    # lamp shelf, then roll across the new corner in one light band.
    blend=ease((w-858)/28) if apron else max(ease((w-858)/28),ease(t/.13))
    if blend==1:return n
    lower=brow_normal(sg*w,tail_top(w)).normalized()
    return mix(lower,n,blend).normalized()


def gate_fold(path,ts,sg):
    # The outer sheet curls in around the inner pressing. Its dark
    # edge moves with the lid, uncovering the body-colour water channel.
    def row(x,w):
        def inward(t):
            turn=ease((t-.69)/.29)
            return mix(-RIGHT*sg,-UP,turn)*(1-.48*turn)
        return [p+BACK*x+inward(t)*w for p,t in zip(path,ts)]
    rows=[path,row(-1.1,.4),row(-1.9,1.4),row(-2.2,3),row(-2,8),row(-1.1,11)]
    grid('Crystal White Pearl',rows,outside=BACK)
    grid('Gap',[row(-2,4),row(-6.4,5)])
    tube('Reveal',row(-4,1.75),2.43,10)
    return rows[-1]


def gate_lining(p,s,t,sg):
    # Form the return beneath the rear light shelf and taper it before
    # it passes the strut clevis. The inner edge follows the rear glass.
    edge=ease((s-.32)/.68)
    corner=ease((t-.65)/.35)
    depth=mix(31,1,edge)*(1-corner)
    span=mix(15,21,edge)*(1-corner)
    return p-BACK*depth-RIGHT*(sg*span)-UP*(8-2*corner)


def roof(u,t):
    p = mix(wind(u,1),rear_window(u,1),t)
    # Carry the roof crown along the rail instead of letting the roof
    # slope down over the rear door. Roll the outer edge into the pillars.
    arch=pow(max(0,sin(t*pi)),.82)
    bow=curve([(0,0),(.12,7),(.33,12),(.54,16),(.70,20),(.82,16),(.94,9),(1,0)],t)
    corner=curve([(0,0),(.24,6),(.61,8),(.79,13),(.92,11),(1,0)],t)
    p.z+=(51+15*u*u-5*abs(u)**7)*arch+bow+corner*u*u
    edge=mix(wind(1,1),rear_window(1,1),t)
    edge.z+=61*arch+bow+corner
    p.y+=(glass_y(edge.x,edge.z)-edge.y)*u
    return p


def roof_cut(u):
    # The front edge of the gate cap is almost straight. The bowed top
    # of the backlight is farther aft, particularly above the hinges.
    first=1954+72*abs(u)**2.35
    return (hatch_x(1599)-first)/(rear_window(u,1).x-first)


def header_edge(u):
    return roof(u,roof_cut(u))


def gate_cap(us):
    # The strip between the rain gutter and the rear glass is part of
    # the lid. Close its leading edge and the underside of the pressing.
    start=[header_edge(u)+BACK*7 for u in us]
    end=[gate_skin(u,1) for u in us]
    rows=[[mix(a,b,t)+UP*(sin(pi*t)*4*(1-u**8)) for u,a,b in zip(us,start,end)]
          for t in seq(12)]
    inner=[[p-UP*mix(6,13,(1-u**8)*v)+BACK*2 for u,p in zip(us,row)]
           for row,v in zip(rows,seq(12))]
    grid('Crystal White Pearl',inner,outside=-UP)
    grid('Crystal White Pearl',[rows[0],inner[0]],outside=-BACK)
    grid('Trim',[rows[-1],inner[-1]],outside=BACK)
    for i in [0,-1]:
        grid('Crystal White Pearl',[[row[i] for row in rows],[row[i] for row in inner]])
    tube('Reveal',[p-BACK*1.95-UP*2.44 for p in rows[0]],1.87,12)
    return rows


def gate_cut(u):
    # Trim the sheet to an elliptical opening. Only the cut changes
    # here. The highlights follow the same surface across the corner.
    a=min(abs(u),.85)
    turn=sqrt(max(0,1-clamp((a-.744)/.106)**2))
    return .753+.011*(1-(a/.85)**4)+.089*turn


def gate_header(u,t):
    return gate_skin(u,mix(1,gate_cut(u),t))


def gate_paint(across,ts,shoulders):
    """One connected quad mesh from the roof down both pillars."""
    border=[.744+.106*sin(t*pi/2) for t in seq(14)]
    cap=[-u for u in reversed(border[1:])]+seq(66,-.744,.744)+border[1:]
    sides=[.85+.15*(w-722)/378 for w in across[1:]]
    us=[-u for u in reversed(sides)]+cap+sides
    rows=gate_cap(us)
    # The top row and the two long edges have shared vertex indices.
    # Stop at the glass and continue just the two painted shoulders.
    rows.extend([[gate_header(u,t) for u in us] for t in seq(18)[1:]])
    points,faces,normals=[],[],[]
    def connect(row,previous,highlights=None):
        ids=range(len(points),len(points)+len(row))
        points.extend(row)
        normals.extend(highlights if highlights else [None]*len(row))
        if previous:
            faces.extend((ids[i-1],ids[i],previous[i],previous[i-1]) for i in range(1,len(row)))
        return ids
    last=None
    for row in rows:
        last=connect(row,last)
    for sg in (-1,1):
        edge=last[-len(across):] if sg==1 else last[:len(across)]
        for t,row in reversed(list(zip(ts,shoulders[sg]))):
            if t>=.753:continue
            highlights=[gate_normal(w,t,sg) for w in across] if t<.69 else None
            edge=connect(row[::sg],edge,highlights[::sg] if highlights else None)
    mesh('Crystal White Pearl',points,faces,normals=normals)
    lip=rows[-1][len(sides):-len(sides)]
    grid('Ceramic',[lip,[rear_window(u,gate_cut(u))-UP*4 for u in cap]])


def side_glass(x,z,sg,d=0):
    return V((x,sg*(glass_y(x,z)+d),z))


def glazing():
    section('Roof panel','body',(0,0,712))
    # Factory solid roof, matching the Base Plus configuration.
    def fixed(u,t):
        return roof(u,t*roof_cut(u))
    patch('Crystal White Pearl',fixed,seq(108,-1,1),68,UP)
    patch('Headliner',lambda u,t:fixed(u,t)-UP*41-BACK*(49*ease((t-.86)/.14)),
          seq(36,-1,1),43,-UP)
    # Bend the front of the roof ditch towards the glass. The same
    # profile carries the painted lip and the flush black moulding.
    def channel(t):
        return .907+.052*(1-clamp(t/.095))**1.5
    for sg in [-1,1]:
        tube('Satin',[fixed(sg*channel(t),t)-UP*1.8 for t in seq(90)],
             [3.1+1.1*(1-ease(t/.081)) for t in seq(90)],10)
        tube('Crystal White Pearl',[fixed(sg*(channel(t)+.014),t)-UP*3
                                     for t in seq(90)],4.1,10)
        tube('Crystal White Pearl',[roof(sg,t)-UP*3-RIGHT*sg*2 for t in seq(68)],4,12)
        tube('Headliner',[roof(sg,t)-UP*37-RIGHT*sg*31 for t in seq(68,0,.965)],20,10)
        for v in [.172,.346,.521,.697]:
            tube('Crystal White Pearl',[roof(sg*v,t)-UP*5 for t in seq(56,.29,.91)],6.3,9)
    # Roof-mounted antenna. The shell flares out to a gasket at its
    # base and has a rounded spine when viewed directly from behind.
    def fin(nose,tail,h,t):
        ring=[]
        for u,v in circle(1,48):
            x=mix(nose,tail,(1+u)*.5)
            r=roof(0,(x-1954)/(4167-1954))
            ring.append(V((x,h*v*(1+.18*u),mix(r.z-5,spec.ANTENNA_HEIGHT,t))))
        return ring
    antenna=[fin(*s) for s in [(3731,3944,36,0),(3729,3946,37.5,.10),(3732,3944,36,.13),
                               (3744,3942,31,.20),(3764,3940,24.5,.34),(3787,3938,18.5,.50),
                               (3812,3937,13.5,.67),(3834,3936,9.8,.82),(3850,3935,7.4,.93),
                               (3862,3933,5.6,.985),(3872,3930,3.6,1)]]
    grid('Rubber',antenna[:2],True)
    grid('Grip',antenna[1:],True)
    face('Grip',antenna[-1],UP,True)
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Roof rail '+hand,'body',(0,sg*142,938))
        # The rear feet sit entirely ahead of the roof cut, including
        # the rubber gasket under the end of the optional rail.
        end=roof_cut(.871)-.021
        stations=seq(68,.071,end)
        height=spec.RAIL_HEIGHT-13-max(roof(sg*.871,t).z for t in stations)
        def foot(t):
            p = roof(sg*.871,t)
            lift = min(ease((t-.071)/.128),ease((end-t)/.113))
            return p + UP*mix(-8,height,lift)
        rails = [foot(t) for t in stations]
        # Low oval extrusions with shaped, tapered end feet.
        rail_rows=[[p+V((0,y,z)) for y,z in circle(24,21,13)] for p in rails]
        grid('Trim',rail_rows,True)
        for k in (0,-1):
            face('Trim',rail_rows[k])
        tube('Gunmetal',[p+RIGHT*sg*18+UP*7 for p in rails],1.8,7)
        for a,b in [(.066,.216),(.491,.526),(end-.13,end+.006)]:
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
    # The aperture, ceramic frit and clear glass share vertices on
    # their boundaries. There is no glass beneath the painted A pillars.
    us=seq(84,-1,1)
    vs=seq(45,.042,.931)
    facing=(-1,0,1)
    # Land the lower edge on the cowl's existing transverse rail.
    def cut(v):
        return mix(.99,clear_width(v),clamp(v/.042))
    def glass(u,v):
        return screen(u*cut(v),v)
    patch('Windshield',glass,us,vs,facing)
    for lo,hi in [(0,.042),(.931,1)]:
        patch('Ceramic',glass,us,seq(6,lo,hi),facing)
    full_v=seq(6,0,.042)[:-1]+vs+seq(6,.931,1)[1:]
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Windshield')
        patch('Ceramic',lambda u,v:screen(sg*mix(cut(v),1,u),v),9,full_v,facing)
        tube('Rubber',[screen(sg,v) for v in full_v],2.1,8)
        section('Pillars '+hand,'body',(0,sg*391,373))
        def jamb(u,v):
            a=screen_width(v)
            return wind(sg*mix(a,1,u),mix(*screen_limits(1),v))
        patch('Crystal White Pearl',jamb,14,full_v,facing)
        # Recess the foam edge behind the tapered moulding, including
        # where it meets the headlining at the corner of the glass.
        tube('Headliner',[wind(sg,t)+V((22,-sg*14,-17)) for t in seq(53)],13,12)
    # Both transverse reveals and the jambs meet on shared rails. No
    # dark extrusion down the middle of the body-colour front pillars.
    for upper,assembly in [(0,'Cowl'),(1,'Roof panel')]:
        section(assembly)
        a=screen_width(upper)
        inner=cut(upper)
        full_u=seq(9,-1,-inner)[:-1]+seq(84,-inner,inner)+seq(9,inner,1)[1:]
        def reveal(u,v):
            return wind(u*a,mix(screen_limits(u)[upper],upper,v))
        patch('Crystal White Pearl' if upper else 'Duct resin',reveal,full_u,14,facing)
        if not upper:
            # Roll the black cowl up over the lower windshield reveal.
            # Close the seam in front of the ceramic border at both ends.
            tube('Rubber',[screen(u,0) for u in full_u],3.35,8)
            edge=[wind(u*a,0) for u in full_u]
            grid('Duct resin',[edge,[p+V((7,0,-26)) for p in edge]])
        if upper:
            tube('Rubber',[screen(u,1) for u in full_u],1.9,8)
            # Flared end of the roof ditch moulding against the header.
            for sg in [-1,1]:
                rows=[]
                for t in seq(17):
                    center=channel(0)+.003*t
                    width=.007+.0075*t
                    rows.append([reveal(sg*(center+width*j)/a,1-t)+UP*h
                                 for j,h in [(-1,-1),(-1,1),(-.82,2),
                                             (.82,2),(1,1),(1,-1)]])
                grid('Satin',rows)
        for sg,hand in [(-1,'L'),(1,'R')]:
            section('Pillars '+hand)
            patch('Crystal White Pearl',lambda u,v:wind(sg*mix(a,1,u),
                  mix(screen_limits(1)[upper],upper,v)),14,14,facing)
    section('Windshield')
    # Shaded adhesive pad behind the mirror stem, between the two optics.
    patch('Blackout',lambda u,v:screen(u*(.044+.054*v),.798+.128*v)+V((1,0,-2)),
          seq(21,-1,1),8,facing)
    section('Liftgate')
    patch('Rear tint',rear_window,seq(128,-.85,.85),seq(38,0,.901),(1,0,1))
    inset = V((-1.65,0,-1.55))
    # Bonded ceramic edge is below the glass. Its rounded corners blend
    # into the upper shade strip and the broad, curved lower surround.
    for sg in [-1,1]:
        def margin(t):
            return (.768-.122*(1-sqrt(1-clamp(1-t/.191)**2))
                    -.093*(1-sqrt(1-clamp((t-.619)/.167)**2)))
        patch('Ceramic',lambda u,t:rear_window(sg*mix(margin(t),.85,u),t)+BACK*1.9,9,seq(73,0,.878),BACK)
        lip=[rear_window(sg*.85,t) for t in seq(52,0,.896)]
        tube('Rubber',lip,4.5,9)
        tube('Ceramic',[p+BACK*2 for p in lip],2.4,7)
        inner=[p-BACK*45-RIGHT*sg*25-UP*9 for p in lip]
        grid('Trim',[lip,inner])
        tube('Garnish',inner,16,12)
        tube('Copper',[rear_window(sg*(margin(t)-.003),t)+inset*.8 for t in seq(31,.12,.832)],1.1,6)
    for t in seq(12,.149,.766):
        # Horizontal heater conductors follow constant world-height lines.
        def conductor(u):
            a=rear_window(u,0).z
            b=rear_window(u,1).z
            return rear_window(u,clamp((mix(1143,1614,t)-a)/(b-a)))+inset*.58
        tube('Heater',[conductor(u) for u in seq(53,-.783,.783)],.238,6)
    for t0,t1 in [(0,.052),(.780,.906)]:
        patch('Ceramic',lambda u,t:rear_window(u,t)+BACK*1.4,seq(84,-.85,.85),seq(7,t0,t1),BACK)
    tube('Rubber',[rear_window(u,0) for u in seq(128,-.85,.85)],3.3,8)
    # The header carries the hinge leaves and harness grommets. Its
    # formed underside stays above the body seal throughout the swing.
    grid('Grip',[[rear_window(u,t)-BACK*dx-UP*dz for u in seq(66,-.842,.842)]
                 for t,dx,dz in [(.819,12,11),(.846,18,21),(.869,25,30),(.896,30,39),
                              (.938,28,46),(.958,24,46),(.989,10,41),(1,3,16)]])
    tube('Garnish',[rear_window(u,.819)-BACK*11-UP*13 for u in seq(55,-.822,.822)],9,11)
    # The pillar hems, inside skin and outer pressing share every
    # station from the top of the lamp to the hinge line.
    across=seq(21,722,858)[:-1]+seq(61,858,1100)
    ts=seq(34,0,.753)[:-1]+seq(18,.753,1)
    shoulders={sg:[[gate_shoulder(w,t,sg) for w in across] for t in ts] for sg in (-1,1)}
    gate_paint(across,ts,shoulders)
    for sg in (-1,1):
        shoulder=shoulders[sg]
        sill=[ring[-1] for ring in shoulder]
        edge=gate_fold(sill,ts,sg)
        back=[[gate_lining(p,(w-858)/242,t,sg) for p,w in zip(row,across)]
              for row,t in zip(shoulder,ts)]
        grid('Crystal White Pearl',back,outside=-BACK)
        grid('Satin',[edge,[row[-1] for row in back]])
        grid('Trim',[[row[0] for row in shoulder],[row[0] for row in back]])
        grid('Crystal White Pearl',[shoulder[-1],back[-1]])
        # Matching clevis pins. Viewer computes the telescoping shaft between them.
        p=V(spec.handed(spec.STAY_EYE,sg))
        # The clevis bolts to the return just inside the lamp shelf.
        # Recess the base, then step out to the cylinder's spherical eye.
        block('Garnish',p+BACK*26-RIGHT*sg*15,(14,36,46),5)
        block('Garnish',p+BACK*11-RIGHT*sg*15,(29,8,25),3)
        disc('Cast',p-RIGHT*sg*8,RIGHT,6.5,19,20,1.2)
        oval('Trim',p,(10,10,10))
    # The brake lamp follows the roll of the same painted sheet.
    def third(u,t):
        return gate_header(u*(.338-.049*t),.152+.69*t)+BACK*4+UP*1
    patch('Red lens',third,seq(54,-1,1),8,BACK)
    grid('Gap',[[third(u,t) for u in seq(49,-1,1)] for t in [.95,1.08]])
    for i in range(17):
        p=third(i/8.7-.922,.44)
        block('Red lens',p,(6,19,9),2,rot=(0,.32,0))
    tube('Ruby',[third(u,.08)+BACK*2 for u in seq(28,-.988,.988)],2.6,8)
    block('Gloss',third(.68,.77)+BACK*3,(11,32,6),2)
    disc('Trim',third(.68,.78)+BACK*9,BACK,3,4,10)


def mirror(sg,hand):
    section('Front door '+hand)
    # Two-stage base is secured to the door below the triangular quarterlight.
    mount = [(1568,1040),(1583,1022),(1680,1037),(1692,1068),(1672,1109),(1630,1110),(1587,1085)]
    shape = rounded(mount,16)
    base=[side(x,z,sg,3) for x,z in shape]
    offset=V((12,sg*34,9))
    slab('Satin',[p-RIGHT*sg*11 for p in base],offset)
    root = V((1674,sg*850,1064))
    # The pedestal tapers from its door gasket to the folding pivot.
    stem=[]
    for x,y,z,w,depth in [(1624,831,1052,51,36),(1629,862,1058,53,38),
                            (1643,891,1072,49,35),(1662,907,1099,43,29),
                            (1687,916,1124,42,32),(1697,917,1135,45,35)]:
        stem.append([V((x+w*u,sg*(y+depth*v),z-12*v)) for u,v in circle(1,28)])
    grid('Satin',stem,True)
    face('Satin',stem[0],-UP)
    face('Satin',stem[-1],UP)
    disc('Gloss',(1697,sg*917,1125),UP,37,10,24,3)
    c=V((1729,sg*920.10,1176))
    def local(x,y,z):
        return c+V((x+.23*y,sg*(y-.1*x),z-.069*y))
    # Molded cap, lower shell, split line, convex mirror and retaining lip.
    profile=rounded([(-98,-56),(-89,57),(-57,81),(58,66),(101,49),
                     (108,2),(101,-44),(82,-69),(-71,-67)],[32,22,26,28,21,30,18,17,25],6)
    def row(x,r):
        return [local(x,y*r,z*r) for y,z in profile]
    rings=[row(x,r) for x,r in [(-84,.052),(-82,.25),(-77,.49),(-66,.71),(-47,.91),
                                (-31,.98),(-6,1),(24,1.013),(53,1),(59,.973),(55,.922),(47,.901)]]
    # Connected rings keep the highlight continuous across the cap.
    grid('Mirror cap',rings[:9],True)
    grid('Trim',rings[8:],True)
    face('Mirror cap',rings[0],-BACK)
    face('Gloss',rings[-1],BACK)
    tube('Rubber',row(47,.862),4,7,True)
    grid('Mirror glass',[row(55-7.8*r*r,r) for r in seq(8,.001,.867)],True,outside=BACK)
    block('Trim',root,(48,41,51),11)


def rear_door_jamb(sg):
    """Painted door aperture and pinch-weld, fixed to the rear wheel tub."""
    # Below the belt line, the door wraps around the arch, leaving the
    # inner steel pressing behind it. Meet the actual liner at its cut.
    opening=openings[REAR]
    end=opening.station(3538,70)
    arch=[opening.at(t,70) for t in seq(106,0,end)]
    limit=[(z,x) for x,z in arch]
    stations=[(440,3094),(516,3108),(690,3122),(790,3137),(914,3166),
              (1011,3207),(1104,3262),(1164,3307),(1208,3357)]
    widths=[(440,700),(681,698),(950,697),(1105,697),(1208,691)]
    def frame(z,u):
        x=curve(stations,z)
        w=curve(widths,z)
        join=curve(limit,z)
        # A rounded door stop flows into a shallow stamped channel,
        # with a raised flange returning towards the exterior seam.
        dx=max(1,join-x)
        v=ease((dx-8)/176)
        d=curve([(0,0),(.06,12),(.13,18),(.35,20),(.55,19),
                 (.71,32),(.89,35),(1,40)],u)
        return V((mix(x,join,u),sg*(w+d*(.47+.53*v)),z))
    zs=sorted(set(seq(64,440,1208)+[p[1] for p in arch if p[1]>440]))
    rows=[[frame(z,u) for u in seq(28)] for z in zs]
    grid('Crystal White Pearl',rows,outside=RIGHT*sg)
    # Fold the return toward the steel, clear of the curved liner.
    # A vertical drop shows through as a white stripe inside the arch.
    outside=[r[-1] for r in rows]
    grid('Crystal White Pearl',[outside,[p+V((-3,-sg*19,3)) for p in outside]])
    reveal=[]
    for z in zs:
        p=frame(z,0)
        reveal.append([p+V((a,b*sg,0)) for a,b in
                       [(4,-44),(-8,-29),(-14,-19),(-13,-6),(-9,-2),(1,1)]])
    grid('Dash grain',reveal,outside=-BACK)
    tube('Weatherstrip',[r[3] for r in reveal],9,10)
    tube('Garnish',[r[4]+RIGHT*sg*3 for r in reveal],3.2,8)
    # Striker plate, recessed screws and the two door-stop buffers.
    striker=frame(938,.744)
    block('Handle',striker,(49,9,76),4)
    for z in (-27,27):
        disc('Gunmetal',striker+V((5,5*sg,z)),sg*RIGHT,6,4,17,1)
        disc('Cast',striker+V((5,7*sg,z)),sg*RIGHT,4,2,13,1)
    pipe('Steel',[striker+V((x,sg*y,z)) for x,y,z in
                 [(-5,3,-17),(-5,31,-17),(-5,34,0),(-5,31,17),(-5,3,17)]],5,10)
    for z in (776,1026):
        p=frame(z,.31)
        disc('Trim',p,RIGHT*sg,10,8,18,2)
        disc('Satin',p+RIGHT*sg*5,RIGHT*sg,7,5,16,1)
    # Wrap the recess back onto the quarter return and continue the
    # hem under the triangular window without a gap to the liner.
    grid('Crystal White Pearl',[rows[-1],[p+V((0,sg*4,7)) for p in rows[-1]],
                               [p+V((-9,sg*12,20)) for p in rows[-1]]],outside=RIGHT*sg)
    edge=[r[-1] for r in rows if r[-1].z>=limit[-1][0]]
    grid('Crystal White Pearl',[edge,[p+V((-2,19*sg,0)) for p in edge],
                               [p+V((1,58*sg,0)) for p in edge]],outside=-BACK)
    arch_return=[V((x,sg*736,z)) for x,z in arch if z>438]
    grid('Liner',[arch_return,[p+V((0,-sg*106,-4)) for p in arch_return],
                  [p+V((0,-sg*176,-10)) for p in arch_return]],outside=-UP)
    tube('Trim',arch_return,6,8)
    # Carry the same seal around the lower corner and back along the
    # threshold. Moulded scuff trim sits inboard of the painted step.
    run=[(2570,450),(2734,450),(2940,450),(3033,452),(3070,456),
         (3093,474),(3109,513)]
    grid('Crystal White Pearl',[[V((x,sg*y,z+h)) for y,h in
          [(690,-28),(705,-5),(725,-6),(735,-11),(744,-38),(738,-73),
           (729,-86),(700,-91)]] for x,z in spline(run,5)],outside=RIGHT*sg)
    pipe('Weatherstrip',[(x,sg*699,z) for x,z in run],9,10)
    block('Trim',(2840,sg*684,441),(501,59,28),13)


def rear_restraint(sg):
    """Fixed quarter-panel return and belt, independent of the folding seat."""
    inward=-RIGHT*sg
    def point(x,y,z):
        return V((x,sg*y,z))
    # The lower lip of the C-pillar curls in to form a slot for the
    # webbing. A continuous upper trim ties the sill and headliner together.
    shoulder=[(3323,690,1133),(3351,661,1229),(3427,650,1322),
              (3468,631,1430),(3511,606,1511),(3516,584,1578)]
    spans=[]
    for x,y,z in spline(shoulder,5):
        # The bottom of the felt curls into the pillar underneath the
        # painted flange. Only the upper end extends out to the glass.
        base=1-ease((z-1154)/219)
        lining=ease((z-1214)/129)
        run=3538-x
        spans.append([point(x+run*u+dx,y+dy,z+dz) for u,dx,dy,dz in
               [(0,11,6+60*lining,-45*base),(0,0,5+26*lining,-22*base),(0,2,4+3*lining,-6*base),
                (.1,0,0,0),(.34,0,-5,0),(.78,0,-1,0),(1,35,11,0),
                (1,59,15+16*lining,0),(1,62,20+41*lining,0)]])
    grid('Roof felt',spans,outside=inward)
    face('Headliner',spans[0],-UP)
    tube('Headliner',[r[2] for r in spans],2.7,8)
    # Lower dark moulding between the door aperture and the seat shell.
    ribs=[]
    for x,y,z in spline([(3114,676,531),(3128,675,720),(3163,675,869),
                          (3211,674,1016),(3311,674,1156),(3355,682,1245)],5):
        ribs.append([point(mix(x,3538,f),y+dy,z) for f,dy in
                     [(0,13),(.018,8),(.054,5),(.17,-1),(.54,-3),(.9,5),(1,9)]])
    grid('Dash grain',ribs,outside=inward)
    tube('Garnish',[r[2] for r in ribs],4,8)
    # These are unlatched three-point belts. The far edge of the strap
    # is wrapped around the guide, then descends beside the cushion.
    guide=point(3363,644,1217)
    disc('Garnish',guide,inward,27,38,28,4)
    disc('Roof felt',guide+inward*17,inward,34,26,29,8)
    block('Instrument',point(3351,640,1189),(64,26,22),9,(0,.429,0))
    centres=spline([(3378,659,1211),(3351,640,1189),(3326,639,1160),
                    (3146,638,857),(3129,637,823),(3120,635,779),
                    (3207,675,665),(3257,694,642)],5)
    rows=[]
    for i,(x,y,z) in enumerate(centres):
        tangent=centres[min(i+1,len(centres)-1)]-centres[max(0,i-1)]
        w=V((-tangent.z,0,tangent.x)).normalized()
        rows.append([point(x,y+dy,z)+w*dx for dx,dy in
                     [(-23,1),(-22,-.4),(-18,-.8),(0,-1.2),(18,-.8),(22,-.4),(23,1)]])
    grid('Seat binding',rows,outside=inward)
    for i in (1,-2):
        tube('Garnish',[r[i] for r in rows],.86,6)
    # Parked tongue and lower anchor.
    buckle=point(3132,635,828)
    block('Trim',buckle,(65,20,24),6,(0,.375,0))
    block('Steel',buckle+point(-16,-4,-26),(31,8,43),3,(0,.475,0))
    block('Vent black',buckle+point(-20,-4,-35),(19,9,14),2,(0,.475,0))
    disc('Garnish',point(3257,694,642),inward,24,27,20,3)
    bolt(point(3257,675,642),inward,9)


def restraint(rail,sg):
    """Mount the shoulder guide on the same curved rail as the door seals."""
    inward=-RIGHT*sg
    x=rail[0].x
    at=lambda z:V((curve([(p.z,p.x) for p in rail],z),
                   curve([(p.z,p.y) for p in rail],z),z))
    # Garnish follows the pillar right up into the headliner. Webbing
    # passes through a small slot below the sliding upper anchor.
    profile=rounded([(-34,5),(34,5),(34,36),(-34,36)],9,4)
    grid('Satin',[[p+BACK*dx+inward*dy for dx,dy in profile] for p in rail],True)
    guide=at(1351)+inward*35
    disc('Trim',guide,inward,22,13,22,3)
    bolt(guide+inward*7,inward,6)
    pipe('Rubber',[guide+V((dx,dy*sg,dz)) for dx,dy,dz in
                   [(-19,-3,-2),(-24,-11,-24),(24,-11,-24),(19,-3,-2)]],5,8)
    # Keep the strap on the pillar trim, clear of the shoulder bolster
    # and the path of the seat as it travels on the two runners.
    path=[guide+inward*8-UP*24,at(1099)+inward*39,
          at(892)+inward*42,at(624)+inward*45,at(487)+inward*56]
    grid('Seat binding',[[p-BACK*21,p+BACK*21] for p in path],outside=inward)
    for s in (-1,1):tube('Garnish',[p+BACK*20*s for p in path],1,5)
    block('Trim',path[2],(68,23,49),6)
    block('Steel',path[2]-BACK*34+inward*8,(30,7,22),3)
    block('Trim',(x,sg*659,492),(69,53,89),16)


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
        if x>=4036:
            edge=quarter_side(x,belt(x),sg)
            z=mix(edge.z,topline(edge.x),v)
            p=side_glass(edge.x,z,sg,d)
            p.y+=(edge.y-sg*glass_y(edge.x,edge.z))*(1-ease(v))
            return p
        return side_glass(k,mix(belt(k),topline(k),v),sg,d)
    def upper(x):
        z = curve([(1442,1116),(1510,1181),(1739,1366),(1944,1498),(2066,1553),
                   (2270,1594),(2577,1616),(2929,1626),(3469,1623),(3665,1615),(3743,1597),
                   (3832,1547),(3926,1470),(4006,1419),(4025,1400),(4034,1383),(4036,1364)],x)
        return min(topline(x)-23,z)
    def lower(x):
        return belt(x)+7+curve([(1442,2),(1550,0),(3370,-2),(3510,2),(3710,28),
                                (3954,77),(4012,93),(4033,104),(4036,118)],x)
    def zfrac(x,fn):
        t=.5
        for _ in range(3):
            ax=sel(x,t)
            t=clamp((fn(ax)-belt(ax))/max(1,topline(ax)-belt(ax)))
        return t
    def sash(x,t,d=0):
        return surface(x,mix(zfrac(x,lower),zfrac(x,upper),t),d)
    section('Pillars '+hand,'body',(0,sg*391,373))
    quarter=quarter_stations(cover_split(True)[0])
    for xs in [seq(22,1400,1442),[x for x in quarter if x>=4036]]:
        levels=seq(19)
        if xs[0]==4036:
            # This is one pressing below and behind the fixed glass.
            # Keep the return on its quarter in the exploded view and
            # quantize both sides of the shared edge in the same mesh.
            section('Quarter '+hand)
            # Follow the curves above and below the fixed pane right up
            # to its end. Both grids share the same vertical stations.
            a,b=zfrac(4036,lower),zfrac(4036,upper)
            levels=seq(11,0,a)+seq(11,b,1)
        rows=[[surface(x,v) for x in xs] for v in levels]
        grid('Crystal White Pearl',rows,outside=RIGHT*sg)
        section('Pillars '+hand)
        def lining(x,t):
            p=surface(x,t,-45)
            # The D-pillar felt stops on the cabin side of the pinch
            # weld, leaving the painted jamb clear with the hatch up.
            corner=ease((x-3992)/49)*ease((p.z-1340)/182)
            return p-BACK*(78*ease((x-3994)/148)+49*corner)-RIGHT*(sg*12*corner)
        patch('Headliner',lining,xs,12,-RIGHT*sg)
    for x0,x1,label in [(1442,2564,'Front door '),(2564,3538,'Rear door '),(3538,4036,'Quarter ')]:
        section('Pillars '+hand)
        xs=seq(round((x1-x0)/17),x0,x1)
        if label=='Quarter ':
            xs=[x for x in quarter if x<=4036]
        for bottom in [False,True]:
            if bottom:
                section(label+hand)
            af = [zfrac(x,lower if bottom else upper) for x in xs]
            def line(t,d):
                return [surface(x,a*t if bottom else mix(a,1,t),d) for a,x in zip(af,xs)]
            grid('Crystal White Pearl',[line(v,0) for v in seq(11 if label=='Quarter ' else 6)],outside=RIGHT*sg)
            if not bottom:
                # The A-pillar already has a formed cabin-side cover.
                # Taper the structural return behind it, away from the
                # face of the felt and flush with the upper door seal.
                def return_edge(t):
                    # Roll back towards the outer skin at the glass
                    # edge so the flange stays behind the felt cover.
                    def depth(x):
                        lip=18*t*(1-ease((x-1836)/145))
                        return -39+lip-22*ease((x-1955)/223)
                    return [surface(x,mix(a,1,t),depth(x))-BACK*(t*48*ease((x-3952)/84))
                            for x,a in zip(xs,af)]
                inner = return_edge(0)
                grid('Headliner',[inner,return_edge(1)],outside=-RIGHT*sg)
                grid('Liner',[line(0,0),inner])
                tube('Rubber',line(0,-38),11)
            else:
                grid('Trim',[line(1,0),line(1,-54)])
        section(label+hand)
        if label=='Quarter ':
            # Fired ceramic on the inside of the fixed quarterlight.
            # The daylight opening has its own curved tip well before
            # the outer extrusion. The entire pane reflects the sky.
            def aperture(x):
                bottom=curve([(3567,.109),(3690,.143),(3790,.189),(3840,.227),(3889,.322)],x)
                top=curve([(3567,.837),(3650,.817),(3715,.798),(3785,.685),(3840,.514),(3889,.322)],x)
                return bottom,top
            window_xs=seq(30,3567,3840)+seq(10,3840,3889)[1:]
            for edge in [0,1]:
                patch('Blackout',lambda x,t:sash(x,mix(edge,aperture(x)[edge],t),-7),
                      window_xs,7,RIGHT*sg)
            patch('Blackout',lambda x,t:sash(x,t,-7),seq(20,3889,4035),16,RIGHT*sg)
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
            end=x+({2564:59,3538:57}.get(x,10)*w)
            patch('Ceramic',lambda a,v:sash(a,v,6),seq(5,x,end),21,RIGHT*sg)
            patch('Satin',lambda a,v:sash(a,v,-29),seq(3,x,end),14,-RIGHT*sg)
            tube('Rubber',[sash(end,t,2) for t in seq(21)],5.4)
            start=[sash(x,t,9) for t in seq(21)]
            tube('Gap',start,spec.PILLAR_COVERS/2 if x==2564 else 2.1,7)
            grid('Satin',[start,[p-RIGHT*sg*39 for p in start]])
        if label!='Quarter ':
            # The upper run is attached to the sash, so opening a window
            # leaves the weatherstrip in the door frame.
            grid('Satin',[[sash(x,1,d)-UP*h for x in xs]
                          for d,h in [(-6,4),(-9,26),(-23,30),(-39,28),(-41,7)]])
        if label=='Front door ':
            patch('Side tint',lambda x,v:sash(x,v,-3),seq(19,1447,1662),18,RIGHT*sg)
            tube('Gloss',[sash(1661,v,1) for v in seq(17)],10)
            x0=1611
        if label!='Quarter ':
            section(label.split()[0]+' window '+hand,'body',(0,sg*660,315))
        a,b=x0+(32 if x0==3538 else 51),x1-({4036:3,3538:32}.get(x1,51))
        patch('Side tint' if label.startswith('Front') else 'Rear tint',
              lambda x,v:sash(x,v,-3),seq(34,a,b),25,RIGHT*sg)
        tube('Dark Glass',[sash(x,1,-3) for x in seq(34,a,b)],2.1,6)
    section('Front door '+hand)
    patch('Crystal White Pearl',lambda x,t:surface(x,t),seq(8,1433,1442),seq(3,0,.05),RIGHT*sg)
    tube('Gap',[side(x,belt(x),sg) for x in seq(7,1433,1442)],2.6)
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
            if x==3538:
                rear_restraint(sg)
                section('Wheelhouse R'+hand)
                rear_door_jamb(sg)
            else:
                restraint(pts,sg)
                block('Handle',(x,sg*756,940),(45,24,82),6)
                tube('Steel',[(x,sg*758,918),(x,sg*803,918),(x,sg*803,958),(x,sg*758,958)],5)
    mirror(sg,hand)


def cabin():
    glazing()
    for sg,hand in [(-1,'L'),(1,'R')]:
        windows(sg,hand)

    from interior import interior
    interior()
    from wipers import front_wipers
    front_wipers(screen,scuttle)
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
