"""Wrapped fascias, trim, grille, lighting and emblems."""
from geometry import *
from headcase import headcase
from coachwork import bezel_path, bezel_point, fasteners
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
    outer = [(-478,913),(-427,990),(0,997),(427,990),(478,913),(388,674),
             (345,648),(0,638),(-345,648),(-388,674)]
    # Extrude a hollow grille frame. The louvres have a front edge and
    # a shadowed return, so the fins behind them are visible at grazing angles.
    profile=densify(rounded(outer,42,8),11,True)
    def rim(scale,depth):
        return [fascia(p.x*scale,826+(p.y-826)*(1+(scale-1)*2.025),depth) for p in profile]
    for mat,points in [
        ('Trim',[(.986,-22),(1,1),(1,8),(.989,13)]),
        ('Chrome',[(.989,13),(.979,16),(.951,17),(.938,14)]),
        ('Air guide',[(.938,14),(.932,10),(.911,3),(.872,-27)])]:
        grid(mat,[rim(*p) for p in points],True,outside=-BACK)
    tube('Gap',rim(1,6),3.1,8,True)
    tube('Alloy',rim(.977,16),2.8,7,True)
    tube('Smoked chrome',rim(.932,10),2,7,True)
    # Upper insert under the latch, with a real open area behind the bars.
    skin('Air guide',[(-408,975),(408,975),(451,916),(423,888),(0,832),(-425,888),(-451,916)],2,r=19)
    # The folded surround meets the shroud above the condenser.
    grid('Air guide',[rim(.917,5),rim(.887,-9),rim(.835,-39)],True,outside=-BACK)
    for j in range(6):
        z=705+j*32
        w=338+16*j
        def bar(u,h,d):
            return fascia(u,z+h+abs(u/w)**1.5*11,d)
        grid('Slat',[[bar(x,h,d) for x in seq(62,-w,w)] for h,d in [
                (-10,-28),(-8,12),(-4,22),(3,23),(6,20),(9,-25)]],outside=-BACK)
        tube('Louver edge',[bar(u,4,21.8) for u in seq(43,-w,w)],1.09,6)
        for side in [-1,1]:
            for p0 in [71,171,264]:
                # Staggered mask over the leading edge of each louvre.
                a=side*(p0+7*j)
                fin=[(-14,-3),(-6,8),(10,8),(18,-3)]
                face('Slat',[bar(a+dw,dz,24.5) for dw,dz in fin],-BACK)
                tube('Louver edge',[bar(a+dw,dz,24.7) for dw,dz in fin],.77,5)
    for sg in [-1,1]:
        for k in range(4):
            a=34+k*86
            p=[fascia(sg*(a+(z-690)*(.034+.045*k)),z,-23) for z in seq(19,658,917)]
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
    for sg in [-1,1]:
        # Taper the chrome blades into the perimeter return. At the ends
        # the cap and the black lower reveal share a folded edge.
        def wing(u,v,d):
            a=ease((u-210)/210)
            depth=mix(d,9+(d-36)*.65,a)
            z=mix(864+36*ease((u-81)/382),933+14*ease(u/399),v)
            return fascia(sg*u,z,depth)
        span=seq(43,65,423)
        base=[[wing(u,v,d) for u in span] for v,d in
              [(-.06,-14),(-.06,36),(0,41),(.11,42),(.94,42),(1,38),(1,-12)]]
        grid('Gloss',base,outside=-BACK)
        for n in [0,-1]:
            face('Gloss',[row[n] for row in base])
        span=seq(44,91,413)
        grid('Chrome',[[wing(u,v,d) for u in span] for v,d in
             [(.128,38),(.158,44),(.229,45),(.89,44),(.939,42),(.947,35)]],outside=-BACK)
        tube('Alloy',[wing(u,.205,45.12) for u in span],1.7,7)
        strip('Gloss',[(0,824),(78,832),(126,861),(194,864)],38,4.3,sg)
    # A moulded plinth joins the emblem to the angled centre bars.
    grid('Gloss',[[V((x,y,892+z)) for y,z in circle(r,64,r*.542)]
                  for x,r in [(95,106),(79,114),(47,114),(34,109),(24,97),(23,82)]],True)
    badge((26.72,0,892),-BACK,165,84)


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
    for i in [2,3,5,6,8,10]:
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


def projector(sg, f):
    """A road-facing optical unit seated in a swept reflector."""
    c=V((265,sg*735,895))
    normal=V((-1,sg*.135,.009)).normalized()
    # Form the outer rim along the cover. Project its inner edge down
    # the optical axis onto the circular opening. The intermediate rows
    # are all connected, including the deep inboard wall at the signal.
    deep=[(687,855),(702,914),(725,930),(855,947),(871,922),(849,842),
          (815,822),(722,809),(695,821)]
    rim=[]
    lip=[]
    for w,z in densify(rounded(deep,19,6),6,True):
        p=f(w,z,-14)
        p.x=max(p.x,c.x-(735-sg*p.y)*.79)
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
        marker=[(909,839),(947,916),(1022,947),(992,891),(946,851)]
        lens('Copper',marker,-6.4,5)
        for j in range(18):
            v=j/17
            w=912+37*v
            z=842+16*v
            b=947+72*v
            h=915+29*v
            for j0,j1 in [(0,.436),(.55,1)]:
                # Short vertical flutes are set into each prismatic cell.
                path=[(mix(w,b,t),mix(z,h,t)) for t in seq(7,j0,j1)]
                line('Amber' if j%3 else 'Copper',path,-5.1,1.49)
        line('Copper',[(928,879),(963,892),(993,902)],-3.2,1.65)
        # Signature folded guide, pale top eyebrow, corner prisms and a
        # finely ribbed return. The strip has width and flat facets.
        # The light pipe has a satin upper face and a narrow chrome return
        # beneath it. Each rail follows the curved edge of the outer lens.
        def brow(w,k,d):
            start=lamp_edge(w,True)
            width=min(35+9*ease((w-782)/102),(w-523)*.53,(1061-w)*1.34)
            offset=(3+11*ease((w-664)/175))*ease((1061-w)/35)
            return f(w,start-1.8-offset-width*k,d)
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
                      (830,837),(849,880),(872,930),(879,941),(892,951)],6)
        outer=spline([(673,805),(700,795),(753,795),(807,802),(838,810),
                      (859,826),(881,870),(909,924),(923,942),(944,958)],6)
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
    normal=V((-1,sg*.49,-.025)).normalized()
    right=V((.49,sg,0)).normalized()
    up=right.cross(normal)*sg
    p=fascia(sg*808,451,-16)
    def mouth(q):
        a=atan2(q.y-451,q.x-808)
        return p+44*(right*cos(a)+up*sin(a))
    collar=[mouth(q) for q in points]
    def shell(t):
        row=[]
        for i,(a,b) in enumerate(zip(rings[-1],collar)):
            accent=ease((points[i].y-509)/99)
            crest=accent*exp(-((t-.331)/.196)**2)
            z=sin(pi*t)*(10+9*accent)+crest*6
            row.append(mix(a,b,t)+normal*z)
        return row
    grid('Trim',[shell(t) for t in seq(19)],True,outside=-BACK)
    grid('Satin',[collar,[p+(q-p)*.91-normal*6 for q in collar],
                  [p+(q-p)*.86-normal*22 for q in collar]],True)
    ring('Trim',p,normal,43.7,2.1,44,8)
    ring('Gunmetal',p-normal*5,normal,38,1.6,44,6)
    disc('Liner',p-normal*21,normal,39,5,45,1.2)
    lathe('Satin',p,normal,[(18,-19),(15,-9),(12,-5),(8,-3),(3,-2)],32,False,True)
    for k in range(5):
        a=tau*k/5
        radial=right*cos(a)+up*sin(a)
        tangent=up*cos(a)-right*sin(a)
        q=p-normal*17
        grid('Trim',[[q+radial*r+tangent*offset+normal*depth for r in (14,38)]
                    for offset,depth in [(-2,0),(-1,6),(1,6),(2,0)]])
    # The catches project through the openings in the painted return.
    clips,guides=fasteners(points)
    for idx in clips+guides:
        post=idx in guides
        base=bezel_point(sg,points[idx],.844,-25)
        side=(rings[1][idx+1]-rings[1][idx-1]).normalized()
        out=(rings[1][idx]-base).normalized()
        axis=(bezel_point(sg,points[idx],.844,0)-base).normalized()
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


def chin():
    section('Front bumper')
    # Urethane lower apron. Build around the lower cooling opening so
    # removal of the insert reveals a hole through both painted and black parts.
    def apron(w,z,depth):
        return fascia(w,z,depth)
    def cap(w):
        return curve([(0,578),(321,578),(365,595),(513,595),(550,577),
                      (581,543),(633,441),(677,353),(696,334)],abs(w))
    def margin(w):
        return curve([(0,474),(362,474),(424,471),(448,443),(481,358),(487,314)],abs(w))
    for sg in [-1,1]:
        for a,b in [(0,487),(487,696)]:
            cols=seq(48,sg*a,sg*b)
            surface=[[apron(w,mix(margin(w),cap(w),t),11+3*ease(t)) for w in cols] for t in seq(17)]
            grid('Trim',surface,outside=-BACK)
            grid('Satin',[surface[-1],[p+BACK*15 for p in surface[-1]]])
            grid('Liner',[surface[0],[p+BACK*18 for p in surface[0]]])
    section('Lower grille','body',(-1149,0,-92),'frontBumper')
    outline=[(-492,338),(-440,479),(440,479),(492,338)]
    frame=densify(rounded(outline,13),11,True)
    def lower(scale,d):
        return [fascia(p.x*scale,402+(p.y-402)*(1+(scale-1)*1.59),d) for p in frame]
    grid('Air guide',[lower(1,8),lower(.994,16),lower(.975,18),lower(.82,12),lower(.814,-31)],True,outside=-BACK)
    for z in [371,419]:
        strip('Air guide',[(-425,z),(-103,z-2),(103,z-2),(425,z)],2,4.2)
    # The lower inlet turns up behind its lip. Keep an open passage between
    # the two flanges and hide the white edge behind the insert.
    grid('Air guide',[[fascia(w,h,d) for w in seq(58,-388,388)]
                       for h,d in [(346,14),(361,7),(372,-16),(368,-85)]])
    grid('Air guide',[[fascia(w,h,d) for w in seq(58,-398,398)]
                       for h,d in [(459,10),(444,12),(433,-31),(435,-92)]])
    for x in [-300,-207,-102,0,102,207,300]:
        strip('Liner',[(x,349),(x,457)],-18,3.9)
    skin('Air guide',[(-28,353),(-29,462),(29,462),(28,353)],3,r=5)
    # Neutral US bracket, with recessed top fasteners and no identifying marks.
    section('Front plate bracket','body',(-1115,0,0),'frontBumper')
    block('Satin',(1,0,582),(35,330,166),10)
    block('Blackout',(-16,0,582),(8,306,154),4)
    block('Liner',(-20,0,582),(3.5,298,141),1.5)
    for sg in [-1,1]:
        for h in [519,639]:
            p=V((-22,sg*91,h))
            disc('Gloss',p,-BACK,9,4,16,2)
            bolt(p-BACK*2,-BACK,5.4,'Steel' if h>554 else 'Gunmetal')
    section('Front bumper')
    for sg in [-1,1]:
        pts=[(0,355),(499,355),(573,329),(724,328),(898,339),(1100,362),
             (1100,307),(912,280),(732,278),(518,273),(0,274)]
        skin('Trim',pts,11,sg,r=11,lip='Liner')
        strip('Satin',pts[:6],12,3.4,sg)
        section('Front insert '+('L' if sg<0 else 'R'),'body',(-1090,sg*116,-44),'frontBumper')
        front_insert(sg)
        section('Front bumper')
    skid = [(-538,292),(-509,350),(-466,354),(466,354),(509,350),(538,292)]
    skin('Satin',skid,21,r=15,lip='Gunmetal')
    for x in [-369,-188,0,188,369]:
        skin('Trim',[(x-68,335),(x+68,335),(x+73,287),(x-73,287)],25,r=7)
    # Square tow-eye door on the passenger side, flush with the black panel.
    toe=[(439,565),(500,560),(504,498),(440,502)]
    tube('Gap',skin('Trim',toe,15.8,r=8),1.55,7,True)

def tail():
    from rear import build_rear
    build_rear(skin,strip,badge)
