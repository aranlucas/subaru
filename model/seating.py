"""Sewn cushions and independently hinged second-row seatbacks.

All dimensions are in the body datum. Cushion profiles are inferred from
the cloth-trim gallery, not from a seat manufacturer's CAD drawing.
"""
from geometry import *
import geometry


def tailored(rows, us, vs, fabric, outward):
    # Preserve a single smooth surface normal across fabric changes. The
    # seams are cut into the loft, so the dark piping follows the join.
    start=len(geometry.current.settings)
    grid('Woven cloth',rows,outside=outward)
    geometry.current.settings[start:]=[
        (fabric(abs((a+b)/2),(v+w)/2),True)
        for v,w in zip(vs,vs[1:]) for a,b in zip(us,us[1:])]


def gaussian(x,w):
    return exp(-(x/w)**2)


# Sample more closely either side of each French seam, and around the
# rolled edge where the squab joins the skirt.
half=[0,.15,.29,.42,.49,.517,.53,.543,.57,.63,.69,.74,.774,.796,.81,
      .825,.85,.88,.91,.94,.965,.982,.993,1]
across=[-u for u in half[:0:-1]]+half


def pad(front, upright, y, offset=0):
    width=(247 if front else 258) if upright else 244
    seam=(.559 if front else .671) if upright else .357
    long=sorted([0,.007,.018,.038,.071,.112,.157,.23,.29,.42,.476,.507,.534,.586,.608,.629,.652,.68,.702,.733,.76,
                 .84,.9,.934,.963,.983,.994,1]+[seam+n for n in [-.04,-.016,-.006,0,.006,.016,.04]])
    outward=-BACK if upright else UP
    def pt(u,t):
        a=abs(u)
        # The joint arcs away at the flanks. Both adjoining panels sample
        # the same stations so the concave shoulder cannot crack open.
        ed=abs(2*t-1)
        # The black side bolster rises into an arc at the shoulder. Increase
        # the width of the inset cloth there without cutting a square notch.
        s=1 if u>=0 else -1
        crease_at=a
        if upright:
            # The dark surround narrows all the way to the rolled
            # outer edge. Carry its seam up the entire shoulder so a
            # change of material never cuts across a row of triangles.
            limit=(.78-.088*sin(pi*t)) if front else (.715-.12*sin(pi*t))
            limit=mix(limit,.993,ease((t-(.28 if front else .437))/(.502 if front else .326)))
            if a>.81:a=mix(limit,1,(a-.81)/.19)
            elif a>.53:a=mix(.53,limit,(a-.53)/.28)
            u=s*a
        side=ease((a-.36)/.56)
        v=t + 4*t*(1-t)*side*(-.053 if upright else -.086)
        edge=1-sqrt(max(0,1-a**16))
        roll=1-sqrt(max(0,1-ed**14))
        border=gaussian(crease_at-.53,.023)*2.75+gaussian(crease_at-.81,.022)*2.1
        crease=4.3*gaussian(t-seam,.013)*(1-ease((a-.51)/.24))
        pleat=border+crease
        if upright:
            taper=(1-.069*ease((v-.49)/.5)) if front else (1+.012*v)
            w=width*(taper-(.13 if front else .077)*roll-.037*ed**8)
            if not front:w+=5*ease((v-.59)/.36)
            shoulder=ease((v-.5)/.5)
            z=mix(652 if front else 716,1229 if front else 1206,v)
            z+=edge*(16-31*v)-(34 if front else 7)*a**4*shoulder
            # Thicker wings at the lumbar support, rolling into the
            # shoulders above the dividing seam.
            bow=gaussian(a-.763,.19)
            flank=(84 if front else 46)*bow*(.14+.86*sin(pi*v)**1.26)
            lumbar=(25 if front else 19)*gaussian(v-.338,.205)
            if front:
                x=2356+offset+.382*(z-724)+.00013*(z-842)**2
            else:
                x=3225+.267*(z-753)+22*(1-ease(v/.23))
            x+=pleat+(48 if front else 33)*edge+29*roll+10*a*a-lumbar-flank
            return V((x,y+u*w,z))
        w=width*(1-.067*ease((v-.45)/.52)-.14*roll-.043*ed**9)
        # Roll the leading corners back onto the seat valance. The
        # bolsters sweep up from the knee roll, leaving a dipped insert.
        x=mix(1984+offset*.36,2461+offset,v)
        x+=21*edge*(1-2*v)+(14*a*a+48*a**5)*(1-v)**2
        z=690-62*ease(v)-8*ease(offset/39)
        z+=gaussian(a-.773,.19)*39*sin(pi*v)**.82
        z+=14*(1-a*a)-pleat-48*edge-52*roll-13*a**4
        return V((x,y+u*w,z))

    def fabric(a,t):
        if upright:
            if a>.81:return 'Seat binding'
            if not front and t<.157:return 'Seat binding'
            if t>seam or a<.53:return 'Woven cloth'
            return 'Seat cloth'
        if a>.81:return 'Seat binding'
        if t<seam or a<.53:return 'Woven cloth'
        return 'Seat cloth'

    rows=[[pt(u,t) for u in across] for t in long]
    tailored(rows,across,long,fabric,outward)
    # Carry every boundary onto one closed rear shell. In the 60/40
    # bench the carpeted board is separate and carries its own tethers.
    def bottom(p):
        x,b,z=p
        if upright:
            x=(2526+offset+.313*(z-783) if front else 3389+.173*(z-942))
            return V((x,y+(b-y)*.909,942+(z-942)*.942))
        return V((x+(2200+offset-x if front else 3100-x)*.046,y+(b-y)*.924,
                  (552 if front else 596)+.15*(z-690)))
    def edge_points(row):
        return row[0]+[r[-1] for r in row[1:]]+row[-1][-2::-1]+[r[0] for r in row[-2:0:-1]]
    outer=edge_points(rows)
    rear=[[bottom(p) for p in row] for row in rows]
    inner=edge_points(rear)
    hull=[]
    for t,swelling in [(0,0),(.041,.023),(.174,.04),(.424,.056),
                       (.735,.059),(.911,.046),(.983,.021),(1,0)]:
        band=[]
        for p,q in zip(outer,inner):
            b=mix(p,q,t)
            b.y+=(p.y-y)*swelling
            if upright:b.z+=(p.z-945)*swelling*.56
            else:b.x+=(p.x-2217-offset)*swelling
            band.append(b)
        hull.append(band)
    grid('Seat binding',hull,True)
    grid('Seat binding' if front else 'Carpet',rear,outside=-outward)
    for s in (-1,1):
        # Stitch the curved return where the seat face rolls over to
        # the side panel. Keep a narrow welt along the exposed edge.
        if upright:
            pipe('Stitch',[pt(.997*s,t)+outward*.22 for t in long[1:-1]],.85,5,2)
        # Two lines of topstitching and a much finer welt at the insert.
        for a,r,mat in [(.53,.76,'Thread'),(.832,.95,'Stitch'),(.858,.95,'Stitch')]:
            path=[pt(a*s,t)+outward*.34 for t in long if a<.8 or not upright or t<=(.68 if front else .76)]
            tube(mat,path,r,5)
    tube('Thread',[pt(u,seam)+outward*.2 for u in across if abs(u)<=.53],.72,5)


def restraint(front, y, offset=0):
    center=abs(y)<30
    width,height=(244,86) if center else ((244,233) if front else (272,185))
    top=1298 if center else (1457 if front else 1401)
    join=1220 if front else 1204
    cx=2610+offset if front else 3386
    for s in [-1,1]:
        at=V((cx+5,y+s*64,join))
        cylinder('Chrome',at-UP*54,at+V((5,0,70)),7,14)
        disc('Vent black',at,UP,15,17,16,3)
        disc('Satin',at+UP*8,UP,10,4,16,1)
        if s==1:block('Polymer',at+RIGHT*15,(16,17,9),3)
    levels=[(0,.69,.56),(.009,.816,.78),(.034,.922,.9),(.084,.984,.968),
            (.174,1,1),(.318,.996,1),(.55,.963,.94),(.72,.934,.854),
            (.845,.881,.776),(.92,.784,.67),(.965,.619,.523),
            (.987,.436,.348),(.998,.217,.147),(1,.072,.051)]
    def p(t,w,d,u,v):
        def sq(a):
            return (1 if a>=0 else -1)*abs(a)**.637
        x=cx+sq(u)*d*(76 if front else 57)+(t-.286)*(-13 if front else 36)
        return V((x,y+sq(v)*width*w/2,top+height*(t-1)))
    rings=[[p(*values,u,v) for u,v in circle(1,48)] for values in levels]
    grid('Seat cloth',rings,True)
    face('Seat binding',rings[0],-UP)
    face('Seat cloth',rings[-1],UP)
    # Full seam runs from the post to the crown, then down the rear.
    for s in [-1,1]:
        band=[p(t,w,d,-.65,s*.76) for t,w,d in levels[:9]]
        # Follow the latitude over the crown instead of bridging through it.
        for a in seq(14,-1,1):
            t=.912-.067*a*a
            w=curve([(h,width) for h,width,_ in levels],t)
            d=curve([(h,depth) for h,_,depth in levels],t)
            band.append(p(t,w+.004,d+.004,.65*a,s*sqrt(1-(.65*a)**2)))
        band.extend([p(t,w,d,.65,s*.76) for t,w,d in levels[7::-1]])
        pipe('Thread',band,.79,5,2)
    tube('Thread',rings[2],.72,5,True)


def buckle(x,y,z,angle):
    origin=V((x,y,z))
    def place(dx,dy,dz):
        return origin+Euler((0,angle,0)).to_matrix()@V((dx,dy,dz))
    rot=(0,angle,0)
    block('Vent black',place(0,0,-39),(49,40,89),10,rot)
    block('Steel',place(0,0,-102),(23,16,52),4,rot)
    block('Gap',place(0,0,2),(40,32,12),5,rot)
    block('Red',place(0,-7,7),(37,16,10),4,rot)
    block('Tell-tale',place(0,-7,12),(24,1,1),.35,rot,1)
    block('Gunmetal',place(0,8,8),(32,6,2),1,rot)


def center_back():
    # The middle pad, head restraint and anchor belong to the wider
    # right-hand section. The left section can fold independently.
    block('Seat binding',(3341,8,951),(127,262,508),36,(0,.218,0),6)
    block('Seat cloth',(3291,4,976),(91,252,475),31,(0,.241,0),7)
    for s in [-1,1]:
        pipe('Thread',[(3199,s*114+4,773),(3201,s*114+4,801),(3249,s*114+4,976),
                       (3298,s*114+4,1173),(3305,s*112+4,1196)],.84,6)
    disc('Trim',(3207,77,824),BACK,6,9,15,1)


def bench(sg):
    """Continuous knee roll shared by the two sections of the bench."""
    # Both parts evaluate the same cross sections. The join lies on the
    # inner edge of the dark welt, below the split in the folding backs.
    seams=[125,182,257,518,589]
    half=sorted(set([0,44,78,138,160,208,234,296,343,393,443,483,548,
                     609,626,638,646,651,653]+[a+b for a in seams for b in (-10,-4,0,4,10)]))
    ys=[y for y in [-a for a in half[:0:-1]]+half if (y+125)*sg>=0]
    # Tangency points on the front skirt, across the foam and down the
    # back. The middle is slightly crowned. The outsides curl under.
    profile=[(2917,583),(2884,591),(2858,609),(2844,633),(2839,668),
             (2841,706),(2849,739),(2862,761),(2881,776),(2904,783),
             (2935,785),(2964,782),(2986,779),(2995,777),(2999,776),
             (3004,777),(3012,776),(3026,773),(3061,766),(3096,757),
             (3133,748),(3169,740),(3209,731),(3254,721),(3291,710),
             (3317,688),(3319,653),(3310,618),(3297,595),(3256,581)]
    def surface(y,i):
        x,z=profile[i]
        a=abs(y)
        outer=ease((a-524)/131)
        side=1-sqrt(max(0,1-(a/653)**20))
        rise=ease((z-664)/93)
        # The side rolls extend down the front skirt while the sewn
        # transverse dart bends forward at both ends of each insert.
        t=clamp((x-2844)/461)
        center=1-ease((a-107)/96)
        depression=gaussian(a-388,152)
        contour=sin(t*pi)**.78
        edge=gaussian(a-203,75)*19+gaussian(a-581,81)*31
        height=(edge-19*depression)*contour+9*center-36*side
        height-=3.4*gaussian(i-14,.81)*ease((a-193)/61)*(1-ease((a-525)/69))
        furrow=sum(gaussian(a-s,5.6) for s in seams)*2.5
        # Turn the rear edge down underneath the lower backrest roll
        # so the seam stays closed without two layers occupying the
        # same space, even before the cushion starts to compress.
        tuck=(14+13*center)*ease((x-3201)/49)*ease((z-612)/69)
        z+=(height-furrow)*rise-tuck
        x+=(64*outer+15*side+10*center+furrow)*(1-ease((x-2850)/224))
        x-=35*gaussian(i-14,4.1)*ease((abs(a-390)-82)/85)
        width=1-.021*(1-rise)-.014*ease(t)-.031*outer*(1-rise)
        return V((x,y*width,z))
    rows=[[surface(y,i) for y in ys] for i in range(len(profile))]
    def cloth(y,i):
        if i<2 or i>=25:return 'Seat binding'
        if y<125:return 'Seat cloth'
        if y<182 or y>589:return 'Seat binding'
        if i<14 or 257<y<518:return 'Woven cloth'
        return 'Seat cloth'
    tailored(rows,ys,range(len(profile)),cloth,UP)
    grid('Seat binding',[rows[0],rows[-1]],outside=-UP)
    for j in [0,-1]:
        face('Seat binding',[row[j] for row in rows],RIGHT*(1 if j else -1))
    for y in ys:
        if abs(y) not in seams or (y==-125 and sg>0):continue
        start=4 if abs(y) in (125,182,589) else 14
        path=[surface(y,i)+UP*.42 for i in range(start,24)]
        tube('Stitch' if abs(y)==182 else 'Thread',path,.76,6)
    tube('Thread',[surface(y,14)+UP*.38 for y in ys if 182<=abs(y)<=589],.81,6)


receivers={}


def chair(row,sg):
    front=row==0
    tag='Left' if sg<0 else 'Right'
    offset=39 if front and sg<0 else 0
    x=2224+offset if front else 3077
    y=sg*(381 if front else 392)
    section(tag+(' front seat' if front else ' bench cushion'),'body',(0,sg*146,215))
    if front:
        for d in [-1,1]:
            block('Satin',(x+25,y+176*d,474),(511,32,45),9)
            block('Gunmetal',(x+24,y+176*d,495),(425,27,17),5)
            for a in [-1,1]:bolt((x+26+228*a,y+176*d,497),UP,9)
        block('Dash grain',(x+26,y,554),(458,488,104),41)
        disc('Trim',(x+165,y+sg*251,606),RIGHT,51,23,26,7)
        ring('Gunmetal',(x+165,y+sg*264,606),RIGHT,38,5)
        pipe('Satin',[(x-112,y+sg*241,545),(x-146,y+sg*267,562),(x+42,y+sg*265,578)],16,10)
        buckle(2333,sg*134,678 if sg<0 else 706,-.38)
    else:
        block('Carpet',(x+61,y,533),(497,502,189),43)
        bench(sg)
        # The two receivers sit in the recess either side of the center
        # pad, with a third for the center belt on the driver's side.
        first=len(geometry.current.vertices)
        buckle(3193,sg*147,760,-.6)
        if sg<0:buckle(3201,-191,754,-.55)
        receivers[geometry.current.name]=(first,len(geometry.current.vertices))
    if front:pad(True,False,y,offset)
    hand='L' if sg<0 else 'R'
    if front:
        section('Front seatback '+hand,'body',(0,sg*146,215))
        block('Dash grain',(2580+offset,y,903),(49,387,286),23,(0,.304,0),5)
        pipe('Seat binding',[(2607+offset,y-188,1009),(2625+offset,y,997),
                              (2607+offset,y+188,1009)],6,8)
    else:
        section('Rear seatback '+hand,'body',(121,sg*226,351))
        center=-401 if sg<0 else 268
        width=546 if sg<0 else 752
        block('Carpet',(3408,center,952),(71,width,529),34,(0,.158,0),5)
        block('Seat binding',(3362,center,953),(95,width-10,508),42,(0,.175,0),5)
        if sg>0:
            center_back()
            restraint(False,2)
        for s in [-1,1]:
            disc('Gunmetal',(3233,y+s*178,787),BACK,7,9,17,2)
    first=len(geometry.current.vertices)
    pad(front,True,y,offset)
    if not front and sg<0:
        # A little clearance beside the center pad lets either backrest
        # rotate independently without dragging the adjacent bolster.
        for i in range(first,len(geometry.current.vertices)):
            p=V(geometry.current.vertices[i])
            p.y-=8*ease((p.y+176)/52)
            geometry.current.vertices[i]=p
    restraint(front,sg*(378 if front else 369),offset)
