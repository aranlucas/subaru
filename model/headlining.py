"""Moulded roof lining, inner windscreen reveals and overhead switchgear."""
from geometry import *
from cockpit import plate, rectangle, stroke, label


def side_lining(sg,hand):
    from coachwork import screen, wind, roof
    section('Pillars '+hand)
    def sweep(t):
        # Take up the entire depth between the glass and the door seal.
        # A larger, flared shoe meets the demister vent at the scuttle.
        root=1-ease(t/.21)
        top=ease((t-.77)/.22)
        p=screen(sg*.961,t)+V((4,-sg*2,-5))
        q=wind(sg,mix(.028,.88,t))+V((62+24*top,-sg*27,-35))
        # Flare into the face of the cantrail without a square cap
        # poking through the lining above the A-pillar.
        return [p+V((dx,sg*dy,dz)) for dx,dy,dz in
             [(0,0,0),(15,-3,-23),(24,-12-root*15,-38-top*17)]]+[
              mix(p,q,.53)+V((56,-sg*(43+root*34),-58-top*10)),
              mix(p,q,.78)+V((49,-sg*(41+root*30),-48-top*18)),
              q+V((35,-sg*22,-28)),q+V((31,sg*4,-19)),q+V((14,sg*17,-12)),q]
    spans=[sweep(t) for t in seq(48)]
    end=spans[-1]
    inner=wind(sg*.914,.94)+V((77,-sg*34,-82))
    for t in seq(9,.062,1.):
        spans.append([mix(p,inner,.28*ease(t))+V((89*t,-sg*17*t,45*t+9*sin(t*pi)))
                      for p in end])
    grid('Roof felt',spans,outside=-sg*RIGHT)
    for row in (spans[0],spans[-1]):face('Roof felt',row)
    tube('Satin',[row[-2] for row in spans],4.25)
    tube('Headliner',[row[0] for row in spans],1.71,6)
    reveal=[row[6] for row in spans]
    for w,mat in [(10,'Headliner'),(21,'Roof felt'),(31,'Satin')]:
        offset=V((w,-sg*11,-3))
        tube(mat,[p+offset for p in reveal],9 if w<30 else 4.6,9)
    # Padded joint with the overhead lining. The seam follows the same
    # cross section as the trim all the way around the corner.
    rows=[]
    for i,base in enumerate(spans[39:]):
        t=i/(len(spans)-40)
        joint=[]
        for j,p in enumerate(base):
            u=j/(len(base)-1)
            h=sin(pi*u)**.75*ease(t/.44)
            joint.append(p+V((h*34,-sg*(18*h+3),-h*23-2)))
        rows.append(joint)
    grid('Roof felt',rows,outside=-sg*RIGHT)
    tube('Headliner',rows[3],1.36,7)
    section('Roof panel')
    rows=[]
    for t in seq(59):
        p=roof(sg,t)-UP*38
        # A broad cantrail curves across the corner of the front door.
        # Tuck the headliner behind the visor and wrap it under the grab
        # handle instead of terminating in a thin visible sheet.
        drop=38+curve([(0,20),(.045,33),(.14,76),(.183,75),(.298,9),(.38,0)],t)
        drop+=15*ease((t-.71)/.26)
        rows.append([p+V((0,-sg*y,-k*drop)) for y,k in
                     [(147,-.336),(111,-.117),(89,.155),(71,.59),
                      (53,.913),(38,1),(25,.863),(19,.625),(14,.358),(10,.195)]])
    grid('Roof felt',rows,outside=-UP)
    tube('Headliner',[r[-2] for r in rows],4.7)
    tube('Weatherstrip',[r[-3]+V((0,sg*16,0)) for r in rows],7.5,9)
    # Folded assist grip, with its padded feet following the cantrail.
    for mid in (.189,.543):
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
        return V((2051+x,sg*(389+y),1536+.145*x-.027*y-h))
    path=rectangle(0,0,292,428,34)
    bands=[[p(x*f,y*f,z) for x,y in path] for z,f in
           [(-34,.94),(-29,.993),(-17,1),(-8,.991),(-4,.976),(-2,.94)]]
    grid('Roof felt',bands,True)
    face('Roof felt',bands[-1],-UP)
    face('Headliner',bands[0],UP)
    stroke(p,'Headliner',path,-13,1.4,True)
    # Inner retaining clip, pressed hinge and vanity cover.
    block('Roof felt',(1936,sg*556,1552),(54,63,31),11)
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
    plate(tag,'Paper',rectangle(0,0,155,79,2),-.59)
    plate(tag,'Warning stripe',rectangle(0,28,151,14,1),-.08)
    label(tag,'WARNING',0,28,57,7,.4,'Instrument')
    for j in range(7):
        y=14-j*7
        plate(tag,'Dash pad',rectangle(3,y,134 if j%3 else 111,2.25,.5),.09)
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
        for x,wide,bottom,top in [(1898,36,1485,1538),(1947,47,1456,1558),
              (1984,49,1455,1565),(2000,49,1461,1571),(2042,46,1497,1581),
              (2085,48,1535,1586),(2117,36,1561,1585)]:
            rows.append([V((x,s*158+y,z)) for y,z in rounded(
                 [(-wide,bottom),(wide,bottom),(wide,top),(-wide,top)],18,5)])
        grid('Roof felt',rows,True)
        face('Roof felt',rows[-1],BACK)
        face('Satin',rows[0],-BACK)
    def p(y,x,d):return V((2021-x,y,1503-.119*x-d))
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
