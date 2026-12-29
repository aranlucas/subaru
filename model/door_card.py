"""Door trim built in the door's frame, including the switch pockets."""
from geometry import *


def release(mid,sg):
    inside=-sg*RIGHT
    def p(dx,dz,d):
        return V((mid+.9*dx,sg*(688-d),997+dz*.88-.03*dx))
    # The release lever turns down towards a gloss black cup. A narrow
    # silver surround rolls around both the bottom edge and the thumb end.
    outline=rounded([(-127,40),(109,40),(92,-26),(76,-39),(-8,-39),(-48,-25)],
                    [6,7,13,15,17,13],6)
    ring_at=lambda scale,d:[p(x*scale,z*scale,d) for x,z in outline]
    grid('Dash grain',[ring_at(1.1,0),ring_at(1.045,11),ring_at(1,13)],True)
    grid('Interior silver',[ring_at(1,13),ring_at(.978,15),ring_at(.926,15),ring_at(.887,10)],True)
    grid('Instrument',[ring_at(.887,10),ring_at(.76,6)],True)
    face('Vent black',ring_at(.76,6),inside)
    lever=[(-85,29),(-5,-21),(39,-22),(74,-17),(83,-7),(45,-10),
           (3,-8),(-53,29)]
    slab('Piano black',[p(x,z,8) for x,z in rounded(lever,7,4)],inside*14)
    path=spline([(-85,27),(-48,4),(-6,-17),(31,-21),(65,-17),(76,-11)])
    tube('Interior silver',[p(x,z,24) for x,z in path],3.6)
    block('Dash grain',p(45,15,11),(34,13,24),5,(0,.069,0))
    block('Ruby',p(35,16,19),(6,3,11),1)
    tube('Garnish',[p(57,z,18) for z in range(9,23)],1.4,5)


def contact_pad(mid,sg,master):
    # A single plane is shared by the bezel, inset paddles and markings.
    pitch=.32
    def p(dx,dy,h):
        return V((mid+dx*cos(pitch)+h*sin(pitch),sg*(642+dy),
                  915-dx*sin(pitch)+h*cos(pitch)))
    def rect(mat,dx,dy,h,a,b,c,r):
        block(mat,p(dx,dy,h),(a,b,c),r,(0,pitch,0),3)
    rect('Dash grain',0,0,-9,207,74,24,12)
    rect('Piano black',0,0,2,196,65,6,3)
    rect('Vent black',0,0,5,181,54,4,2)
    if master:
        mirror=p(-68,0,10)
        axis=V((sin(pitch),0,cos(pitch)))
        disc('Instrument',mirror,axis,19,8,23,2)
        ring('Garnish',mirror+axis*4,axis,13,1.1,23)
        for y in [-12,12]:
            rect('Garnish',-34,y,9,18,20,7,3)
            rect('Thread',-34,y,12.6,5,6,.7,.25)
    for i in range(4 if master else 1):
        dx,dy=(-1+(i//2)*45,-13+(i%2)*26) if master else (17,0)
        rect('Garnish',dx,dy,8,35,21,9,3)
        rect('Instrument',dx+6,dy,12,27,19,7,3)
        rect('Printed ink',dx-3,dy,15.75,2,11,1,.4)
    if not master:
        rect('Instrument',-22,0,9,26,24,8,3)
        rect('Thread',-22,0,13.3,8,6,.8,.3)


def door(sg,hand,front):
    inward=-RIGHT*sg
    from coachwork import belt,glass_y
    start,end,release_x=(1511,2509,1922) if front else (2599,3452,2749)
    card=section(('Front door ' if front else 'Rear door ')+hand)
    first=len(card.vertices)
    edges=[(start,516),(start,1071),(start+32,1088),(end-13,1098),(end,1048)]
    if front:edges.extend([(end,492),(end-84,443)])
    else:edges.extend([(end,787),(end-111,676),(end-229,468)])
    edges.extend([(start+125,451),(start+26,477)])
    slab('Dash grain',[(x,sg*747,z) for x,z in rounded(edges,30)],inward*42)
    xs=seq(41,start,end)
    def rail(x,z,y):
        u=(x-start)/(end-start)
        return V((x,sg*(y+11*(2*u-1)**2),z+12*u+5*u**4))
    rows=[[rail(x,z,d) for z,d in [(1006,727),(1013,695),(1029,682),(1041,678),
              (1065,678),(1088,686),(1094,692),(1096,701),(1096,739),(1086,757)]] for x in xs]
    # Roll the cap back to the inner window scraper. The glass is
    # outboard of this seal through the full travel of the pane.
    for row,x in zip(rows,xs):
        y=glass_y(x,belt(x))
        row[-1:]=[rail(x,1095,y-46),rail(x,1091,y-26),rail(x,1075,y-25)]
    grid('Dash grain',rows,outside=inward)
    for row in (rows[0],rows[-1]):face('Dash grain',row)
    tube('Weatherstrip',[row[-2]+UP*5 for row in rows],6.5,8)
    tube('Thread',[rail(x,1061,677.5) for x in xs],.81,5)
    tube('Vent black',[rail(x,1038,677) for x in xs],3.9)
    grid('Carbon trim',[[rail(x,z,y) for x in xs] for z,y in
          [(1041,688),(1030,682),(1012,680),(964,686),(945,684),(920,695),(866,705)]],outside=inward)
    # Rising cloth panel tucks underneath the handle and returns at the
    # trailing edge of the door. The upper and lower mouldings share it.
    h=release_x
    ex=end-9
    curve_x=seq(44,h-141,ex)
    def silhouette(x):
        a=(x-h)/(ex-h)
        return curve([(-.52,892),(-.2,917),(.03,933),(.23,941),(.34,972),
                      (.54,1049),(.615,1096),(.96,1112),(1,1106)],a)
    def base(x):
        return curve([(-.52,873),(-.2,822),(.27,760),(.68,754),(.86,766),(1,812)],
                     (x-h)/(ex-h))
    def skin(x,t):
        u=clamp((x-h)/(ex-h))
        y=680-12*sin(pi*t)-9*ease((u-.48)/.16)+16*(1-ease((x-h+141)/78))
        return V((x,sg*y,mix(base(x),silhouette(x),t)))
    patch('Door fabric',skin,curve_x,14,inward)
    top=[skin(x,1) for x in curve_x]
    tube('Seat binding',top,2,6)
    grid('Door fabric',[top,[p-inward*21-UP*3 for p in top]])
    for t in [0,1]:
        line=[skin(curve_x[-1 if t else 0],a) for a in seq(16)]
        grid('Door fabric',[line,[q-inward*36 for q in line]])
    # Continuous padded armrest with a dropped shoulder behind the
    # window switch bank and the pull pocket facing upwards.
    rail_pts=[(-137,925),(-108,944),(-65,948),(15,918),(145,863),
              (216,857),(293,863),(369,851),(430,818),(481,804)]
    stop=min(h+481,ex-14)
    def mid(x):return curve(rail_pts,x-h)
    def arm(x,a,b):
        ed=ease((x-h+137)/57)*ease((stop-x)/127)
        return V((x,sg*(699-b*ed),mid(x)+a*ed))
    profile=[(-92,0),(-94,45),(-88,68),(-80,83),(-66,91),(-44,99),
             (-27,101),(-11,96),(-4,88),(0,77),(0,15),(-4,0)]
    arm_x=seq(51,h-136,stop-.5)
    grid('Door fabric',[[arm(x,a,b) for a,b in profile] for x in arm_x],True,outside=inward)
    for y,z in [(96,-44),(98,-38)]:
        tube('Thread',[arm(x,z,y+4) for x in arm_x[3:-3]],.83,5)
    grid('Seat binding',[[arm(x,a,b) for a,b in [(-94,13),(-96,46),(-89,68),(-81,83)]]
                         for x in arm_x[1:-1]],outside=-UP)
    pocket=min(h+254,stop-74)
    block('Instrument',(pocket,sg*660,862),(157,42,32),14,(0,-.037,0))
    block('Gap',(pocket,sg*660,878),(137,26,5),2)
    release(h,sg)
    contact_pad(h+54,sg,front and sg<0)
    # Bottom tray and speaker with a formed lip that follows the pocket.
    center=h+(200 if front else 300)
    w=373 if front else 261
    block('Dash grain',(center,sg*672,557),(w,82,125),32)
    block('Vent black',(center,sg*664,615),(w-41,49,23),10)
    # Recess below the elbow pad. The same extrusion sweeps around
    # the bottle holder, with an inset along the pull for the fingers.
    sweep=spline([(-111,834),(-46,804),(22,755),(132,701),(261,696),
                   (338,696),(397,684),(454,690)],7)
    back=[[V((h+dx,sg*(697-d),z+rise)) for rise,d in
           [(38,2),(21,17),(8,27),(0,26),(-9,19),(-24,-10)]] for dx,z in sweep]
    grid('Dash grain',back,outside=inward)
    tube('Vent black',[r[2] for r in back],2.4,7)
    recess=rounded([(-23,762),(116,713),(366,713),(298,756),(179,765)],17,5)
    def insert(scale,d):
        return [V((h+175+(x-175)*scale,sg*d,737+(z-737)*scale)) for x,z in recess]
    grid('Dash grain',[insert(1.02,689),insert(1,666),insert(.87,662),insert(.83,683)],True)
    face('Vent black',insert(.83,683),inward)
    pocket_x=center-7
    pocket_wall=spline([(-116,586),(-112,637),(-92,677),(-67,695),(-45,699),(-25,694),
                        (4,668),(56,626),(86,587)],6)
    # A pressed recess above the bottle bin, inset behind its front lip.
    def lining(scale,y):
        return [V((pocket_x+x*scale,sg*y,590+(z-590)*scale)) for x,z in pocket_wall]
    grid('Dash grain',[lining(1.2,707),lining(1.12,690),lining(1,681),
                       lining(.905,679),lining(.85,689),lining(.82,702)])
    face('Vent black',lining(.82,702),inward)
    p=V((start+137,sg*692,636))
    disc('Dash grain',p,inward,116,53,38,16)
    ring('Vent black',p+inward*22,inward,101,3.2,38)
    disc('Instrument',p+inward*26,inward,96,5,38)
    for j in range(-16,17):
        a=j*5.6
        r=sqrt(95**2-a*a)
        q=p+inward*29+BACK*a
        cylinder('Dash grain',q-UP*r,q+UP*r,1.44,5)
        q=p+inward*30+UP*a
        cylinder('Dash grain',q-BACK*r,q+BACK*r,1.06,5)

    # The back door is taller. Keep both releases, arm pads and switch
    # packs rigid and blend the upper roll into the measured belt line.
    for i in range(first,len(card.vertices)):
        q=V(card.vertices[i])
        u=clamp((q.x-start)/(end-start))
        top=1096+12*u+5*u**4
        rise=(0 if front else 85)*ease((q.z-443)/286)
        # The rear switch panel sits slightly higher against the handle.
        if not front:rise+=12*ease((q.z-660)/91)*(1-ease((q.z-910)/52))
        q.z+=mix(rise,belt(q.x)-top-4,ease((q.z-1029)/(top-1029)))
        card.vertices[i]=q
    # Wrap the inner edge over the painted hem. The felted scraper is
    # a separate return inboard of the moving pane, fixed to the door.
    cap=[]
    for x in xs:
        z=belt(x)
        inner=692+11*(2*(x-start)/(end-start)-1)**2
        outer=glass_y(x,z)-21
        cap.append([V((x,sg*mix(inner,outer,k),z+h)) for k,h in
                    [(0,-8),(.034,-3),(.11,.64),(.25,1.7),(.67,2.8),
                     (.89,5),(.928,8),(.97,8.7),(1,5.5),(1,-7)]])
    grid('Dash grain',cap,outside=UP)
    tube('Weatherstrip',[r[7] for r in cap],3.27,7)
    for row in (cap[0],cap[-1]):face('Dash grain',row)
