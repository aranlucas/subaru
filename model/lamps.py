"""Wrapped fascias, trim, grille, lighting and emblems."""
from geometry import *
from headcase import headcase
from coachwork import bezel_path, bezel_point, clip_scale, fasteners
from coachwork import fascia, tail_top, nose_top, lamp_edge, LAMP_WS, side, side_path, gate_half


def skin(mat, polygon, d, sg=1, back=False, r=0, lip=None, step=18, surface=None):
    """Project a rounded outline onto the curved bumper in horizontal strips."""
    pts = rounded(polygon,r) if r else list(map(V,polygon))
    pts = densify(pts,step,True)
    def f(x,z,h=d):
        return surface(x,z,h) if surface else fascia(x*sg,z,h,back)
    heights = sorted(set(p.y for p in pts))
    # Keep the curved surface flush on either side of the cut line.
    rows = []
    for h in heights:
        coords = [p.x for p in pts if abs(p.y-h)<.00001]
        for a,b in zip(pts,pts[1:]+pts[:1]):
            if (a.y-h)*(b.y-h)<0:
                coords.append(mix(a.x,b.x,(h-a.y)/(b.y-a.y)))
        lo,hi = min(coords),max(coords)
        if hi-lo < .1:
            hi = lo+.1
        rows.append((lo,hi,h))
    n = int(max(hi-lo for lo,hi,h in rows)/step)+1
    grid(mat, [[f(w,h) for w in seq(n,lo,hi)] for lo,hi,h in rows],outside=BACK if back else -BACK)
    if lip is not None:
        grid(lip,[[f(p.x,p.y,l) for p in pts] for l in [max(0,d-32),d]], True)
    return [f(x,z) for x,z in pts]


def strip(mat, path, d, rad, sg=1, back=False, closed=False, surface=None):
    surface = surface or (lambda w,z,h:fascia(w*sg,z,h,back))
    tube(mat,[surface(w,z,d) for w,z in densify(path,11,closed)],rad,8,closed)


def badge(center, normal, width, height, scale=1):
    c = V(center)
    n = V(normal).normalized()
    right = UP.cross(n).normalized()
    vertical=n.cross(right).normalized()
    def p(u,v,h):
        return c+right*(width*u)+vertical*(height*v)+n*h
    size = width*.029
    # Fit the gasket, enamel and polished stars to one tilted surface.
    # The rear flange extends into the painted recess on the liftgate.
    grid('Gloss',[[p(u,v,h) for u,v in circle(r,64)]
                  for r,h in [(.422,-34),(.49,-26),(.531,-10),(.529,size*1.9),(.45,size*2.1)]],True)
    def enamel(u,v,offset=0):
        return p(u,v,size*(1+3.76*sqrt(max(0,1-(u*u+v*v)/(.492**2))))+offset)
    grid('Blue',[[enamel(u,v) for u,v in circle(.492*sin(a),64)]
                 for a in seq(24,.0001,pi/2)],True,outside=n)
    for a,mat,th in [(0.506,'Chrome',1.15),(.467,'Steel',.36)]:
        tube(mat,[p(u,v,size*2.1) for u,v in circle(a,58)],size*th,9,True)
    # Six-star Pleiades pattern with polished points.
    for x,z,r in [(-.19,.109,.222),(.15,.212,.079),(.298,.012,.088),
                  (.045,-.026,.092),(.156,-.226,.094),(-.104,-.212,.085)]:
        pts = [(r,0),(.169*r,.151*r),(0,r*1.04),(-.169*r,.151*r),(-r,0),
               (-.169*r,-.151*r),(0,-r*1.04),(.169*r,-.151*r)]
        # Polished bevels on each star catch the softbox separately.
        rim=[enamel(x+u,z+v,.58) for u,v in pts]
        cap=enamel(x,z,size*.72)
        for j in range(8):
            face('Brightwork' if j%2 else 'White',[rim[j-1],rim[j],cap],n)
    for z,left,right_x in [(.111,-.43,.212),(.004,.081,.39),(-.213,-.23,.28)]:
        tube('Brightwork',[enamel(u,z,.69) for u in seq(24,left,right_x)],width*.00325,6)


def grille():
    section('Grille','body',(-1025,0,52),'frontBumper')
    outer = [(-478,909),(-424,989),(0,997),(424,989),(478,909),(391,676),
             (347,643),(0,640),(-347,643),(-391,676)]
    # Extrude a hollow grille frame. The louvres have a front edge and
    # a shadowed return, so the fins behind them are visible at grazing angles.
    profile=densify(rounded(outer,[17,34,8,34,17,39,32,12,32,39],10),11,True)
    def rim(scale,depth):
        return [fascia(p.x*scale,826+(p.y-826)*(1+(scale-1)*2.025),depth) for p in profile]
    for mat,points in [
        ('Trim',[(.986,-22),(1,1),(1,8),(.989,13)]),
        ('Frame chrome',[(.989,13),(.979,16),(.945,17),(.929,14)]),
        ('Air guide',[(.929,14),(.917,10),(.901,3),(.872,-27)])]:
        grid(mat,[rim(*p) for p in points],True,outside=-BACK)
    tube('Gap',rim(1,6),3.1,8,True)
    tube('Frame chrome',rim(.981,16),1.6,7,True)
    tube('Smoked chrome',rim(.918,10),2,7,True)
    # Upper insert under the latch, with a real open area behind the bars.
    skin('Air guide',[(-408,975),(408,975),(451,916),(423,888),(0,832),(-425,888),(-451,916)],2,r=19)
    # The folded surround meets the shroud above the condenser.
    grid('Air guide',[rim(.917,5),rim(.887,-9),rim(.835,-39)],True,outside=-BACK)
    for j in range(6):
        z=695+j*33.1
        w=361+j*12.4
        def bar(u,h,d):
            rise=14*(abs(u)/385)**1.53
            return fascia(u,z+h+rise,d)
        # A raised rectangular detent interrupts each bright edge. Its
        # shallow ramp is part of the louvre, including the lower return.
        tabs=[82+5*j,172+6*j,276+6*j]
        stations=sorted(set(seq(52,0,w)+[x+dx for x in tabs for dx in [-23,-17,-12,12,17,23]]))
        span=[-x for x in reversed(stations[1:])]+stations
        def fin(x,h,d,offset):
            gap=min(abs(abs(x)-tab) for tab in tabs)
            step=1-ease((gap-12)/11)
            return bar(x,h+offset*step,d+step*2)
        grid('Slat',[[fin(x,h,d,step) for x in span] for h,d,step in [
              (-9,-34,0),(-6,13,0),(-3,19,0),(2,21,5),(5,17,7),(7,-32,4)]],outside=-BACK)
        grid('Louver edge',[[fin(x,h,d,step) for x in span] for h,d,step in
              [(-1,21,0),(.55,21.8,5),(2.5,20.5,6),(3.6,18.8,6)]],outside=-BACK)
    for sg in [-1,1]:
        for k in range(4):
            a=80+k*85
            p=[fascia(sg*(a+(z-690)*(.034+.019*k)),z,-38) for z in seq(19,658,917)]
            grid('Air guide',[[v+V((d,b,0)) for d,b in [(-17,-3),(-18,3),(11,5),(11,-5)]]
                         for v in p],True)
        for w in [66,192,337,401]:
            p=fascia(w*sg,962,-32)
            block('Satin',p,(61,39,15),3)
            disc('Trim',p+BACK*18+UP*8,UP,6,3,12)
    # Each clip locks into the horizontal flange at the base of the opening.
    for sg in [-1,1]:
        for w in [83,209,328]:
            p=fascia(w*sg,662,-15)
            block('Satin',p,(32,19,15),3)
            block('Gloss',p-UP*9+BACK*4,(9,15,17),2)
    # One die-formed wing sweeps beneath the badge. Both halves meet
    # on the centreline and the turned ends tuck into the outer frame.
    lower=[(0,816),(44,820),(73,828),(95,841),(114,856),(132,865),
           (225,875),(348,890),(410,897),(431,902)]
    upper=[(0,835),(42,838),(67,849),(85,859),(96,873),(105,895),
           (110,918),(114,932),(118,936),(159,937),(363,941),
           (395,940),(407,934),(420,918),(431,902)]
    ws=sorted(set(seq(60,0,431)+[u for u,z in upper+lower]))
    span=[-u for u in reversed(ws[1:])]+ws
    def wing(u,v,d):
        w=abs(u)
        height=mix(curve(lower,w),curve(upper,w),v)
        depth=mix(d,11+(d-42)*.6,ease((w-180)/251))
        return fascia(u,height,depth+9*ease((191-w)/138))
    # Black injection-moulded carrier sits under the rolled metal lip.
    grid('Gloss',[[wing(u,v,d)-UP*lift for u in span] for v,d,lift in [
         (0,-11,11),(0,34,11),(0,41,6),(0,42,0),(1,39,-3),(1,31,-6),(1,-9,-6)]],outside=-BACK)
    grid('Wing chrome',[[wing(u,v,d) for u in span] for v,d in [
          (0,37),(0,43),(.062,44),(.15,45),(.73,44.5),(.944,43.8),(1,42),(1,33)]],outside=-BACK)
    tube('Frame chrome',[wing(u,.065,44.35) for u in span],1.35,7)
    # A moulded plinth joins the emblem to the angled centre bars.
    grid('Gloss',[[V((x,y,892+z)) for y,z in circle(r,64,r*.542)]
                  for x,r in [(124,98),(87,105),(47,105),(34,101),(24,94),(23,82)]],True)
    badge((26.09,0,892),-BACK,160,81)


def turn_signal(sg):
    """Faceted indicator bowl with the bulb behind a horizontal lens."""
    def f(w,z,depth=0):
        return fascia(w*sg,z,depth-6-47*ease((w-547)/141))

    outline=[(572,820),(602,900),(682,918),(708,905),(691,828),(660,819)]
    rim=skin('Smoked chrome',outline,-31,r=7,step=7,surface=f)
    grid('Steel',[rim,[p+BACK*39 for p in rim]],True)
    tube('Chrome',rim,1.5,7,True)
    # Turn the edge of the inboard baffle into the signal body.
    baffle=skin('Gloss',[(536,899),(564,898),(603,901),(572,820),(560,835)],-2,r=4,step=7,surface=f)
    grid('Polymer',[baffle,[p+BACK*35 for p in baffle]],True)

    # The bowl gathers light from the incandescent bulb into rows of
    # shallow mirrors. The long centre prism conceals most of the bulb.
    def bowl(u,v):
        w=mix(570+28*v,687+20*v,u)
        z=mix(819+6*u,902+14*u,v)
        depth=-7-18*sin(pi*u)*sin(pi*v)
        return f(w,z,depth)

    for i in range(13):
        for j in range(5):
            points=[bowl((i+a)/13,(j+b)/5) for a,b in [(0,0),(1,0),(1,1),(0,1)]]
            center=sum(points,V())*.25+BACK*(2.3+1.06*cos(i*1.6))
            fan('Chrome' if (i+j)%4 else 'Smoked chrome',points,center,-BACK)
    bulb=f(629,871,-15)
    oval('Amber',bulb,(12,14,19),24,16)
    for i in [1,2,3,4,6,8,10,11]:
        u=i/13
        h=.15+.052*cos(i)
        # Amber glints in the flutes, flush with the mirror facets.
        face('Amber',[bowl(u,h),bowl(u+.026,h+.062),bowl(u,.72),bowl(u-.016,.49)],-BACK)

    # The tapered end of the prism points towards the projector bowl.
    # Mould the flutes into the face with shared vertices at the return.
    def prism(u,v,d=0):
        z=mix(842,878,v)+u*4.1
        w=mix(581+11*v,716-17*(2*v-1)**4,u)
        return f(w,z,-2+.81*sin(pi*u)+d)
    rows=[[prism(u,j/24,(j%2)*.68) for u in seq(26)] for j in range(25)]
    grid('Prism',rows,smooth=False,outside=-BACK)
    edge=rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
    grid('Reflector',[edge,[p+BACK*10 for p in edge]],True)
    tube('Chrome',edge,1.43,7,True)
    for i in range(1,20):
        u=i/20
        tube('Smoked chrome' if i%3==0 else 'Prism',[prism(u,v,.71) for v in seq(7)],.92,6)
    strip('Chrome',[(570,818),(664,819),(690,828),(709,905)],-5,2.36,surface=f)
    for j in range(3):
        strip('Prism',[(572,824+j*3.8),(626,825+j*3.8),(658,826+j*3.8)],-6.5+j*.43,.85,surface=f)


def projector(sg, f):
    """A road-facing optical unit seated in a swept reflector."""
    # The lens points almost straight ahead inside the swept cover.
    # Its rear barrel lands on the circular spring seat in the housing.
    c=V((274,sg*724,897.5))
    normal=V((-1,sg*.035,.009)).normalized()
    # Form the outer rim along the cover. Project its inner edge down
    # the optical axis onto the circular opening. The intermediate rows
    # are all connected, including the deep inboard wall at the signal.
    deep=[(687,855),(702,914),(725,930),(855,947),(871,922),(849,842),
          (815,817),(760,807),(722,805),(695,817)]
    rim=[]
    lip=[]
    for w,z in densify(rounded(deep,19,6),6,True):
        p=f(w,z,-14)
        p.x=max(p.x,c.x-(abs(c.y)-sg*p.y)*.79)
        along=(p-c).dot(normal)
        radial=p-c-normal*along
        direction=radial.normalized()
        inner=c+direction*53.8-normal*6
        p=c+direction*max(radial.length,58)+normal*along
        rim.append(p)
        lip.append(inner)
    def wall(t,h):
        return [mix(a,b,t)+normal*h for a,b in zip(rim,lip)]
    grid('Smoked chrome',[wall(0,-8),rim,wall(.07,1.2)],True,outside=normal)
    grid('Reflector',[wall(.07,1.2),wall(.12,1.6),wall(.21,1.1),wall(.56,-3.3)],True,outside=normal)
    grid('Gloss',[wall(.56,-3.3),wall(.72,-6.3),wall(.93,-5),lip],True,outside=normal)
    tube('Chrome',rim,1.64,8,True)

    # The outer ring rolls into a piano-black barrel. Only the fine
    # retaining lip in front of the dark annulus is polished.
    lathe('Gloss',c,normal,[(47,-76),(54,-45),(54,-7),(47,-1),(43,-66)],72)
    disc('Gloss',c-normal*26,normal,52,16,64,4)
    lathe('Chrome',c,normal,[(54,-11),(55,-6),(55.6,-2),(55,1.2),(53.6,2.6),
                             (50,4.8),(48.2,5.1),(46.4,4.1),(45.5,1),(45,-7)],88)
    lathe('Gloss',c,normal,[(46.8,-9),(47,1),(46,6),(44.2,8.8),(40,11),
                            (36,12.3),(34,11.6),(31.4,8.4),(31.3,3)],88)
    ring('Smoked chrome',c+normal*5,normal,46.1,.68,88,8)
    ring('Optic',c+normal*10.25,normal,39,.62,88,8)
    # Shallow crimp tabs alternate with the dark faces of the inner
    # optical shroud, catching the light at different angles on orbit.
    u,v,_=basis(normal)
    for j in range(20):
        a=j*tau/20
        def lug(r,theta,h):
            return c+normal*h+r*(u*cos(theta)+v*sin(theta))
        face('Optic' if j%5 else 'Chrome',[lug(44,a-.054,9),lug(45,a+.04,9.4),
             lug(37,a+.056,12.1),lug(37,a-.035,12.45)],normal)
    ring('Chrome',c+normal*12,normal,33.4,1.13,88,8)
    ring('Gloss',c+normal*11.2,normal,31.7,.74,88,8)
    disc('Lamp',c+normal*6.7,normal,31,2.6,56,1)
    # A spherical cap gives a continuous gradient on the optical glass.
    profile=[(34*sin(a),34*cos(a)-2.1) for a in seq(17,1.21,.021)]
    lathe('Lamp lens',c,normal,profile,88,False,True)


def headlamps():
    for sg,hand in [(-1,'L'),(1,'R')]:
        tag='LED headlight '+hand
        section(tag,'electrical',(-420,sg*263,219),'headlights')
        def f(w,z,depth=0):
            return fascia(w*sg,z,depth)
        def lens(mat,pts,d,r=5):
            return skin(mat,pts,d,sg,r=r,step=7,surface=f)
        def line(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg,surface=f)
        def edge(upper,depth=0):
            return [f(w,lamp_edge(w,upper),depth) for w in LAMP_WS]
        def outline(depth):
            return edge(False,depth)[:-1]+edge(True,depth)[:0:-1]
        # Wrap the bucket back into the actual opening in the fascia. The
        # projection unit is inset and aims ahead, independent of the raked lens.
        # Keep enough depth behind the optical axis for the projector
        # barrel. Offsetting the skin alone cuts through the outer bowl.
        def bucket(w,z):
            p=f(w,z,-75)
            p.x=max(p.x,245+112*ease((w-612)/145))
            return p
        base=([bucket(w,lamp_edge(w,False)) for w in LAMP_WS[:-1]]+
              [bucket(w,lamp_edge(w,True)) for w in LAMP_WS[:0:-1]])
        grid('Trim',[outline(1),outline(-6),outline(-21),base],True)
        grid('Liner',[[bucket(w,mix(lamp_edge(w,False),lamp_edge(w,True),v))
                       for w in LAMP_WS] for v in seq(15)],outside=-BACK)
        tube('Gap',outline(.1),2.7,9,True)
        tube('Gloss',outline(2.1),1.56,8,True)
        tube('Rubber',outline(-15),7.3,7,True)
        # The rear bezel stays with the bucket when the indicator lifts out.
        inner=[(519,906),(577,937),(710,953),(1044,1001),(1058,991),
               (961,851),(893,819),(734,797),(692,800),(664,815),(563,815),(543,889)]
        ring_path=[bucket(w,z)-BACK*6 for w,z in densify(rounded(inner,13),7,True)]
        grid('Gloss',[ring_path,[p+BACK*6 for p in ring_path]],True)
        headcase(sg,bucket)
        section('Reflector '+hand,'electrical',(-494,sg*284,227),'headlights')
        turn_signal(sg)
        section('Projector '+hand,'electrical',(-535,sg*297,238),'headlights')
        projector(sg,f)
        section('Light guide '+hand,'electrical',(-603,sg*323,254),'headlights')
        # Copper-colored corner retroreflector and striated amber cells.
        lens('Gloss',[(841,815),(895,946),(1047,986),(1004,907),(929,837)],-9,9)
        # Amber side marker behind a dark reveal. A stepped reflector
        # exposes its prisms to the side without an orange patch head-on.
        border=[(885,823),(932,933),(1040,973),(993,885),(938,838)]
        reveal=lens('Gloss',border,-8,7)
        grid('Gloss',[reveal,[p+RIGHT*sg*9 for p in reveal]],True)
        marker=[(924,849),(958,906),(1016,935),(992,891),(949,856)]
        lens('Copper',marker,-6.4,5)
        for j in range(18):
            v=j/17
            w=924+29*v
            z=851+12*v
            b=959+55*v
            h=904+28*v
            for j0,j1 in [(0,.436),(.55,1)]:
                # Short vertical flutes are set into each prismatic cell.
                path=[(mix(w,b,t),mix(z,h,t)) for t in seq(7,j0,j1)]
                line('Amber' if j%3 else 'Copper',path,-5.1,1.49)
        line('Copper',[(937,879),(963,889),(992,900)],-3.2,1.65)
        # The dark web splits the two moulded arrays in the side lens.
        line('Gloss',[(939,879),(964,889),(996,902)],-2.5,2.2)
        line('Smoked chrome',[(957,914),(987,923),(1020,933)],-5,2.6)
        # Signature folded guide, pale top eyebrow, corner prisms and a
        # finely ribbed return. The strip has width and flat facets.
        # The light pipe has a satin upper face and a narrow chrome return
        # beneath it. Each rail follows the curved edge of the outer lens.
        def brow(w,k,d):
            start=lamp_edge(w,True)
            width=min(32+9*ease((w-776)/127),(w-523)*.5,(1061-w)*1.09)
            offset=(8+10*ease((w-635)/166))*ease((1061-w)/33)
            return f(w,start-1.8-offset-width*k,d-1.3)
        brow_stations=seq(96,526,1059)
        grid('Gloss',[edge(True,-2),[brow(w,0,-3) for w in LAMP_WS]],outside=-BACK)
        for mat,profile in [('Gloss',[(0,-4),(.12,-1.1)]),
                            ('Chrome',[(.12,-1.1),(.23,1.3)]),
                            ('DRL',[(.23,1.3),(.33,1.86),(.74,1.84),(.865,1.14)]),
                            ('Prism',[(.865,1.14),(.93,.38)]),
                            ('Smoked chrome',[(.93,.38),(1.04,.12),(1.08,-15)])]:
            grid(mat,[[brow(w,k,d) for w in brow_stations] for k,d in profile],outside=-BACK)
        # Sweep one continuous white return from the sill into the upper
        # pipe. Across the bend the paired rails turn together, so no
        # separate pieces can poke through its face or leave open joints.
        inner=spline([(673,811),(703,809),(753,811),(801,818),(818,824),
                      (833,839),(853,885),(876,927),(885,942),(899,951)],6)
        outer=spline([(673,805),(700,795),(753,795),(807,802),(838,810),
                      (856,829),(880,875),(905,921),(918,942),(941,956)],6)
        def return_rail(v,h):
            row=[]
            for a,b in zip(inner,outer):
                w,z=mix(a,b,v)
                row.append(f(w,z,h))
            return row
        def sweep(mat,profile):
            grid(mat,[return_rail(v,h) for v,h in profile],outside=-BACK)
        sweep('Smoked chrome',[(-.04,-14),(-.04,-2.6),(.01,-.8)])
        sweep('Chrome',[(.01,-.8),(.062,.7),(.137,1.2)])
        sweep('DRL',[(.137,1.2),(.181,1.68),(.33,1.91),(.68,1.91),(.81,1.33)])
        sweep('Prism',[(.81,1.33),(.916,.75),(1,-2)])
        sweep('Gloss',[(1,-2),(1,-12),(-.04,-14)])
        tube('Chrome',return_rail(.94,.8),1.06,7)
        # Embossing follows the raised face of the eyebrow at both ends.
        lettering('Smoked chrome','FORESTER',
                  lambda u,v,h:brow(977-sg*u*74,.574-v*.148,2.44+h*.5),.005)
        tube('Steel',[brow(w,.122,1.25) for w in brow_stations],1.9,7)
        # Thin diffusing prism on the inside of the light-pipe, outside the
        # active reflector. The shallow blades return a cool highlight.
        tube('Prism',[brow(w,.926,2.25) for w in brow_stations],1.48,6)
        for i in range(36):
            w=873+i*3.6
            z=862+(w-873)*.46
            q=f(w,z,-2)
            if w>932:disc('Copper',q-RIGHT*sg*2,RIGHT*sg,1.48,2,6)
        section('Headlight cover '+hand,'electrical',(-690,sg*348,264),'headlights')
        # Curved outer lens retains a continuous specular highlight.
        def cover(w,v):
            z=mix(lamp_edge(w,False),lamp_edge(w,True),v)
            bulge=sin(pi*v)**.78*max(0,sin(pi*(w-523)/538))**.61
            return f(w,z,4.1+12*bulge)
        patch('Cover lens',cover,LAMP_WS,24,-BACK)
        tube('Smoked chrome',edge(False,4),2.1,6)


def front_insert(sg):
    # A formed one-piece bezel. Its tapered lower dish turns into a
    # circular collar behind the painted opening. This trim has blanks.
    points=bezel_path()
    def rim(scale,d):
        return [bezel_point(sg,p,scale,d) for p in points]
    rings=[rim(k,d) for k,d in [(.908,-18),(.936,-9),(.958,1),(.951,3.5),
                                (.931,5.3),(.905,5.9),(.889,5.3)]]
    grid('Satin',rings,True,outside=-BACK)
    tube('Gap',rings[1],2.1,7,True)
    # Slope the upper band into the mouth and round the lower corners.
    # The plug faces more forward than the outer edge of the pocket.
    # Section the recess around its collar so the upper brow, flutes and
    # lower scoop are all part of the moulding, including in profile.
    right=V((.61,sg*.7924,0)).normalized()
    normal=UP.cross(right)*sg
    w,z=824,450
    p=fascia(sg*w,z,-21)
    def mouth(q):
        v=q-p
        a=atan2(v.z,v.dot(right))
        return p+44*(right*cos(a)+UP*sin(a))
    collar=[mouth(q) for q in rings[-1]]
    def shell(t):
        row=[]
        for a,b in zip(rings[-1],collar):
            q=mix(a,b,t)
            u=(q-p).dot(right)
            h=q.z-p.z
            # A rounded triangular socket below the two horizontal ribs.
            edge=max(h-49,-h-47,-.66*u-.74*h-59,u-48)
            inset=12*ease((6-edge)/16)*ease((t-.02)/.22)*ease((1-t)/.25)
            flutes=sum(2.7*exp(-((h-peak-.046*u)/8.6)**2) for peak in (93,141))
            brow=7*exp(-((h-55)/12)**2)*ease((56-u)/48)
            row.append(q+normal*(sin(pi*t)*(3+flutes+brow)-inset))
        return row
    grid('Trim',[shell(t) for t in seq(36)],True,outside=-BACK)
    grid('Satin',[collar,[p+(q-p)*.91-normal*6 for q in collar],
                  [p+(q-p)*.86-normal*22 for q in collar]],True)
    ring('Trim',p,normal,43.7,2.1,44,8)
    ring('Gunmetal',p-normal*5,normal,38,1.6,44,6)
    disc('Liner',p-normal*21,normal,39,5,45,1.2)
    lathe('Satin',p,normal,[(18,-19),(15,-9),(12,-5),(8,-3),(3,-2)],32,False,True)
    for k in range(5):
        a=tau*k/5
        radial=right*cos(a)+UP*sin(a)
        tangent=UP*cos(a)-right*sin(a)
        q=p-normal*17
        grid('Trim',[[q+radial*r+tangent*offset+normal*depth for r in (14,38)]
                    for offset,depth in [(-2,0),(-1,6),(1,6),(2,0)]])
    # The catches project through the openings in the painted return.
    clips,guides=fasteners(points)
    for idx in clips+guides:
        post=idx in guides
        scale=clip_scale(points[idx])
        base=bezel_point(sg,points[idx],scale,-25)
        side=(rings[1][idx+1]-rings[1][idx-1]).normalized()
        out=(rings[1][idx]-base).normalized()
        axis=(bezel_point(sg,points[idx],scale,0)-base).normalized()
        radial=side.cross(axis).normalized()
        if radial.dot(out)<0: radial.negate()
        width=3.6 if post else 6.5
        rows=[]
        for depth,h in [(20,2.2),(5,1.3),(-4,1.3),(-5,4.5 if not post else 1.3),
                        (-12,1.6),(-16,1.2)]:
            rows.append([base+axis*depth+side*u+radial*v for u,v in
                         [(-width,-1.8),(width,-1.8),(width,h),(-width,h)]])
        grid('Satin',rows,True,smooth=False)
        face('Trim',rows[-1],-axis)
        grid('Trim',[rows[0],[q.lerp(rings[-1][idx],.94) for q in rows[0]]],True,smooth=False)


def lower_valance():
    # The rolled lower edge turns into the underside, with a small step
    # at the ends of the centre air dam. The lower rail is specified in
    # body coordinates because the lip doesn't follow the painted skin.
    stations=[  # bumper station, top height, lower X, lateral span, lower Z
        (0,355,139,0,285),(340,355,157,330,289),(496,355,171,480,292),
        (613,358,173,593,293),(643,359,169,628,296),(664,361,165,646,314),
        (684,367,164,661,318),(735,374,162,717,318),(787,372,179,758,317),
        (844,369,213,809,315),(909,370,258,850,307),(963,372,317,879,299),
        (1009,373,373,878,285),(1054,373,433,871,272),(1100,375,510,862,269)]
    keys=[[(s,row[i]) for s,*row in stations] for i in range(4)]
    cols=[s for (a,*_),(b,*_) in zip(stations,stations[1:])
          for s in seq(max(4,round((b-a)/11)),a,b)[:-1]]+[1100]
    cols=[-s for s in cols[:0:-1]]+cols
    rim=[]
    for w in cols:
        h,x,y,z=[curve(k,abs(w)) for k in keys]
        top=fascia(w,h,11-5.4*ease((abs(w)-627)/124))
        out=(top-fascia(w,h)).normalized()
        foot=V((x,y if w>0 else -y,z))
        rim.append((top,foot,out))
    def line(t,d,dz):
        return [mix(a,b,t)+n*d+UP*dz for a,b,n in rim]
    profile=[(0,-23,-5),(0,-4,-1),(0,-1,0),(0,1,-1),(.045,1.3,-.6),
             (.21,1.8,0),(.48,3.3,0),(.77,3.3,0),(.925,2.6,0),(.99,1,0),
             (1,-1.4,-.7),(1,-4.5,-.7),(1,-19,.5),(1,-39,4.3)]
    rows=[line(*q) for q in profile]
    grid('Trim',rows[:3],outside=UP)
    grid('Satin',rows[2:5],outside=-BACK)
    grid('Trim',rows[4:],outside=-BACK)
    # Curl the ends into the wheel openings, then return down onto
    # the air deflectors ahead of the tires. Carry the lower wall back
    # to the liner even where the painted cover has already turned up.
    for i,sg in [(0,-1),(-1,1)]:
        end=[row[i] for row in rows]
        def turn(t):
            result=[]
            for j,p in enumerate(end):
                ratio=ease((p.z-294)/43)
                x=543-28*ratio
                depth=mix(4,14,ratio)
                result.append(p+V(((x-p.x)*t,-sg*depth*t,(9-44*ratio)*t)))
            return result
        wall=[end]+[turn(t) for t in (.31,.63,.91,1)]
        grid('Trim',wall,outside=sg*RIGHT)
        grid('Liner',[wall[-1],[p-RIGHT*sg*73 for p in wall[-1]]])
        def tab(x,t):
            height=curve([(438,273),(462,257),(485,251),(525,250),(551,252)],x)
            return V((x,sg*(840+19*t),mix(318,height,t)))
        outer=[[tab(x,t) for x in seq(16,438,551)] for t in seq(6)]
        grid('Liner',outer,outside=RIGHT*sg)
        for idx in [0,-1]:
            path=[row[idx] for row in outer]
            grid('Liner',[path,[p-RIGHT*sg*213 for p in path]])
        grid('Liner',[outer[-1],[p-RIGHT*sg*210+UP*11 for p in outer[-1]]],outside=-UP)
    # The guard continues under the cooling opening with five shallow
    # stiffening channels. End it inside the fixed duct at the radiator.
    us=seq(132,-1,1)
    def floor(u,t):
        width=mix(621,522,t)
        y=u*width
        z=mix(292+3*u*u,281,t)+7*ease((t-.89)/.11)
        ribs=ease((cos(u*5*pi)+.53)/.65)*ease(t/.22)*ease((1-t)/.34)
        return V((mix(155+39*u*u,464,t),y,z-10*ribs))
    grid('Liner',[[floor(u,t) for u in us] for t in seq(19)],outside=-UP)
    for u in [-1,1]:
        edge=[floor(u,t) for t in seq(19)]
        grid('Satin',[edge,[p+UP*19 for p in edge]],outside=RIGHT*u)
    for u in [-.97,-.605,-.2,.2,.605,.97]:
        disc('Blackout',floor(u,.35),-UP,9,3.5,16,1.2)


def chin():
    section('Front bumper')
    # Urethane lower apron. Build around the lower cooling opening so
    # removal of the insert reveals a hole through both painted and black parts.
    def apron(w,z,depth):
        # The raised corner of the black moulding stands proud of
        # the painted cover, then turns back under the lower lip.
        reveal=ease((abs(w)-492)/89)*ease((z-331)/69)
        return fascia(w,z,depth+10.6*reveal)
    def cap(w):
        return curve([(0,581),(314,581),(370,598),(488,601),(544,593),
                      (577,539),(629,432),(660,387),(675,378),(696,373),(721,371)],abs(w))
    def margin(w):
        return curve([(0,474),(362,474),(424,471),(448,443),(481,358),(487,314)],abs(w))
    for sg in [-1,1]:
        for a,b in [(0,487),(487,721)]:
            cols=seq(48,sg*a,sg*b)
            surface=[[apron(w,mix(margin(w),cap(w),t),11+3*ease(t)) for w in cols] for t in seq(17)]
            grid('Trim',surface,outside=-BACK)
            edge=surface[-1]
            def flange(y,length):
                return [p+BACK*length-RIGHT*(y*sg*ease((abs(w)-477)/87)) for p,w in zip(edge,cols)]
            grid('Satin',[edge,flange(1,1),flange(9,8),flange(18,22)])
            grid('Liner',[surface[0],[p+BACK*18 for p in surface[0]]])
    section('Lower grille','body',(-1149,0,-92),'frontBumper')
    outline=[(-492,338),(-440,479),(440,479),(492,338)]
    frame=densify(rounded(outline,13),11,True)
    def lower(scale,d):
        return [fascia(p.x*scale,402+(p.y-402)*(1+(scale-1)*1.59),d) for p in frame]
    grid('Air guide',[lower(1,8),lower(.994,16),lower(.975,18),lower(.82,12),lower(.814,-31)],True,outside=-BACK)
    for z in [371,419]:
        strip('Blackout',[(-425,z),(-103,z-2),(103,z-2),(425,z)],-6,4.2)
    # The lower inlet turns up behind its lip. Keep an open passage between
    # the two flanges and hide the white edge behind the insert.
    grid('Air guide',[[fascia(w,h,d) for w in seq(60,-406,406)]
                       for h,d in [(346,14),(361,7),(372,-16),(368,-85)]])
    grid('Air guide',[[fascia(w,h,d) for w in seq(58,-398,398)]
                       for h,d in [(459,10),(444,12),(433,-31),(435,-92)]])
    # Close the ends of the duct against the rolled edges. From
    # three-quarter angles the unlined aperture shows through here.
    for sg in (-1,1):
        grid('Air guide',[[fascia(sg*w,h,d) for w,d in
                           [(393,9),(387,1),(382,-28),(379,-88)]]
                          for h in (358,378,417,445)],outside=-sg*RIGHT)
    for x in [-300,-207,-102,0,102,207,300]:
        strip('Liner',[(x,349),(x,457)],-18,3.9)
    skin('Air guide',[(-28,353),(-29,462),(29,462),(28,353)],3,r=5)
    # Neutral US bracket, with recessed top fasteners and no identifying marks.
    section('Front plate bracket','body',(-1115,0,0),'frontBumper')
    # The plate sits on a shallow plinth. Taper the sides in behind
    # the frame, so the rear flange follows the curved bumper face.
    rows=[[V((x,w,586+h)) for w,h in rounded([(-a,-b),(a,-b),(a,b),(-a,b)],8,6)]
          for x,a,b in [(32,92,58),(20,99,63),(-31,138,74),(-37,163,82),
                        (-39,167,84),(-47,167,84),(-49,165,82)]]
    grid('Satin',rows,True)
    face('Satin',rows[0],BACK)
    face('Satin',rows[-1],-BACK)
    block('Blackout',(-49,0,586),(6,310,155),3)
    block('Liner',(-52,0,586),(3.5,301,146),1.5)
    for sg in [-1,1]:
        for h in [523,649]:
            p=V((-54,sg*91,h))
            disc('Gloss',p,-BACK,9,4,16,2)
            bolt(p-BACK*2,-BACK,5.4,'Steel' if h>554 else 'Gunmetal')
    section('Front bumper')
    lower_valance()
    for sg in [-1,1]:
        section('Front insert '+('L' if sg<0 else 'R'),'body',(-1090,sg*116,-44),'frontBumper')
        front_insert(sg)
        section('Front bumper')
    skid = [(-538,292),(-509,350),(-466,354),(466,354),(509,350),(538,292)]
    skin('Satin',skid,21,r=15,lip='Gunmetal')
    for x in [-369,-188,0,188,369]:
        skin('Trim',[(x-68,335),(x+68,335),(x+73,287),(x-73,287)],25,r=7)
    # Square tow-eye door on the passenger side, flush with the black panel.
    toe=[(453,564),(514,560),(516,501),(454,504)]
    tube('Satin',skin('Trim',toe,15.2,r=7),.84,6,True)

def tail():
    from rear import build_rear
    build_rear(skin,strip,badge)
