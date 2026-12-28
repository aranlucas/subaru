"""Wrapped fascias, trim, grille, lighting and emblems."""
from geometry import *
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
    right = UP.cross(n)
    def p(u,v,h):
        return c+right*(width*u)+UP*(height*v)+n*h
    size = width*.029
    oval('Gloss',c,(width*.097,width*.55,height*.585),42,20)
    oval('Blue',c+n*size,(width*.109,width*.492,height*.494),44,20)
    for a,mat,th in [(0.511,'Chrome',1.15),(.472,'Steel',.36)]:
        tube(mat,[p(u,v,size*2.1) for u,v in circle(a,58)],size*th,9,True)
    # Six-star Pleiades pattern with polished points.
    for x,z,r in [(-.19,.109,.222),(.15,.212,.079),(.298,.012,.088),
                  (.045,-.026,.092),(.156,-.226,.094),(-.104,-.212,.085)]:
        pts = [(r,0),(.169*r,.151*r),(0,r*1.04),(-.169*r,.151*r),(-r,0),
               (-.169*r,-.151*r),(0,-r*1.04),(.169*r,-.151*r)]
        fan('Alloy',[p(x+u,z+v,size*4.9) for u,v in pts],p(x,z,size*5.26),n)


def grille():
    section('Grille','cooling',(-754,0,321))
    outer = [(-493,920),(-443,993),(0,1000),(443,993),(493,920),(389,672),
             (346,648),(0,638),(-346,648),(-389,672)]
    base = skin('Satin',outer,9,r=41,lip='Trim')
    tube('Gap',base,6.6,8,True)
    surround = [(x*.978,827+(z-827)*.944) for x,z in outer]
    edge = skin('Chrome',surround,14,r=39,lip='Steel')
    tube('Alloy',edge,6,8,True)
    bezel = skin('Gloss',[(x*.93,827+(z-827)*.846) for x,z in outer],18,r=32)
    tube('Chrome',bezel,3.1,7,True)
    skin('Gap',[(x*.91,827+(z-827)*.81) for x,z in outer],21,r=29)
    # Stepped trapezoidal grille slats and interrupted vertical ribs.
    for j in range(6):
        z = 691+j*39
        w = 328+16*j
        def bar(u,v):
            return fascia(u,z+v*7+abs(u/w)**1.5*9,24+(1-v*v)*8)
        patch('Gloss',bar,seq(36,-w,w),seq(5,-1,1),-BACK)
        strip('Gunmetal',[(-w,z+16),(-52,z+7),(52,z+7),(w,z+16)],29,2.1)
        for sg in [-1,1]:
            for x in [72,191,310]:
                a = x+(j-2)*7
                if a+17>=w:
                    continue
                skin('Satin',[(a-15,z-4),(a-2,z+14),(a+14,z+14),(a+24,z-4)],30,sg,r=4,step=10)
                strip('Steel',[(a-15,z-2),(a-2,z+11),(a+14,z+11),(a+21,z+2)],33,1.75,sg)
    for sg in [-1,1]:
        wing = [(12,916),(87,930),(396,942),(423,930),(443,898),(120,867),(85,839),(26,841)]
        skin('Steel',wing,36,sg,r=12,lip='Satin')
        skin('Chrome',[(58,919),(411,934),(428,911),(93,873)],43,sg,r=7)
        strip('Alloy',[(79,900),(425,920)],46,3,sg)
        strip('Gloss',[(0,824),(78,832),(122,863),(422,893)],47,5,sg)
    badge((17,0,892),-BACK,173,89)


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
        tube('Gap',outline(.1),5.5,9,True)
        tube('Gloss',outline(3.6),3,8,True)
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
        for w,z in [(596,934),(946,968),(860,816)]:
            q=f(w,z,-74)
            block('Trim',q,(113,40,22),7)
            bolt(q+BACK*42+UP*11,UP,7)
        section('Reflector '+hand,'electrical',(-494,sg*284,227),'headlights')
        # Recessed black bezel and faceted turn-signal reflector.
        inner=[(519,906),(577,937),(710,953),(1044,1001),(1058,991),
               (961,851),(893,819),(734,797),(692,800),(664,815),(563,815),(543,889)]
        lens('Gloss',inner,-73,13)
        bin=[(558,819),(577,899),(678,914),(711,902),(688,824),(650,814)]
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
        lens('Gloss',[(531,894),(551,900),(581,900),(557,821),(543,832)],-2)
        line('Chrome',[(561,812),(671,817),(688,825),(711,906)],-5,2.9)
        section('Projector '+hand,'electrical',(-535,sg*297,238),'headlights')
        # Sculpted, layered projector bowl. The inner glass is convex with a
        # dark pupil when off. Switching on illuminates the source inside it.
        deep=[(673,863),(681,914),(843,934),(866,919),(845,858),
              (816,818),(711,810),(690,820)]
        rim=[f(x,y,-13.5) for x,y in densify(rounded(deep,21,5),8,True)]
        c=f(752,868,-41)
        normal=V((-1,sg*.109,.012)).normalized()
        for k,mat in [(1,'Smoked chrome'),(.891,'Reflector')]:
            outer=[mix(c,p,k) for p in rim]
            inner=[mix(c,p,k-.109) + BACK*6 for p in rim]
            grid(mat,[outer,inner],True)
        tube('Prism',rim,3.5,8,True)
        disc('Gloss',c-normal*15,normal,60,41,55,4)
        lathe('Chrome',c,normal,[(58,-4),(57,3),(54,5),(50,1),(45,-7),(40,-11)],60)
        lathe('Optic',c,normal,[(46,-5),(44,11),(41,14),(38,11),(36,-6)],58)
        for r,h,t,mat in [(53,4,2,'Brushed'),(44,10,1.6,'Satin'),(38,12,2.3,'Alloy'),(35,10,1.5,'Gloss')]:
            ring(mat,c+normal*h,normal,r,t,58,7)
        for j in range(20):
            a=tau*j/20
            q=c+normal+V((0,49*cos(a),49*sin(a)))
            block('Gunmetal',q,(9,10,2.1),.7,rot=(a,0,0),segs=1)
        disc('Lamp',c+normal*7,normal,34,2.6,48,1)
        lathe('Lamp lens',c,normal,[(35,8),(34,12),(30,16),(24,19.5),(17,22),(8,23),(1,23.65)],52,False,True)
        section('Light guide '+hand,'electrical',(-603,sg*323,254),'headlights')
        # Copper-colored corner retroreflector and striated amber cells.
        lens('Gloss',[(831,826),(894,942),(1055,982),(988,892),(917,834)],-12,9)
        lens('Copper',[(867,837),(916,919),(1031,955),(969,883),(920,849)],-7,9)
        lens('Amber',[(879,845),(925,913),(1018,945),(965,887),(916,850)],-5,5)
        for j in range(8):
            w=888+8.7*j
            z=851+4.25*j
            line('Copper',[(w,z),(w+42,z+59)],-3.7,1.3)
        line('Smoked chrome',[(902,882),(964,902),(993,913)],-2.9,3.3)
        # Signature folded guide, pale top eyebrow, corner prisms and a
        # finely ribbed return. The strip has width and flat facets.
        upper=[(502,903),(561,936),(629,948),(860,982),(1062,1011),
                (1042,979),(1022,969),(854,943),(681,917),(546,901)]
        lens('Chrome',upper,-5,7)
        lens('Prism',[(520,906),(582,929),(781,959),(1058,1003),(1035,974),
                      (838,937),(712,923),(581,905)],-2,8)
        lens('DRL',[(534,909),(656,934),(838,962),(1050,998),(1032,979),
                    (839,945),(692,923),(584,909)],.1,6)
        line('Brushed',[(512,903),(590,906),(770,929),(825,935)],1,1.8)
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
        line('Steel',[(609,946),(808,978),(1031,1013)],-1,2.1)
        # Thin diffusing prism on the inside of the light-pipe, outside the
        # active reflector. The shallow blades return a cool highlight.
        line('Prism',[(577,910),(667,923),(840,948),(1022,981)],2.45,1.85)
        for i in range(36):
            w=873+i*3.6
            z=862+(w-873)*.46
            q=f(w,z,-2)
            if w>903:disc('Copper',q,RIGHT*sg,2.4,3,6)
        section('Headlight cover '+hand,'electrical',(-690,sg*348,264),'headlights')
        # Curved outer lens retains a continuous specular highlight.
        def cover(w,v):
            z=mix(lamp_edge(w,False),lamp_edge(w,True),v)
            bulge=sin(pi*v)**.69*max(0,sin(pi*(w-500)/590))**.48
            return f(w,z,4.3+13*bulge)
        patch('Cover lens',cover,LAMP_WS,24,-BACK)
        tube('Smoked chrome',edge(False,4),2.1,6)
        section('Front bumper')
        line('Gap',[(979,864),(1059,806),(1100,776)],1.1,2.2)
        line('Gap',[(477,895),(500,903)],2,2)



def chin():
    section('Front bumper')
    outline = [(-680,311),(-474,582),(-413,606),(413,606),(474,582),(680,311)]
    panel = skin('Trim',outline,11,r=39,lip='Trim')
    tube('Satin',panel,5,7,True)
    skin('Satin',[(-563,327),(-421,520),(413,520),(563,327)],16,r=29)
    outline = [(-461,348),(-403,493),(403,493),(461,348)]
    grille = skin('Gap',outline,21,r=18,lip='Liner')
    tube('Gloss',grille,5,8,True)
    for z in [395,447]:
        strip('Satin',[(-411,z),(-103,z-3),(103,z-3),(411,z)],28,5.2)
    for x in [-300,-207,-102,0,102,207,300]:
        strip('Satin',[(x,364),(x,486)],26,3.9)
    skin('Trim',[(-41,353),(-43,489),(42,489),(41,353)],33,r=8)
    # The Premium has a dark lower valance and closed outboard inserts.
    for sg in [-1,1]:
        pts=[(0,355),(499,355),(573,328),(724,326),(898,330),(1100,352),
             (1100,309),(912,281),(732,278),(518,273),(0,274)]
        skin('Trim',pts,11,sg,r=11,lip='Liner')
        strip('Satin',pts[:6],12,3.4,sg)
        recess=[(619,569),(654,616),(887,655),(926,648),(945,602),
                (920,413),(895,377),(794,361),(730,387)]
        closed=skin('Trim',recess,4,sg,r=31,lip='Rubber')
        tube('Satin',closed,4.8,9,True)
        inner=[(635,570),(671,601),(893,642),(933,603),(899,431),
               (871,392),(802,378),(742,398)]
        skin('Liner',inner,7,sg,r=30)
        hole=[(687,567),(700,582),(891,619),(902,590),(894,471),(851,414),(774,419)]
        skin('Gloss',hole,9,sg,r=21)
        strip('Satin',[(657,569),(748,612),(898,634)],8,3.1,sg)
        p=fascia(sg*847,438,8)
        d=V((-1,sg*.7,0)).normalized()
        disc('Satin',p,d,48,14,38,4)
        disc('Gloss',p+d*6,d,35,9,32,3)
        disc('Rubber',p+d*9,d,29,8,32,2)
    skid = [(-538,292),(-509,350),(-466,354),(466,354),(509,350),(538,292)]
    skin('Satin',skid,21,r=15,lip='Gunmetal')
    for x in [-369,-188,0,188,369]:
        skin('Trim',[(x-68,335),(x+68,335),(x+73,287),(x-73,287)],25,r=7)

def tail():
    section('Rear bumper')
    for sg in [-1,1]:
        def skin_r(mat, points, d, r=8):
            return skin(mat,points,d,sg,True,r,'Satin')
        def path(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg,True)
        hand = 'R' if sg>0 else 'L'
        # Inner lamp travels with the liftgate. Its cut line follows the
        # curvature of the jamb, including the rapidly changing lower edge.
        section('Gate light '+hand,'electrical',(717,sg*252,380),'tailLights')
        edge=skin_r('Red lens',[(462,1049),(517,1103),(715,1156),(708,1048),
                    (694,937),(612,938),(548,971)],10,8)
        tube('Gap',edge,3.2,8,True)
        skin_r('Ruby',[(474,1053),(527,1095),(705,1143),(696,1026),(560,1019)],14,7)
        skin_r('Prism',[(555,1008),(697,1009),(685,950),(618,948)],15)
        skin_r('Crystal White Pearl',[(467,1055),(534,1087),(650,1084),(614,1054),(530,1031)],17)
        for h in [0,10]:
            path('Stop',[(514,1082+h),(591,1103+h),(702,1128+h)],18,3.6)
        path('Stop',[(564,1029),(695,1034)],19,4)
        for j in range(6):
            path('Machined',[(619-j*8,951+j*9),(685,948+j*9)],17,1.6)
        section('Tail light '+hand,'electrical',(529,sg*274,230),'tailLights')
        lights=[(717,1155),(905,1181),(1099,1185),(1099,1018),
                (986,951),(898,933),(695,934),(710,1050)]
        edge=skin_r('Red lens',lights,11,6)
        tube('Gap',edge,4,7,True)
        skin_r('Ruby',[(727,1149),(906,1170),(1100,1174),(1100,1031),(1030,1010),(717,1014)],15,7)
        skin_r('Prism',[(710,1001),(1024,995),(935,944),(703,945)],17,6)
        for j in range(6):
            path('Brushed',[(708,952+j*8),(918+j*9,947+j*8)],19,1.55)
        path('Gloss',[(705,942),(727,1145)],19,3)
        for j in [0,12]:
            path('Stop',[(733,1137-j),(904,1152-j),(1074,1156-j),(922,1048-j),(718,1039-j)],18,5)
        # Wrap the side reflector over the rear shoulder up to the quarter.
        cap=[(4230,1012),(4230,1186),(4094,1172),(4083,1148),(4165,1053)]
        cap_edge=[side(x,z,sg,6) for x,z in densify(rounded(cap,10),11,True)]
        fan('Red lens',cap_edge,side(4168,1121,sg,14),RIGHT*sg)
        tube('Gap',cap_edge,3.2,7,True)
        for j in range(3):
            tube('Ruby',side_path([(4228,1094+j*28),(4175,1103+j*22),(4111,1152)],sg,13),6)
        section('Quarter '+hand)
        tube('Gap',side_path([(4184,1036),(4146,948),(4091,921),(3957,851),(3855,790),(3827,758)],sg,1),1.25)
        section('Rear bumper')
        lip = [(0,578),(494,578),(623,512),(963,512),(1099,484),
               (1099,356),(947,338),(786,333),(421,331),(0,331)]
        skin_r('Trim',lip,13,13)
        path('Gunmetal',[(47,526),(561,530),(631,477),(953,477),(1098,466)],22,7)
        skin_r('Red lens',[(686,464),(932,462),(885,383),(679,389)],20)
        skin_r('Ruby',[(706,452),(914,451),(876,400),(696,402)],25)
        path('Stop',[(704,439),(888,437)],27,2.7)
        path('Steel',[(0,409),(470,407),(547,353)],26,14)
    section('Liftgate')
    skin('Handle',[(-452,1024),(452,1024),(377,816),(-379,816)],6,back=True,r=25)
    block('Satin',(4577,0,919),(24,333,177),9)
    block('Gloss',(4591,0,919),(8,308,151),3)
    for y in [-118,118]:
        bolt((4596,y,976),BACK)
    strip('Chrome',[(-335,1029),(0,1039),(335,1029)],28,6,1,True)
    badge((4548,0,1118),BACK,147,72)
    section('Exhaust','body',(224,0,-175))
    lathe('Chrome',(4534,522,323),BACK,[(43,-104),(43,27),(43,32),(39,35),(36,32),(36,-89)],38)
    disc('Gap',(4558,522,323),BACK,36,4)
    block('Steel',(4060,522,313),(621,250,134),54)
    section('Liftgate')
    # Small raised chrome rear lettering, made from straight and curved strokes.
    shapes = {
        'F':[[(0,0),(0,1),(.78,1)],[(0,.52),(.6,.52)]],
        'O':[[(.12,0),(.64,0),(.78,.14),(.78,.84),(.64,1),(.12,1),(0,.84),(0,.14),(.12,0)]],
        'R':[[(0,0),(0,1),(.65,1),(.76,.9),(.76,.64),(.65,.52),(0,.52)],[(.33,.52),(.82,0)]],
        'E':[[(.78,0),(0,0),(0,1),(.78,1)],[(0,.5),(.63,.5)]],
        'S':[[(.78,1),(.12,1),(0,.89),(0,.6),(.12,.53),(.65,.53),(.78,.43),(.78,.13),(.65,0),(0,0)]],
        'T':[[(0,1),(.78,1)],[(.39,1),(.39,0)]],
        'U':[[(0,1),(0,.13),(.12,0),(.65,0),(.78,.13),(.78,1)]],
        'B':[[(0,0),(0,1),(.63,1),(.76,.88),(.76,.62),(.64,.5),(0,.5)],
             [(.64,.5),(.76,.4),(.76,.12),(.63,0),(0,0)]],
        'A':[[(0,0),(.38,1),(.45,1),(.84,0)],[(.14,.36),(.68,.36)]],
    }
    for word,start,h in [('FORESTER',337,23),('SUBARU',-577,22)]:
        for i,ch in enumerate(word):
            for path in shapes[ch]:
                strip('Chrome',[(start+(i*1.35+u)*h,783+v*h) for u,v in path],9,1.95,1,True)
