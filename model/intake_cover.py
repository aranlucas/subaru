"""Removable engine dress cover.

Use the manifold, throttle body and the underside of the bonnet as hard
limits. The stepped perimeter and pressed ribs follow the engine-bay photo.
"""
from geometry import *


def cover():
    # Registration studs stay on the engine when the cover lifts off.
    seats=[(552,133,895),(552,-139,940),(910,52,963)]
    def height(x,y):
        crown=curve([(355,965),(358,974),(366,982),(390,990),(459,997),
                     (656,1016),(865,1038),(995,1046),(1031,1044),(1054,1035)],x)
        return crown-7*(y/250)**2-7*ease((abs(y)-201)/77)
    section('Intake manifold')
    for x,y,z in seats:
        high=height(x,y)-15
        block('Cast',(x+27,y,z),(92,33,9),3)
        bolt((x+61,y,z+5),UP,6)
        cylinder('Steel',(x,y,z),(x,y,high),6,13)
        disc('Rubber',(x,y,high),UP,13,17,18,2)
    section('Engine cover','engine',(-164,0,841))
    # A deep step clears the alternator on the passenger side. Profile
    # functions return actual millimetres, not a silhouette in view space.
    def edge(x,s):
        if s>0:
            return curve([(355,127),(359,138),(372,145),(405,150),(474,157),
                          (495,164),(504,184),(511,224),(517,237),(538,244),
                          (675,267),(847,285),(970,287),(1029,277),(1054,244)],x)
        return -curve([(355,182),(359,190),(372,197),(450,212),(546,232),
                       (675,258),(847,279),(970,287),(1029,275),(1054,246)],x)
    xs=sorted(set(seq(40,355,1054)+[357,360,363,370,379,478,493,500,504,507,
                           511,515,521,535,1024,1034,1045,1051]))
    us=seq(26,0,1)
    def at(x,y,d=0):
        return V((x,y,height(x,y)+d))
    deck=[]
    for x in xs:
        row=[]
        for u in us:
            y=mix(edge(x,-1),edge(x,1),u)
            row.append(at(x,y,-3.8*abs(2*u-1)**14))
        deck.append(row)
    grid('Engine polymer',deck,outside=UP)
    outline=deck[0]+[r[-1] for r in deck[1:]]+deck[-1][-2::-1]+[r[0] for r in deck[-2:0:-1]]
    walls=[]
    for r,d in [(0,0),(2,2.4),(4,8),(5,14),(4,28),(2,44),(-2,50),(-8,52)]:
        walls.append([q+V(((q.x-705)*r/350,q.y*r/253,-d*(.17+.83*ease((q.x-370)/90))))
                      for q in outline])
    grid('Engine polymer',walls,True)
    grid('Duct resin',[walls[-1],[q+V(((702-q.x)*.023,-q.y*.025,8)) for q in walls[-1]]],True)
    grid('Duct resin',[[p-UP*6 for p in row] for row in deck],outside=-UP)
    for x,y,z in seats:
        q=at(x,y)
        for r,l,deep in [(26,9,8),(19,16,9),(12,23,8)]:
            ring('Duct resin',q-UP*l,UP,r,deep*.51,24,7)
    # Three banks of rounded lateral ribs. The wide centre strip has
    # a tooling split down the middle and one extra step at the bottom.
    for k in [-1,0,1]:
        def strip_pt(u,x,d):
            scale=.858+.14*ease((x-451)/207)
            y=scale*(k*156+u*(32 if k else 108))
            return at(x,y,d)
        foot=468 if k else 444
        path=rounded([(-1,foot),(1,foot),(1,671),(-1,671)],.59,4)
        rim=[]
        for w,a,depth in [(1.076,1.078,1.1),(1.046,1.034,4),(1,1,1.3)]:
            rim.append([strip_pt(u*w,557+(x-557)*a,depth) for u,x in path])
        grid('Duct resin',rim,True)
        grid('Duct resin',[[strip_pt(u,x,1.8) for u in seq(12,-1,1)] for x in seq(20,foot,671)],outside=UP)
        for i in range(9 if k else 10):
            x=656-22.1*i
            span=1-.12*ease((i-6)/3)
            def rib(t,u):
                # Roll the crown into the dark inter-rib gap.
                a=x+10.3*t
                return strip_pt(u*span,a,3.3+4.8*sqrt(max(0,1-t*t))-1.9*abs(u)**10)
            patch('Cover ribs',lambda u,t:rib(t,u),seq(14,-1,1),[-1,-.86,-.58,0,.57,.87,1],UP)
            if not k:tube('Duct resin',[rib(t,0) for t in seq(7,-1,1)],1.45,6)
    # Widening shoulders with a reveal on the inboard side, matte
    # moulded bezels and two stiffening steps at the throttle end.
    for s in [-1,1]:
        for low,high in [(708,818),(843,972)]:
            def shape(u,t):
                x=mix(low,high,t)+10*sin(pi*u)
                y=mix(147,abs(edge(x,s))-8,u)
                d=2+5*sin(pi*(.03+.92*t))**.55*(1-u*.66)
                return at(x,s*y,d)
            patch('Engine polymer',shape,12,11,UP)
            for t in (0,1):
                row=[shape(u,t) for u in seq(12)]
                grid('Duct resin',[row,[p-UP*6 for p in row]])
                tube('Cover ribs',row,.92,5)
            row=[shape(0,t) for t in seq(16)]
            grid('Duct resin',[row,[p-UP*11 for p in row]])
        tube('Duct resin',[at(x,s*(110+.029*(x-660)),2.1) for x in seq(24,655,1043)],1.7,6)
    # Monochrome moulded oval and embossed lettering.
    def mark(dx,dy,d):return at(874+dy,-dx,d)
    for a,b,d,mat in [(59,32,2.4,'Duct resin'),(55,28,3.4,'Cover ribs')]:
        tube(mat,[mark(x,y,d) for x,y in circle(a,48,b)],1.55,6,True)
    for x,y,r in [(-22,6,24),(15,11,8.6),(33,1,9),(4,-2,9.4),(19,-12,9),(-12,-11,8.6)]:
        star=[mark(x+u*r,y+v*r*.548,4) for u,v in
              [(1,0),(.155,.131),(0,1),(-.155,.131),(-1,0),(-.155,-.131),(0,-1),(.155,-.131)]]
        fan('Cover ribs',star,mark(x,y,6.8),UP)
    for x,text,w,h in [(794,'SUBARU',136,19),(748,'BOXER',154,23)]:
        lettering('Engine polymer',text,lambda u,v,t:at(x+v*h,-u*w,1.8+t*3.3),.012,.004)
