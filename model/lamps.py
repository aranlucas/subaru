"""Wrapped fascias, trim, grille, lighting and emblems."""
from geometry import *
from coachwork import bezel_path, bezel_point, fasteners
from coachwork import fascia, tail_top, nose_top, lamp_edge, LAMP_WS, side, side_path, gate_half


def skin(mat, polygon, d, sg=1, back=False, r=0, lip=None, step=18):
    """Project a rounded outline onto the curved bumper in horizontal strips."""
    pts = rounded(polygon,r) if r else list(map(V,polygon))
    pts = densify(pts,step,True)
    def f(x,z,h=d):
        return fascia(x*sg,z,h,back)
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


def strip(mat, path, d, rad, sg=1, back=False, closed=False):
    tube(mat,[fascia(sg*w,z,d,back) for w,z in densify(path,11,closed)],rad,8,closed)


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
        wing = [(64,919),(91,937),(397,950),(419,940),(431,899),(128,867),
                (98,841),(57,830),(29,843)]
        skin('Steel',wing,36,sg,r=12,lip='Satin')
        skin('Chrome',[(112,931),(401,943),(419,908),(115,875),(101,881)],42,sg,r=8)
        strip('Alloy',[(114,879),(258,895),(419,912)],44,2.1,sg)
        strip('Gloss',[(0,824),(78,832),(126,861),(419,893)],46,5,sg)
    # A moulded plinth joins the emblem to the angled centre bars.
    grid('Gloss',[[V((x,y,892+z)) for y,z in circle(r,64,r*.542)]
                  for x,r in [(95,106),(79,114),(47,114),(34,109),(24,97),(23,82)]],True)
    badge((26.72,0,892),-BACK,165,84)


def headlamps():
    for sg,hand in [(-1,'L'),(1,'R')]:
        tag='LED headlight '+hand
        section(tag,'electrical',(-420,sg*263,219),'headlights')
        def f(w,z,depth=0):
            return fascia(w*sg,z,depth)
        def lens(mat,pts,d,r=5):
            return skin(mat,pts,d,sg,r=r,step=7)
        def line(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg)
        def edge(upper,depth=0):
            return [f(w,lamp_edge(w,upper),depth) for w in LAMP_WS]
        def outline(depth):
            return edge(False,depth)[:-1]+edge(True,depth)[:0:-1]
        # Wrap the bucket back into the actual opening in the fascia. The
        # projection unit is inset and aims ahead, independent of the raked lens.
        grid('Trim',[outline(t) for t in [1,-6,-58,-87]],True)
        grid('Liner',[[f(w,mix(lamp_edge(w,False),lamp_edge(w,True),v),-84)
                       for w in LAMP_WS] for v in seq(15)],outside=-BACK)
        tube('Gap',outline(.1),2.7,9,True)
        tube('Gloss',outline(3.2),2.2,8,True)
        tube('Rubber',outline(-15),7.3,7,True)
        # Rear service cover, aim adjusters, wiring connector and brackets.
        ctr=f(751,871,-62)
        for w,h in [(630,853),(770,870)]:
            q=f(w,h,-77)
            disc('Trim',q,BACK,55,76,38,4)
            disc('Satin',q+BACK*48,BACK,51,26,35,5)
            ring('Rubber',q+BACK*54,BACK,45,3,35)
            for a in seq(8,0,tau)[:-1]:
                disc('Polymer',q+BACK*58+V((0,45*cos(a),45*sin(a))),BACK,6,12,7)
        block('Liner',ctr+BACK*77,(81,56,49),6)
        for dx in [-12,0,12]:
            cylinder('Brass',ctr+V((108,dx,0)),ctr+V((132,dx,0)),3,8)
        mount=V(spec.handed(spec.LAMP_TAB,sg))
        arm=f(565,837,-65)
        pipe('Trim',[arm,arm+BACK*49,mount+RIGHT*sg*22,mount],11,9)
        disc('Satin',mount,BACK,24,10,24,3)
        bolt(mount-BACK*5,-BACK,8)
        for w,z in [(596,934),(946,968),(860,816)]:
            q=f(w,z,-74)
            block('Trim',q,(113,40,22),7)
            bolt(q+BACK*42+UP*11,UP,7)
        section('Reflector '+hand,'electrical',(-494,sg*284,227),'headlights')
        # Recessed black bezel and faceted turn-signal reflector.
        inner=[(519,906),(577,937),(710,953),(1044,1001),(1058,991),
               (961,851),(893,819),(734,797),(692,800),(664,815),(563,815),(543,889)]
        lens('Gloss',inner,-73,13)
        bin=[(570,825),(602,898),(678,914),(711,902),(688,824),(650,823)]
        glossy=lens('Smoked chrome',bin,-31)
        grid('Steel',[glossy,[p+BACK*39 for p in glossy]],True)
        for j in range(11):
            for k in range(6):
                w=570+9.5*j+2.73*k
                z=823+11.4*k+j*.46
                pts=[f(w+x,z+y,-25-3.4*sin(j*1.4)-1.7*(k%2)) for x,y in [(0,0),(9.6,0),(12.4,11.6),(2.7,11.6)]]
                fan('Chrome' if (k+j)%4 else 'Reflector',pts,sum(pts,V())*.25+BACK*3.5,-BACK)
        lens('Reflector',[(569,850),(690,852),(714,860),(710,873),(580,879)],-12,7)
        for i in range(11):
            z=852+i*2.3
            line('Brushed' if i%3 else 'Alloy',[(576,z-1),(661,z),(690,z-2)],-10,.62)
        lens('Gloss',[(536,899),(564,898),(597,901),(570,825),(560,835)],-2)
        # Amber bulb, fluted reflector and prismatic inner turn-signal face.
        bulb=f(633,879,-18)
        oval('Amber',bulb,(10,16,14),23,14)
        lens('Prism',[(584,839),(607,864),(666,867),(689,857),(665,841)],-3,8)
        for i in range(17):
            w=575+i*6.6
            base=818+3*sin(i*.43)
            peak=895+i*1.16
            rail=[f(w+(z-base)*.226,z,-1-i%2) for z in seq(10,base,peak)]
            tube('Smoked chrome' if i%4==1 else 'Prism',rail,.95,6)
        for j in range(8):
            z=827+9.32*j
            line('Smoked chrome',[(570+j*2,z),(669+j*3,z+4)],-.2,.87)
        line('Chrome',[(561,812),(671,817),(688,825),(711,906)],-5,2.9)
        section('Projector '+hand,'electrical',(-535,sg*297,238),'headlights')
        # Sculpted, layered projector bowl. The inner glass is convex with a
        # dark pupil when off. Switching on illuminates the source inside it.
        deep=[(670,863),(681,928),(849,948),(867,919),(855,842),
              (816,812),(711,804),(688,815)]
        rim=[f(x,y,-13.5) for x,y in densify(rounded(deep,21,5),8,True)]
        c=f(779,873,-31)
        normal=V((-1,sg*.156,.009)).normalized()
        # Cut the stepped reflector back around the circular projector.
        # The housing is raked quite steeply, so projecting the shelf
        # straight onto the cover used to obscure the lower glass rim.
        def clear_optic(p):
            along=(p-c).dot(normal)
            across=p-c-normal*along
            if across.length<56:
                return c+across.normalized()*56+normal*min(along,-5)
            return p
        rim=[clear_optic(p) for p in rim]
        for k,mat in [(1,'Smoked chrome'),(.891,'Reflector')]:
            outer=[mix(c,p,k) for p in rim]
            inner=[clear_optic(mix(c,p,k-.109)+BACK*6) for p in rim]
            outer=[clear_optic(p) for p in outer]
            grid(mat,[outer,inner],True)
        tube('Prism',rim,3.5,8,True)
        disc('Gloss',c-normal*12,normal,58,29,64,4)
        lathe('Smoked chrome',c,normal,[(56,-5),(55,2),(52,4),(48,1),(44,-7),(38,-11)],72)
        lathe('Optic',c,normal,[(46,-5),(43,8),(39,12),(36,12),(32,-6)],72)
        for r,h,t,mat in [(53,3,2.25,'Chrome'),(49,4,2.2,'Satin'),(45,6,1.5,'Brushed'),
                           (41,10,1.6,'Machined'),(36,12,2.1,'Chrome'),(33,11,1.2,'Gloss')]:
            ring(mat,c+normal*h,normal,r,t,72,8)
        u=UP.cross(normal).normalized()
        v=normal.cross(u).normalized()
        for j in range(32):
            a=tau*j/32
            q=c+normal*5.4+(u*cos(a)+v*sin(a))*48
            tube('Brushed' if j%4 else 'Chrome',[q+u*2.6,q-u*2.6],.96,6)
        # The scallop remains visible below the polished rings.
        turn=[(691,844),(702,827),(722,813),(749,808),(799,815),(825,836)]
        grid('Chrome',[[clear_optic(f(w,z+h,t)) for w,z in turn] for h,t in
                       [(0,-10),(2,-6),(9,-12),(18,-58)]],outside=UP)
        disc('Lamp',c+normal*7,normal,31,2.6,48,1)
        lathe('Lamp lens',c,normal,[(33,8),(32,13),(30,16),(27,19.8),(22,23.2),
              (17,25.8),(11,27.6),(5,28.5),(.7,28.7)],72,False,True)
        section('Light guide '+hand,'electrical',(-603,sg*323,254),'headlights')
        # Copper-colored corner retroreflector and striated amber cells.
        lens('Gloss',[(834,820),(893,940),(1047,986),(1004,907),(929,842)],-12,9)
        lens('Slat',[(863,831),(912,925),(1041,966),(992,895),(923,846)],-7,9)
        lens('Copper',[(892,839),(924,915),(1022,955),(994,913),(952,863)],-5,6)
        for j in range(17):
            v=j/16
            w=898+49*v
            z=845+21*v
            line('Amber' if j%3 else 'Copper',[(w,z),(924+95*v,915+37*v)],-3.7,1.55)
        line('Smoked chrome',[(906,881),(941,896),(1006,922)],-1.4,2.5)
        # Signature folded guide, pale top eyebrow, corner prisms and a
        # finely ribbed return. The strip has width and flat facets.
        # The light pipe has a satin upper face and a narrow chrome return
        # beneath it. Each rail follows the curved edge of the outer lens.
        def brow(w,k,d):
            start=lamp_edge(w,True)
            width=min(32+4*ease((w-818)/103),(w-523)*.59,(1061-w)*.92)
            offset=min(11,8*ease((w-761)/146))*ease((1061-w)/49)
            return f(w,start-2-offset-width*k,d)
        brow_stations=seq(96,526,1059)
        grid('Gloss',[edge(True,-2),[brow(w,0,-3) for w in LAMP_WS]],outside=-BACK)
        for mat,profile in [('Gloss',[(0,-4),(.12,-1.1)]),
                            ('Chrome',[(.12,-1.1),(.23,1.3)]),
                            ('DRL',[(.23,1.3),(.61,1.8)]),
                            ('Prism',[(.61,1.8),(.93,.38)]),
                            ('Smoked chrome',[(.93,.38),(1.04,.12),(1.08,-15)])]:
            grid(mat,[[brow(w,k,d) for w in brow_stations] for k,d in profile],outside=-BACK)
        for t in [.32,.51,.82]:
            tube('Prism',[brow(w,t,2.05) for w in brow_stations],.78,5)
        turn=[(651,810),(686,796),(714,791),(798,800),(839,809),(858,831),
              (900,921),(921,947),(952,956),(861,951),(840,928),(807,839),
              (791,823),(722,812),(695,810)]
        rail=lens('Reflector',turn,-4.3,11)
        grid('Smoked chrome',[rail,[p+BACK*11 for p in rail]],True)
        lens('DRL',[(678,807),(702,799),(792,805),(824,815),(842,831),
                    (888,933),(911,952),(865,945),(857,930),(817,833),
                    (797,818),(715,808)],-.4,9)
        for i in range(19):
            t=i/19
            x,z=819+t*55,830+t*104
            for h in [-1,1]:
                q=x+8*h+(i%2)*3
                face('Prism',[f(q+dx,z+dz,1.8) for dx,dz in [(-9,-1),(3,-2),(9,4),(-4,5)]],-BACK)
        for i in range(22):
            w=697+i*5.6
            z=799+max(0,w-724)*.102
            line('Prism',[(w,z),(w+6,z+7)],1.7,1.2)
        lettering('Smoked chrome','FORESTER',lambda u,v,h:f(979+u*76,980+u*13+v*7,.89+h*.36),.005)
        tube('Steel',[brow(w,.122,1.25) for w in brow_stations],1.9,7)
        # Thin diffusing prism on the inside of the light-pipe, outside the
        # active reflector. The shallow blades return a cool highlight.
        tube('Prism',[brow(w,.926,2.25) for w in brow_stations],1.48,6)
        for i in range(36):
            w=873+i*3.6
            z=862+(w-873)*.46
            q=f(w,z,-2)
            if w>903:disc('Copper',q,RIGHT*sg,2.4,3,6)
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
