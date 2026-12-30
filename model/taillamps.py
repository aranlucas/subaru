"""Moulded rears of the SK Forester's split combination lamps.

Dimensions are mm. The outer bolt boss uses the body drawing's datum. Rib
spacing, return depths and socket locations are estimated from part photos.
All of these details stay on their respective optical assembly.
"""
from geometry import *
from coachwork import fascia


def socket(p, axis, radius):
    """Keyed twist socket with a rubber seat and two locking tabs."""
    n = V(axis).normalized()
    u, v, _ = basis(n)
    disc('Rubber',p,n,radius+3.2,5,30,1)
    disc('Polymer',p+n*4,n,radius+1.8,6.8,32,1.6)
    disc('Tank',p+n*8,n,radius,6.4,30,1.3)
    for a in [0,pi]:
        t=u*cos(a)+v*sin(a)
        cylinder('Tank',p+n*10+t*(radius-6),p+n*10+t*(radius+1),2.55,10,.7)
    for sign in [-1,1]:
        disc('Rubber',p+n*11+u*(3.2*sign),n,2.62,2.4,16,.4)


def connector(p, n, along):
    """Small two-way plug, locking tang, and recessed terminals."""
    u=V(along).normalized()
    n=V(n).normalized()
    def cuboid(mat,a,b,d,sx,sy,sz,bevel=1):
        size=(sz,sx,sy) if abs(n.x)>.5 else (sx,sz,sy)
        block(mat,p+u*a+UP*b+n*d,size,bevel,segs=2)
    cuboid('Rubber',0,0,0,24,19,9,1.8)
    cuboid('Tank',0,0,9,19,14,16,1.5)
    cuboid('Porcelain',0,8,7.5,9,2.5,12,.85)
    cuboid('Porcelain',0,9.5,10,8,2,2,.65)
    for s in [-1,1]:
        cuboid('Gap',s*4.5,0,17.2,6.5,8,1,.35)
        cuboid('Brass',s*4.5,0,17.85,3.9,1.5,1,.3)


def rib(project, path, height=4., thickness=1.65):
    """Injection moulding web with a narrow rounded edge."""
    path = densify(path,9)
    root = [project(w,z,-1) for w,z in path]
    tip = [project(w,z,height) for w,z in path]
    grid('Polymer',[root,tip],smooth=False)
    tube('Polymer',tip,thickness*.5,6)


def liftgate_case(sign):
    # A continuous mounting deck under the painted garnish, interrupted
    # by two real through-slots. The visible red C is only the outer lens.
    n=-BACK
    u=RIGHT*sign
    def face_at(w,z,d):
        inset=9.5*ease((w-783)/64)*ease((4-d)/17)
        return fascia(w*sign,z,0,True)+BACK*d-u*inset
    def back(w,z,h=0):
        return face_at(w,z,-15-6*ease((815-w)/127)-h)
    def front(w,z,h=0):
        return face_at(w,z,3.8-h)
    def edges(w):
        hi=curve([(509,1027),(546,1063),(594,1091),(613,1101),(638,1117),
                  (704,1126),(813,1143),(844,1144),(847,1137)],w)
        lo=curve([(509,1019),(588,946),(632,937),(737,922),(835,918),(847,923)],w)
        return lo,hi
    border=[]
    # Both sides use the same perimeter and slot openings. Form each
    # recessed clip seat by rolling a square rim into an oval throat.
    spans=[(509,590,0),(590,630,1048),(630,710,0),(710,750,1075),(750,847,0)]
    for left,right,z in spans:
        count=8 if z else max(7,round((right-left)/6))
        stations=seq(count,left,right)
        limits=[edges(w) for w in stations]
        for fn,mat,normal in [(front,'Red lens',BACK),(back,'Polymer',n)]:
            for top,bottom in ([(True,True)] if not z else [(False,True),(True,False)]):
                rows=[]
                for v in seq(5):
                    rows.append([fn(w,mix(lo if bottom else z+17,hi if top else z-17,v))
                                 for w,(lo,hi) in zip(stations,limits)])
                grid(mat,rows,outside=normal)
        border+=stations[:-1]
        if not z:continue
        w=(left+right)/2
        square=[(1,a) for a in seq(8,-1,1)[:-1]]+[(a,1) for a in seq(8,1,-1)[:-1]]
        square+=[(-x,-y) for x,y in square]
        angles=[atan2(y,x) for x,y in square]
        rims=[]
        for fn,normal in [(front,BACK),(back,n)]:
            contour=[fn(w+20*x,z+17*y) for x,y in square]
            def ring_at(rx,ry,h,power=.42):
                def f(x):return (abs(x)**power)*(1 if x>0 else -1)
                return [fn(w+rx*f(cos(t)),z+ry*f(sin(t)),h) for t in angles]
            hood=ring_at(17.8,15.7,-1.3)
            throat=ring_at(14.3,13.2,2.9)
            edge=ring_at(5,6.6,4.2,.88)
            grid('Red lens' if fn==front else 'Polymer',[contour,hood,throat],True,outside=normal)
            grid('Gloss',[throat,edge],True,outside=normal)
            tube('Rubber',throat,1.08,7,True)
            rims.append(edge)
        grid('Rubber',rims,True)
    border.append(847)
    rim=[(w,edges(w)[1]) for w in border]+[(w,edges(w)[0]) for w in reversed(border)]
    grid('Polymer',[[fn(w,z) for w,z in rim] for fn in [front,back]],True)
    tube('Rubber',[back(w,z) for w,z in rim],1.64,7,True)
    # Cast-in ribs step around the upper clips, socket and harness.
    for pts in [[(553,1058),(580,1065),(600,1074),(666,1092),(744,1100),(834,1116)],
                [(571,1007),(621,1014),(641,1029),(693,1047),(807,1057)],
                [(614,960),(627,982),(671,988),(708,973),(824,984)],
                [(623,1081),(638,1061),(639,1041),(653,1028),(654,1001),(648,939)],
                [(784,1132),(778,1110),(773,1044),(780,981),(779,925)],
                [(812,1134),(812,1066),(829,1027),(832,979)],
                [(707,932),(707,981),(734,1005),(824,1009)],
                [(646,1117),(669,1085),(675,1059)]]:
        rib(back,pts,5.8)
    # Five fixing points, including the upper tongue under the garnish.
    for w,z in [(551,1028),(628,1094),(709,1030),(828,1063),(825,941)]:
        root=back(w,z)
        cylinder('Trim',root+BACK*4,root+n*7,10.5,22,1.8)
        disc('Steel',root+n*7,n,6.1,2.3,20,.3)
        cylinder('Aluminum',root+n*6,root+n*23,3.4,15,.8)
        for d in [12,15.5,19]:ring('Brushed',root+n*d,n,3.4,.34,14,5)
    for w,z in [(625,980),(755,960),(822,1129),(800,1006)]:
        disc('Trim',back(w,z,1),n,7.8,6,18,1)
        bolt(back(w,z,4),n,4,'Brushed')
    # Reverse light well, asymmetric foam gasket and wire leads.
    center=back(676,974,15)
    disc('Trim',center-n*7,n,31.5,25,36,4.3)
    for i in range(7):
        a=tau*i/7
        d=u*cos(a)+UP*sin(a)
        cylinder('Polymer',center-n*14+d*33,center+n*5+d*27,2.7,9)
    seal=[(645,979),(660,1014),(692,1031),(720,1029),(730,1004),
          (720,970),(703,951),(676,944),(653,951)]
    line=rounded(seal,9)
    def edge(k,h):
        return [back(mix(687,w,k),mix(987,z,k),h) for w,z in line]
    grid('Rubber',[edge(1,4),edge(1,18),edge(.93,20),edge(.76,20),edge(.76,8)],True)
    socket(center+n*5,n,13.6)
    connector(back(705,994,24),n,u)
    for j,mat in [(-1,'Rubber'),(1,'Coolant')]:
        pipe(mat,[center+n*16+u*(3.2*j),center+n*24+u*(3.2*j),
                  back(683+j*3,965,43),back(700+j*3,972,37),
                  back(705+j*3,984,30)],1.52,8)


def quarter_case(sign, outline, wrap, skin):
    # Front and back surfaces follow the same lens outline. The backplate
    # flattens towards the quarter, leaving room for the bulb and plug.
    n=-RIGHT*sign
    def outside(w,h):
        return fascia(sign*w,h,0,True)
    def rear(w,h,d=0):
        p=outside(w,h)
        drop=5.6+36.4*ease((w-874)/102)
        p.x=mix(p.x,4350,.035)-4
        # The case narrows over the forward tip of the lens. Tuck the
        # upper gasket under the pressed return at the foot of the pillar.
        nose=ease((4336-p.x)/68)*ease((h-1102)/36)
        drop-=22*nose
        p.z=mix(h,1051,.048)-2*nose
        return p+n*(drop+d)
    def back(w,z,d=0):
        return rear(*wrap(w,z),d)
    uv=[wrap(w,h) for w,h in outline]
    plate=skin('Polymer',uv,0,sign,True,14,step=10,surface=rear)
    edge=densify(rounded(uv,14),10,True)
    lip=[outside(w,h) for w,h in edge]
    grid('Polymer',[lip,[mix(p,r,.88)-n*1.4 for p,r in zip(lip,plate)],plate],True)
    tube('Rubber',plate,1.65,7,True)
    # Reinforcing grid changes pitch at the point where the moulding
    # turns the corner. The small connector tray sits under the upper fin.
    for z,w0,w1 in [(943,879,1015),(963,889,1077),(985,882,1096),
                    (1011,885,1117),(1049,878,1152),(1106,895,1188),
                    (1146,899,1187)]:
        rib(back,[(w0,z),(w1,z+6)],4.3)
    for w,z in [(899,943),(919,948),(938,945),(962,948),(1010,952),
                (1040,978),(1070,998),(1131,1045)]:
        rib(back,[(w,z),(w+2,1160)],5.2)
    rib(back,[(1016,949),(1090,991),(1168,1061),(1192,1128)],6)
    for w,z in [(887,948),(1161,1099),(1022,1150)]:
        disc('Rubber',back(w,z,3),n,9,6,17,1)
        ring('Polymer',back(w,z,4),n,11,1.2,20,6)
    # Stamped tab centres follow the body repair drawing. Carry the
    # brackets through to the plate rather than hanging a single bolt
    # in space. Separate base strips leave the lower tab window open.
    mount=V(spec.handed(spec.TAIL_TAB,sign))
    def bracket(x,z,lower):
        def wall(y0,y1,z0,z1,width=4.5,shift=0):
            block('Polymer',(x+shift,sign*(y0+y1)*.5,z+(z0+z1)*.5),
                  (width,y1-y0,z1-z0),1.3,segs=2)
        y=mount.y*sign
        wall(y+42,816,-17,18)
        wall(y+49,807,-22,-16,24)
        wall(y+43,811,16,21,24)
        for offset in [-1,1]:
            # The triangular webs carry the load back to the case.
            def triangle(dx):
                return [V((x+dx,sign*a,z+b)) for a,b in
                        [(y+19,-7),(y+98,-7),(y+98,offset*34+6)]]
            for dx in [-5,5]:
                a,b=triangle(dx-1.1),triangle(dx+1.1)
                face('Polymer',a,-BACK)
                face('Polymer',b,BACK)
                grid('Polymer',[a,b],True)
        wall(y+13,y+45,-19,-14)
        wall(y+13,y+45,14,19)
        if not lower:wall(y+15,y+45,-15,15)
        wall(y+7,y+16,-18,18)
        wall(y+40,y+46,-18,18)
        end=V((x,sign*y,z))
        lathe('Trim',end,BACK,[(5.3,-4),(11.2,-4),(13,-2.4),
                               (13,2.4),(11,4),(5.3,4)],24)
        if not lower:
            disc('Steel',end,BACK,6.5,10,20,1.1)
            bolt(end+BACK*5,BACK,6.6)
    bracket(mount.x,mount.z,False)
    bracket(mount.x+31,mount.z-124,True)
    holder=back(998,970,21)
    disc('Trim',holder-n*6,n,27.6,42,30,4)
    socket(holder+n*15,n,13.8)
    junction=back(1051,1044,27)
    block('Trim',junction-n*10,(38,31,31),5)
    connector(junction,n,BACK)
    for j,mat in enumerate(['Rubber','Coolant','Red']):
        x=j*4-4
        pipe(mat,[holder+n*25+BACK*x,holder+n*34+BACK*x,
                  holder+n*36+UP*16+BACK*x,back(1022+x,983,43),
                  back(1039+x,1012,32),junction-UP*10+BACK*x],1.66,8)
    # Short locating pin ahead of the outer connector.
    pin=back(1054,1076,4)
    disc('Rubber',pin,n,7,9,18)
    lathe('Tank',pin,n,[(4,4),(4,12),(6,13),(4,17),(3.3,21),(0,23)],
          18,False,False)
