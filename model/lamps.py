"""Wrapped fascias, trim, grille, lighting and emblems."""
from geometry import *
from coachwork import fascia, tail_top, nose_top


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
        section('LED headlight '+hand,'electrical',(-481,sg*308,319),'headlights')
        def lens(mat,pts,d,r=6,lip=None):
            return skin(mat,pts,d,sg,r=r,lip=lip,step=13)
        def line(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg)
        shape = [(516,798),(550,916),(604,944),(783,971),(958,1003),(1075,1014),
                 (1035,932),(975,854),(902,818),(743,785),(680,804)]
        outline = lens('Gap',shape,9,11,'Satin')
        tube('Rubber',outline,5.8,9,True)
        inner = [(538,808),(566,916),(793,962),(1056,1004),(1014,927),(964,864),
                 (898,824),(749,796),(681,815)]
        lens('Gloss',inner,14)
        line('Reflector',[(534,805),(684,812),(743,791),(911,823),(977,858)],17,4)
        lens('Reflector',[(555,825),(579,900),(735,918),(745,829),(690,824)],19)
        lens('Steel',[(564,831),(587,899),(707,908),(664,838)],23)
        for i in range(14):
            x = 570+i*8.6
            line('Alloy' if i%3 else 'Chrome',[(x,834),(x+21,896+i*.45)],25,2.4)
        for i in range(3):
            line('Reflector',[(580,850+17*i),(686,857+17*i)],26,1.4)
        lens('Optic',[(690,838),(722,925),(850,953),(897,945),(875,844),(784,812)],24)
        # Deep circular projector with separate aluminium reflector and iris.
        p = fascia(sg*782,878,31)
        n = V((-1,.54*sg,0)).normalized()
        disc('Chrome',p,n,69,17,52,5)
        disc('Wheel Black',p+n*8,n,57,13,54,4)
        ring('Alloy',p+n*15,n,54,3.7,52)
        disc('Optic',p+n*14,n,46,10,48,4)
        ring('Reflector',p+n*19,n,39,3.2,48)
        disc('Lamp',p+n*19,n,31,5,48,2)
        disc('DRL',p+n*22,n,25,5,36,2)
        lens('Steel',[(882,838),(927,954),(1042,993),(972,890),(941,863)],18)
        lens('Amber',[(940,866),(962,933),(1016,951),(982,899),(962,873)],22,8)
        for x in range(954,994,8):
            line('Copper',[(x,875+1.02*(x-954)),(x+16,922+.43*(x-954))],24,1.3)
        # Signature bracket-shaped running light.
        line('Reflector',[(564,921),(653,940),(928,977),(1029,998)],28,9)
        paths = [[(564,916),(625,927),(911,964),(965,971)],
                 [(906,964),(865,851),(846,831),(754,809),(695,826)]]
        for path in paths:
            line('Reflector',path,30,13)
            line('DRL',path,37,8.2)
        line('Chrome',[(506,920),(548,917)],17,3.4)
        line('Rubber',[(978,856),(1051,814),(1100,776)],3,2.3)
        # Separate lamp washer cap and the bumper-to-fender shut line.
        section('Front bumper')
        cap = skin('Ice Silver',[(645,759),(727,767),(710,730),(624,724)],4,sg,r=8)
        tube('Steel',cap,1.65,6,True)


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
    front_lip = [(-1098,333),(-970,315),(-724,316),(-583,319),(-486,355),
                 (486,355),(583,319),(724,316),(970,315),(1098,333)]
    strip('Trim',front_lip,1,24)
    strip('Satin',[(x,z-23) for x,z in front_lip],-5,11)
    skid = [(-575,304),(-536,356),(-472,365),(472,365),(536,356),(575,304)]
    skin('Aluminum',skid,21,r=15,lip='Gunmetal')
    strip('Alloy',[(-558,325),(-508,362),(508,362),(558,325)],27,7)
    for x in [-369,-188,0,188,369]:
        skin('Gunmetal',[(x-64,334),(x+64,334),(x+73,296),(x-73,296)],26,r=9)
    for sg,hand in [(-1,'L'),(1,'R')]:
        section('Front bumper')
        def bezel(mat,points,d,r=18,lip=None):
            return skin(mat,points,d,sg,r=r,lip=lip,step=13)
        def path(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg)
        fog = [(613,542),(600,586),(635,632),(905,687),(968,681),(987,624),
               (961,400),(915,345),(763,339),(707,373)]
        rim = bezel('Ice Silver',fog,11,32,'Ice Silver')
        path('Handle',[(505,673),(755,712),(974,767),(1081,783)],7,4)
        path('Satin',[(621,608),(664,636),(915,675)],13,3.6)
        inset = [(651,574),(674,615),(912,651),(952,623),(926,408),(890,369),
                 (775,362),(739,381)]
        outline = bezel('Satin',inset,18,27,'Trim')
        tube('Gap',outline,6,8,True)
        chrome = [(684,574),(699,600),(909,626),(921,601),(900,409),(869,393),
                  (781,391),(763,404)]
        tube('Aluminum',bezel('Gloss',chrome,22,20),8.7,9,True)
        bezel('Liner',[(716,551),(732,588),(904,601),(906,540),(741,527)],27,11)
        path('Gunmetal',[(733,560),(903,580)],30,6)
        path('Alloy',[(732,519),(906,534)],29,5)
        section('Fog light '+hand,'electrical',(-543,sg*295,-88))
        bezel('Reflector',[(826,421),(823,502),(876,508),(879,423)],29,12)
        bezel('Lamp',[(840,430),(838,494),(864,497),(866,432)],34,7)
        for z in [447,466,485]:
            path('Reflector',[(838,z),(869,z+2)],36,1.45)


def tail():
    section('Rear bumper')
    for sg in [-1,1]:
        def skin_r(mat, points, d, r=8):
            return skin(mat,points,d,sg,True,r,'Satin')
        def path(mat,pts,d,rad):
            strip(mat,pts,d,rad,sg,True)
        section('Rear bumper')
        path('Gap',[(12,628),(473,630),(612,654),(653,707),(690,973),(725,1194)],5,3)
        path('Handle',[(39,635),(474,637),(548,665),(614,718)],6,5)
        path('Chrome',[(0,1039),(467,1044)],19,5)
        section('Tail light '+('R' if sg>0 else 'L'),'electrical',(529,sg*274,230),'tailLights')
        lights = [(477,1047),(520,1112),(737,1167),(1074,1183),(1033,1106),
                  (902,962),(812,934),(609,935),(566,956)]
        edge = skin_r('Red lens',lights,12,17)
        tube('Gap',edge,4,7,True)
        skin_r('Ruby',[(489,1050),(540,1100),(721,1155),(1054,1170),
                      (998,1079),(921,1012),(612,1015)],17,12)
        skin_r('Reflector',[(579,1007),(913,995),(848,945),(621,948)],18,8)
        for j in range(6):
            path('Steel',[(643,952+j*8),(843,947+j*8)],21,1.3)
        skin_r('Ice Silver',[(457,1052),(512,1101),(662,1105),(700,1087),(629,1057)],23)
        for j in [0,12]:
            path('Stop',[(499,1104-j),(719,1144-j),(990,1154-j),(861,1048-j),(581,1038-j)],26,4.7)
        path('Gloss',[(713,947),(735,1160)],24,3.4)
        section('Rear bumper')
        lip = [(0,578),(494,578),(623,512),(963,512),(1099,484),
               (1099,356),(947,338),(786,333),(421,331),(0,331)]
        skin_r('Trim',lip,13,13)
        path('Gunmetal',[(47,526),(561,530),(631,477),(953,477),(1098,466)],22,7)
        skin_r('Red lens',[(686,464),(932,462),(885,383),(679,389)],20)
        skin_r('Ruby',[(706,452),(914,451),(876,400),(696,402)],25)
        path('Stop',[(704,439),(888,437)],27,2.7)
        path('Steel',[(0,409),(470,407),(547,353)],26,14)
    skin('Handle',[(-452,1024),(452,1024),(377,816),(-379,816)],6,back=True,r=25)
    block('Satin',(4577,0,919),(24,333,177),9)
    block('Gloss',(4591,0,919),(8,308,151),3)
    for y in [-118,118]:
        bolt((4596,y,976),BACK)
    strip('Chrome',[(-335,1029),(0,1039),(335,1029)],28,6,1,True)
    badge((4548,0,1118),BACK,147,72)
    lathe('Chrome',(4534,522,323),BACK,[(43,-104),(43,27),(43,32),(39,35),(36,32),(36,-89)],38)
    disc('Gap',(4558,522,323),BACK,36,4)
    block('Steel',(4060,522,313),(621,250,134),54)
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
