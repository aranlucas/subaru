"""US SK liftgate, split combination lamps, step moulding and rear valance."""
from geometry import *
from coachwork import bumper_base, fascia
from taillamps import liftgate_case, quarter_case


def build_rear(skin, strip, badge):
    # The inboard and outboard units share a common split at the liftgate
    # opening. Parallel optical flutes cover the clear chambers. The clear
    # sections have individual prismatic details under a smoked edge seal.
    for sign,hand in [(-1,'L'),(1,'R')]:
        def wrap(w,z):
            # The forward end of the outer lens climbs the quarter,
            # while its inboard edge stays level with the gate lamp.
            a=ease((w-883)/138)
            shoulder=ease((z-1015)/146)
            front=ease((w-1076)/124)
            # A rounded cap meets the gate at the top of its C. The
            # reflector then pitches down and wraps into the quarter.
            # The reverse and indicator chambers share a nearly level
            # cut line. Only the forward tip hooks up into the shoulder.
            height=z-25*a*shoulder-15*(1-a)*shoulder*ease((w-859)/12)
            height-=front*5*shoulder+6*ease((w-858)/68)*ease((1000-z)/80)
            height-=14*ease((w-865)/41)*ease((1091-z)/96)*ease((z-920)/66)
            # The red light pipe is broadest at the hatch opening. Turn
            # the lower arm under the painted brow, keeping a rounded C.
            height-=12*ease((w-612)/102)*ease((1128-w)/178)*ease((z-1098)/60)
            height-=13*ease((w-481)/83)*ease((829-w)/77)*ease((z-978)/36)*ease((1106-z)/51)
            height-=5*ease((690-w)/130)*ease((1008-z)/41)
            w+=35*ease((w-537)/134)*ease((849-w)/71)*ease((z-1011)/44)*ease((1142-z)/29)
            toe=ease((w-895)/171)*ease((1035-z)/102)
            tip=ease((w-1058)/101)*ease((1146-z)/78)
            reach=w-40*ease((w-969)/205)-39*toe-32*tip
            return reach,height+8*ease((w-871)/65)*ease((1017-z)/85)
        def face_on(mat,points,depth,radius=7,lip=None):
            if min(p[1] for p in points)>890:points=[wrap(*p) for p in points]
            return skin(mat,points,depth,sign,True,radius,lip,9)
        def rail(mat,points,depth,radius,loop=False):
            if min(p[1] for p in points)>890:points=[wrap(*p) for p in points]
            strip(mat,points,depth,radius,sign,True,loop)
        def optical_rows(start,end,z0,z1,depth,n):
            rows=[]
            for u in seq(6):
                z=mix(z0,z1,u)
                row=[]
                for j in range(n*2+1):
                    w=mix(start(u),end(u),j/(2*n))
                    u1,v1=wrap(w,z)
                    row.append(fascia(sign*u1,v1,depth+(j%2)*2.15,True))
                rows.append(row)
            grid('Prism',rows,smooth=False,outside=BACK)
            for v in [.086,.275,.49,.711,.908]:
                z=mix(z0,z1,v)
                rail('Reflector',[(start(v),z),(end(v),z)],depth+1.84,.74)
        section('Gate light '+hand,'electrical',(717,sign*252,380),'tailLights')
        liftgate_case(sign)
        # Inboard C-shaped light guide surrounds the painted garnish.
        housing=[(598,1105),(614,1125),(638,1134),(795,1164),(851,1165),
                 (859,1020),(847,911),(725,916),(622,931),(573,942),(492,1021),
                 (738,1063),(746,1104)]
        surround=face_on('Gloss',housing,7,9,'Trim')
        tube('Gap',surround,3,9,True)
        clear=[(508,1018),(841,1012),(839,919),(743,921),(616,937),(572,953)]
        edge=face_on('Prism',clear,11,11)
        tube('Machined',edge,2.4,7,True)
        optical_rows(lambda t:624-74*t,lambda t:733,946,1009,13,19)
        for k in range(7):
            rail('Reflector',[(724,933+k*10),(836,927+k*11)],14,1.6)
            rail('Brushed',[(735,937+k*10),(836,931+k*11)],13,1.2)
        for j in range(5):
            rail('Chrome',[(608+j*5,947),(558+j*6,1004)],15,1.2)
        red=[(599,1107),(619,1133),(793,1160),(849,1159),(854,1017),
             (613,1004),(566,1002),(501,1018),(721,1060),(729,1099)]
        edge=face_on('Red lens',red,15,10,'Red lens')
        tube('Gloss',edge,2.1,8,True)
        face_on('Ruby',[(628,1122),(823,1152),(840,1149),(841,1028),
                        (616,1010),(529,1017),(751,1051),(761,1114)],17,8)
        sill=[(840,1021),(565,1013)]
        return_edge=[(552,1019),(744,1050)]
        outline=[(609,1110),(647,1123),(838,1149),*sill,*return_edge,
                 (761,1061),(766,1095),(758,1107),(611,1108)]
        rail('Stop',rounded(outline,[0,10,12,10,4,4,13,9,10,10,0]),20,2.5)
        # Deep red internal baffle and clear secondary surface of the light guide.
        face_on('Red lens',[(754,1105),(795,1110),(792,1055),(755,1045)],20.8,9)
        rail('Ruby',[(774,1116),(796,1106),(795,1062),(780,1046)],22,2.2)
        rail('Ruby',[(676,1135),(782,1151),(846,1156)],21,3.2)
        for j in range(11):
            w=793+j*4.9
            rail('Red lens',[(w,1029),(w+5,1140)],17.9,.8)
        # Interpolate the two actual wrapped edges of the light pipe.
        # Wrapping individual flutes independently pulls their feet down
        # into the clear reversing lens where the garnish arches away.
        def arm(segment,w):
            x0,z0=wrap(*segment[0])
            x1,z1=wrap(*segment[1])
            return mix(z0,z1,(w-x0)/(x1-x0))
        for w in seq(21,597,761):
            low=arm(sill,w)+3.4
            high=arm(return_edge,w)-3.4
            tube('Ruby',[fascia(sign*w,z,17.6,True) for z in seq(3,low,high)],.82,6)
        # Moulded split wall behind the edge seal, continuous to the case.
        def parting_wall(path,depth,seal):
            wall=[wrap(*p) for p in densify(path,6)]
            rows=[[fascia(sign*w,h,k,True) for w,h in wall] for k in [-3,depth-3,depth]]
            grid('Gloss',rows)
            tube('Gloss',rows[-1],seal,8)
        parting_wall([(848,914),(859,1022),(852,1163)],19,2.45)
        # The on-body lens goes around the entire corner with no seam
        # between the rear view and the side reflector.
        section('Tail light '+hand,'electrical',(529,sign*274,230),'tailLights')
        outline=[(868,1173),(939,1186),(1120,1180),(1199,1167),(1211,1141),
                 (1169,1054),(1080,957),(1017,923),(931,921),(857,914),(868,1021)]
        quarter_case(sign,outline,wrap,skin)
        border=face_on('Gloss',outline,11,14,'Trim')
        tube('Gap',border,3.2,8,True)
        shell=[(871,1167),(930,1178),(1115,1173),(1198,1156),(1201,1136),
               (1160,1051),(1120,1012),(872,1014)]
        edge=face_on('Red lens',shell,14,13,'Red lens')
        tube('Red lens',edge,3.2,8,True)
        face_on('Ruby',[(875,1163),(938,1173),(1110,1167),(1194,1149),(1182,1124),
                        (1093,1125),(1020,1026),(879,1021)],16,10)
        # The gate side is a deep, smoked chamber. Next to it a bright
        # reflector turns the corner around a darker window.
        for w in [888,908,929]:
            rail('Red lens',[(w,1033),(w+7,1154)],17.8,3.5)
        face_on('Red prism',[(960,1030),(966,1158),(1024,1158),(1028,1112),(1008,1030)],18.6,5)
        face_on('Red prism',[(1022,1158),(1148,1151),(1186,1141),(1174,1115),(1026,1112)],18.6,5)
        rail('Gloss',rounded([(1012,1030),(1033,1111),(1174,1111)],[0,9,0]),19.4,2.8)
        rail('Red lens',[(958,1030),(964,1159)],19.2,2.6)
        reflector=[(1018,1029),(1039,1105),(1174,1104),(1151,1054),(1118,1029)]
        face_on('Red lens',reflector,18)
        for j in range(12):
            z=1035+j*6.5
            rail('Ruby',[(1030+j*1.6,z-2),(1116+j*4.6,z-2)],19.2,.9)
        turn=[(870,1002),(1115,1002),(1012,938),(934,931),(862,925)]
        edge=face_on('Prism',turn,15,9)
        tube('Brushed',edge,2.35,7,True)
        optical_rows(lambda t:875,lambda t:974+44*t,934,996,17,19)
        # The bulb is amber, the fluted cover in front of it is clear.
        # Recess the amber optic between the silver lower sill and
        # upper rail, then lay the finer clear flutes across its face.
        face_on('Copper',[(880,984),(887,992),(936,992),(943,975),
                          (940,950),(926,939),(883,938)],19.4,6)
        for i in range(10):
            v=i/9
            start=879+9*(2*v-1)**2
            stop=942-11*(2*v-1)**2
            h=942+5.1*i
            rail('Amber',[(start,h),(907,h+1.3*sin(v*14)),(stop,h+.6)],20.2,2.25)
        for i,w in enumerate(range(881,957,6)):
            rail('Prism' if i%3 else 'Reflector',[(w,935),(w+1,996)],21.5,.78)
        for z in range(940,995,10):
            rail('Chrome',[(877,z),(968,z)],22.4,.73)
        rail('Chrome',[(871,1005),(1112,1005)],18,2.55)
        parting_wall([(861,917),(871,1020),(866,1165)],18,2.55)
        section('Rear reflectors','body',(1100,0,0),'rearBumper')
        # The red reflector sits inside a sloping rim.
        edge=[(715,449),(754,452),(931,447),(942,439),(935,348),(766,346)]
        face_on('Gap',edge,23,14,'Trim')
        optic=[(738,437),(922,434),(914,359),(778,361)]
        red=face_on('Red prism',optic,25,11)
        tube('Red lens',red,2.8,8,True)
        face_on('Red prism',[(742,434),(916,431),(911,362),(781,364)],27,8)
        # One shallow vertical break separates the two reflector fields.
        rail('Red prism',[(836,366),(828,430)],27.6,1.3)
    section('Rear bumper')
    def strip_rear(mat,coords,depth,radius,closed=False):
        strip(mat,coords,depth,radius,1,True,closed)
    # A single moulding spans both halves. A physical top return creates
    # the shadowing under the tailgate, even with the gate swung up.
    # Keep a real opening around the exhaust. Each row terminates on
    # the same rim and the lower face folds inward under the vehicle.
    def panel(w,t):
        # The painted corner rolls down into a dogleg above the
        # reflector. Past the crown it sweeps up the side of the cover.
        cap=curve([(0,581),(600,580),(655,577),(686,565),(710,544),
                   (744,506),(779,488),(826,485),(906,481),(978,478),
                   (1051,467),(1106,463),(1180,473),(1255,479)],abs(w))
        z=mix(bumper_base(w,True)-10,cap,t)
        depth=9.5-5*ease((.115-t)/.115)+5.5*ease((.95-t)/.15)
        depth-=ease((abs(w)-933)/64)*2.2
        return fascia(w,z,depth,True)
    wlist=seq(355,-1255,1255)
    valance=[[panel(w,t) for w in wlist] for t in seq(26)]
    grid('Trim',valance,outside=BACK)
    grid('Trim',[valance[-1],[fascia(w,p.z-2,-5,True) for w,p in zip(wlist,valance[-1])]])
    grid('Satin',[valance[0],[fascia(w,p.z+2,-58,True) for w,p in zip(wlist,valance[0])]])
    tube('Rubber',valance[-1],2.15,8)
    lip=[panel(w,0) for w in seq(68,446,626)]
    tube('Satin',lip,3.2,9)
    grid('Brushed',[[p-BACK*39+UP*1 for p in lip],[p-BACK*130-UP*37 for p in lip]])
    # A continuous embossed surface from the lower edge to the horizontal
    # reveal. The exhaust scallop is part of the boundary, never bridged by
    # a trim strip or covered by a rectangular plate.
    def contour(w):
        return curve([(0,408),(403,408),(433,414),(457,440),(477,461),
                      (501,465),(596,465),(633,447),(700,332)],abs(w))
    stations=seq(190,-694,694)
    relief=[]
    for t,d in [(0,10),(.09,12),(.59,14),(.69,16),(.81,22),(.91,23),(.974,20),(1,13)]:
        relief.append([fascia(w,mix(bumper_base(w,True)-9,contour(w),t),d,True) for w in stations])
    grid('Satin',relief,outside=BACK)
    grid('Trim',[[p+BACK*1.2 for p in row] for row in relief[3:6]],outside=BACK)
    grid('Trim',[relief[0],[p-BACK*43 for p in relief[0]]])
    # Each reflector sits in a recess, exposing the rim upon removal.
    for sg in [-1,1]:
        shape=[(710,453),(752,456),(934,452),(947,441),(939,344),(762,342)]
        skin('Air guide',shape,21,sg,True,13,'Satin',10)
    for hand in [-1,1]:
        strip_rear('Gap',[(hand*428,401),(hand*425,314)],23,1.2)
    toe=[(-511,519),(-465,519),(-465,478),(-511,478)]
    tube('Gap',skin('Trim',toe,18.5,back=True,r=6),1.2,6,True)
    sill=[(-631,633),(631,633),(644,581),(-644,581)]
    skin('Satin',sill,8,back=True,r=7,lip='Trim',step=9)
    for j in range(-4,5):
        x=j*135
        # Broad raised treads, cut at an angle, lean out from the centre.
        lean=0 if not j else (1 if j>0 else -1)
        tread=[(x-59,624),(x+59,624),(x+59,597),(x-59,597)]
        skin('Trim',[(w-lean*(z-610)*.9,z) for w,z in tread],14.5,back=True,r=5,lip='Satin',step=9)
    section('Liftgate')
    # Broad painted brow between the two light units.
    brow=[(-783,1099),(-589,1103),(0,1106),(589,1103),(783,1099),(776,1043),
          (492,1012),(0,1014),(-492,1012),(-776,1043)]
    skin('Crystal White Pearl',brow,9,back=True,r=11,lip='Handle',step=8)
    strip_rear('Gap',[(-501,1018),(-489,1013),(-330,1015),(0,1017),(330,1015),(489,1013),(501,1018)],9.8,1.65)
    badge((4598,0,1061),V((1,0,.226)),143,68)
    # A blank frame with a rolled outer edge, recessed centre and four
    # standoffs that meet the pressed shelf. Keep the face free of text.
    block('Blackout',(4529,-5,890),(7,328,164),3.4)
    block('Liner',(4532,-5,889),(3,305,149),1.3)
    rim=[]
    for x,w,h,r in [(4527,162,80,12),(4529,166,84,14),(4538,166,84,14),
                    (4541,164,82,12),(4542,160,78,9),(4541,154,75,7),
                    (4538,151,73,6),(4533,151,73,6)]:
        outline=rounded([(-w,h),(w,h),(w,-h),(-w,-h)],r,7)
        rim.append([V((x,y-5,z+890)) for y,z in outline])
    grid('Satin',rim,True,outside=BACK)
    for sg in (-1,1):
        for z in [826,951]:
            y=sg*95-5
            mount=fascia(y,z,0,True)
            cylinder('Satin',mount-BACK*2,(4528,y,z),14,20)
            disc('Gap',(4534,y,z),BACK,8.3,4,18,1)
            ring('Steel',(4536,y,z),BACK,6.3,1.05,21,6)
            bolt((4536,y,z),BACK,5.1,'Brushed' if z>890 else 'Gunmetal')
        block('Trim',(4560,sg*243,1013),(62,102,16),7)
        block('Prism',(4564,sg*243,1006),(51,78,8),3)
    block('Trim',(4568,0,1014),(50,174,19),8)
    block('Gloss',(4564,-62,1006),(39,34,27),9)
    disc('Optic',(4582,-62,1004),V((1,0,-.34)),10,7,25,1.1)
    ring('Steel',(4586,-62,1003),V((1,0,-.34)),8.6,1.1,23,6)
    for word,center,z,width,height in [('SUBARU',-651,839,207,22),
                      ('AWD',-624,808,107,14),('FORESTER',623,838,265,22)]:
        # The chrome sits on a narrow dark bonding pad. Roll the outer
        # edge so the badge catches the studio lights at oblique angles.
        def legend(x,y,d):
            return fascia(center+width*x+height*.14*y,z+height*y,5.6+6.4*d,True)
        def backing(x,y,d):
            return fascia(center+width*x+height*.14*y,z+height*y-1.35,1.6+2.8*d,True)
        lettering('Rubber',word,backing,.033)
        lettering('Chrome',word,legend,.010,bevel=.012)
    strip_rear('Chrome',[(-710,806),(-656,806)],7,2.1)
    section('Exhaust','body',(224,0,-175))
    # Slip joint, dark rolled tip and a deeply recessed pipe bore.
    lathe('Steel',(4476,528,343),BACK,[(33,-88),(33,27),(34,53),(32,56),(30,54),(29,-57)],48)
    ring('Brushed',(4532,528,343),BACK,31.4,1.9,48,9)
    disc('Shadow',(4480,528,343),BACK,30,5)
    cylinder('Steel',(4292,528,343),(4416,528,343),31,24)
    block('Gunmetal',(4051,522,355),(607,231,148),73)
    for x in (3817,4282):
        disc('Steel',(x,522,354),BACK,77,13,28,5)
    ring('Liner',(4531,528,343),BACK,28.7,2.1,44)
