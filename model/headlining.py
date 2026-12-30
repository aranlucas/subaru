"""Moulded roof lining, inner windscreen reveals and overhead switchgear."""
from geometry import *
from cockpit import plate, rectangle, stroke, label


def side_lining(sg,hand):
    from coachwork import screen, wind, roof, clear_width
    section('Pillars '+hand)
    def sweep(t):
        # Take up the entire depth between the glass and the door seal.
        # A larger, flared shoe meets the demister vent at the scuttle.
        root=1-ease(t/.21)
        top=ease((t-.77)/.22)
        shoulder=ease((t-.37)/.57)
        # Seat the garnish directly below the printed edge. Continue
        # the same section above and below the radiused glass corners.
        lip=min(.998,clear_width(clamp(t,.155,.76))+.006)
        p=screen(sg*lip,t)+V((3,-sg,-4))
        # Carry the return over the hidden door seal at the visor end.
        roll=11*ease((t-.615)/.128)
        # The seal turns under the front header, then sweeps back to
        # the rail. The lip remains outboard of the visor's hinge.
        corner=ease((t-.56)/.43)
        q=wind(sg,mix(.028,.88,t))+V((26+114*shoulder+72*corner,-sg*12,-18-18*corner))
        # Flare into the face of the cantrail without a square cap
        # poking through the lining above the A-pillar.
        return [p+V((dx,sg*dy,dz)) for dx,dy,dz in
             [(0,0,0),(9,-1,-12),(21,-5-root*9-roll,-26-top*12)]]+[
              mix(p,q,.41)+V((37,-sg*(32+root*28),-47-top*9)),
              mix(p,q,.69)+V((42,-sg*(36+root*24),-41-top*12)),
              q+V((24,-sg*26,-21)),q+V((25,-sg*13,-14)),q+V((14,-sg*3,-8)),q]
    spans=[sweep(t) for t in seq(48)]
    # Roll the cover into the headlining. Use a single loft around the
    # corner so a second cap cannot protrude through the curved face.
    end=spans[-1]
    header=[V((x,sg*y,z)) for x,y,z in [
        (1988,556,1583),(2007,535,1581),(2048,522,1581),
        (2130,502,1580),(2245,503,1581),(2335,524,1574),
        (2353,544,1561),(2353,567,1558),(2343,583,1565)]]
    for t in seq(13)[1:]:
        spans.append([mix(p,q,t)+V((6*sin(pi*t),0,-11*sin(pi*t)))
                      for p,q in zip(end,header)])
    for i in range(42,len(spans)):
        blend=ease((i-42)/8)*(1-ease((i-52)/9))
        for j,p in enumerate(spans[i]):
            s=sin(j*pi/8)*blend
            spans[i][j]=p+V((14*s,-sg*12*s,-9*s))
    # Narrow the top of the garnish under the outboard end of the
    # stowed visor. The rounded leading edge can now sit on the felt.
    for row in spans[39:]:
        for p in row:
            seat=ease((p.z-1413)/97)*ease((p.x-1935)/198)
            if abs(p.y)<606:p.y+=sg*(606-abs(p.y))*.87*seat
    surface=[spline(line,4) for line in spans]
    grid('Roof felt',surface,outside=-sg*RIGHT)
    for row in (surface[0],surface[-1]):face('Roof felt',row)
    tube('Satin',[row[-2] for row in spans],4.25)
    tube('Headliner',[row[0] for row in spans],1.71,6)
    reveal=[row[6] for row in spans]
    for w,mat in [(10,'Headliner'),(21,'Roof felt'),(31,'Satin')]:
        offset=V((w,-sg*11,-3))
        tube(mat,[p+offset for p in reveal],9 if w<30 else 4.6,9)
    # Shallow shadow line at the seam between the rigid pillar garnish
    # and the soft, continuous lining above it.
    tube('Headliner',surface[43],1.17,7)
    section('Roof panel')
    rows=[]
    for t in seq(59):
        # The last section tucks behind the folded D-pillar. Terminate
        # the felt and its edge bead before the stamped water channel.
        p=roof(sg,t)-UP*38-BACK*(42*ease((t-.875)/.125))
        # A broad cantrail curves across the corner of the front door.
        # Tuck the headliner behind the visor and wrap it under the grab
        # handle instead of terminating in a thin visible sheet.
        drop=38+curve([(0,-18),(.069,-7),(.14,6),(.21,47),(.298,9),(.38,0)],t)
        drop+=15*ease((t-.71)/.26)
        rows.append([p+V((0,-sg*y,-k*drop)) for y,k in
                     [(147,-.336),(111,-.117),(89,.155),(71,.59),
                      (53,.913),(38,1),(25,.863),(19,.625),(14,.358),(10,.195)]])
    grid('Roof felt',rows,outside=-UP)
    tube('Headliner',[r[-2] for r in rows],4.7)
    tube('Weatherstrip',[r[-3]+V((0,sg*16,0)) for r in rows],7.5,9)
    # Folded assist grip, with its padded feet following the cantrail.
    for mid in (.253,.543):
        path=[]
        for t in seq(24,mid-.051,mid+.051):
            p=roof(sg,t)
            h=1-ease((t-.216)/.081)
            arch=ease((.051-abs(t-mid))/.016)
            path.append(p+V((0,-sg*(64+43*arch),-77-43*h+14*arch)))
        for p in (path[0],path[-1]):
            block('Headliner',p,(51,37,39),12)
            block('Roof felt',p-RIGHT*sg*13,(39,18,31),8)
        tube('Roof felt',path,13.6,13)


def visor(sg):
    def p(x,y,h):
        pitch=(.5+x/292)*(2+.046*(y+214))
        return V((2036+.90*x,sg*(386+y),1510+.145*x-.029*y-pitch-h))
    path=rectangle(0,0,292,428,34)
    bands=[[p(x*f,y*f,z) for x,y in path] for z,f in
           [(-34,.94),(-29,.993),(-17,1),(-8,.991),(-4,.976),(-2,.94)]]
    grid('Roof felt',bands,True)
    # The pad is slightly twisted. Carry the skin inwards on the same
    # surface so it cannot rise through the decal on either side.
    grid('Roof felt',[[p(x*f,y*f,-2) for x,y in path] for f in (.94,.7,.45,.2,.002)],True)
    face('Headliner',bands[0],UP)
    stroke(p,'Headliner',path,-13,1.4,True)
    # Inner retaining clip, pressed hinge and vanity cover.
    # Recess the hinge block behind the top corner of the ceramic band.
    block('Roof felt',(1949,sg*556,1532),(54,63,47),11)
    block('Roof felt',p(-101,-193,-48),(49,43,57),10)
    cylinder('Headliner',p(-102,-212,-13),p(-102,-156,-13),8,16)
    block('Roof felt',p(-101,-197,-4),(39,29,37),10,(0,-.119,0))
    plate(p,'Headliner',rectangle(14,-137,139,64,14),2,7)
    plate(p,'Roof felt',rectangle(14,-137,135,59,14),3,4)
    plate(p,'Headliner',rectangle(14,-143,106,27,6),7,4)
    plate(p,'Roof felt',rectangle(15,-144,102,22,6),10,6)
    stroke(p,'Roof felt',[(-47,-120),(-47,-109),(-38,-102),(76,-102),(82,-112)],5,4)
    # The safety decal is represented at print scale, without copying
    # instructions that someone might rely on in the actual vehicle.
    def tag(u,v,d=0):
        return p(v+3,u*sg+24,d)
    # Bilingual warning: two yellow headings, each above its own text.
    plate(tag,'Paper',rectangle(0,0,155,79,2),-.59)
    for top,title in [(33,'WARNING'),(-7,'AVERTISSEMENT')]:
        plate(tag,'Warning stripe',rectangle(0,top,151,11,1),-.08)
        label(tag,title,4,top,7.4*len(title),5.6,.4,'Instrument')
        stroke(tag,'Instrument',[(-5.6*len(title)*.72-8,top-3),(-5.6*len(title)*.72-4,top+4),
                                 (-5.6*len(title)*.72,top-3)],.4,.5,True)
        plate(tag,'Instrument',rectangle(-60,top-19,24,20,2),.05)
        for j in range(4):
            plate(tag,'Dash pad',rectangle(16,top-11-j*5.2,112 if j%3 else 96,1.9,.4),.09)
    if sg<0:
        plate(tag,'Paper',rectangle(130,6,81,43,2),-.54)
        for n in range(4):
            plate(tag,'Dash pad',rectangle(126,18-7*n,64,2,.3),.01)


def overhead():
    from coachwork import screen, roof
    section('Roof panel')
    # Smooth return from the frit to the thick fabric overhead.
    span=[]
    for u in seq(68,-1,1):
        p=screen(.979*u,.97)+V((6,0,-10))
        q=roof(u,.127)-UP*40
        span.append([mix(p,q,k)+V((dx,0,-dz*(1+.41*abs(u)**8))) for k,dx,dz in
                     [(0,0,0),(.04,11,14),(.13,12,21),(.23,8,21),
                      (.49,6,16),(.79,1,5),(.98,0,0),(1,0,-5)]])
    grid('Roof felt',span,outside=-UP)
    tube('Headliner',[q[0] for q in span],3.5,7)
    for sg,hand in [(-1,'L'),(1,'R')]:
        side_lining(sg,hand)
        visor(sg)
    # Keep the lens apertures clear on the windscreen side. The sockets
    # on the cabin side are part of the formed console surround.
    section('Dashboard')
    for s in [-1,1]:
        rows=[]
        for x,wide,bottom,top in [(1891,31,1494,1538),(1908,32,1466,1554),
              (1928,33,1451,1565),(1957,34,1453,1571),(1988,37,1465,1575),
              (2021,38,1490,1581),(2085,42,1535,1586),(2117,36,1561,1585)]:
            rows.append([V((x,s*166+y,z)) for y,z in rounded(
                 [(-wide,bottom),(wide,bottom),(wide,top),(-wide,top)],18,5)])
        grid('Roof felt',rows,True)
        face('Roof felt',rows[-1],BACK)
        face('Satin',rows[0],-BACK)
    def p(y,x,d):return V((2017-x,y,1491-.119*x-d))
    outer=rectangle(0,1,257,276,41)
    rows=[[p(y*a,x*a,z) for y,x in outer] for z,a in
          [(-88,.945),(-50,1.03),(-25,1.024),(-12,.981),(-6,.943),(-5,.87)]]
    grid('Roof felt',rows,True)
    face('Headliner',rows[-1],-UP)
    plate(p,'Roof felt',rectangle(0,-57,222,123,24),0,9)
    stroke(p,'Headliner',rectangle(0,-57,221,122,24),.1,1.2,True)
    plate(p,'Headliner',rectangle(0,26,216,27,8),0,7)
    stroke(p,'Roof felt',[(-105,10),(105,10)],1,1.7)
    for j in range(-10,11):
        stroke(p,'Dash grain',[(3*j,23),(3*j,35)],1,.82)
    plate(p,'Dash grain',rectangle(0,78,169,89,13),5,12)
    for s in [-1,1]:
        plate(p,'Instrument',rectangle(s*51,67,39,29,4),8,5)
        stroke(p,'Thread',[(s*57,62),(s*48,72),(s*43,65)],9,.9)
        plate(p,'Headliner',rectangle(s*104,71,34,61,12),1,15)
        plate(p,'Roof felt',rectangle(s*104,71,32,59,10),3,7)
        for j in range(-4,5):
            stroke(p,'Headliner',[(s*92,71+j*4),(s*114,71+j*4)],3.9,.38)
    plate(p,'Instrument',rectangle(0,102,107,31,9),9,8)
    label(p,'PASSENGER',0,101,46,4.7,10)
    disc('Tell-tale',p(36,101,11),UP,2.3,2,12)
