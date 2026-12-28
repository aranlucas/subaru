"""225/55 R18 wheels with split spokes, suspension, rotors, pads and hubs."""
from geometry import *


def tire(c,n):
    # Revolved bead, sidewall, shoulder, and four circumferential grooves.
    profile = [(224,-87),(224,-94),(237,-100),(243,-103),(253,-105),(266,-111),
               (302,-113),(320,-110),(335,-104),(345,-93),(349,-82)]
    crown = [(349,-71),(343,-69),(343,-63),(349,-62),(350,-28),(343,-26),
             (343,-20),(350,-19),(350,19),(343,20),(343,26),(350,28),
             (349,62),(343,63),(343,69),(349,71)]
    lathe('Tire',c,n,profile+crown+[(r,-h) for r,h in reversed(profile)],100)
    for r,h,t in [(244,103,1.6),(253,106,1.5),(257,108,.82),(272,112,.77),(309,113,1),(319,110,1.5),(328,107,.9)]:
        ring('Tread',c+n*h,n,r,t,90,5)
    def tread(a,w,r):
        return c+n*w+V((cos(a)*r,0,sin(a)*r))
    for i in range(78):
        a = i*tau/78
        for k in [-1,1]:
            # Cross grooves with a slight herringbone cant. Tread is geometry
            # rather than a screen-space texture, so it holds up when zoomed.
            for band,profile in enumerate([
                [(70,350),(86,349),(97,344),(106,333),(110,320)],
                [(28,351),(45,351),(61,350)]]):
                grid('Tread',[[tread(a+.00061*(w-62)*k+t,w*k,r) for w,r in profile]
                             for t in [-.034,.033]],outside=(cos(a),0,sin(a)))
                grid('Rubber',[[tread(a+.00061*(w-62)*k+t,w*k,r+.18) for w,r in profile[:3]]
                             for t in [-.005,.0003]],outside=(cos(a),0,sin(a)))
        grid('Tread',[[tread(a+shift+t,w,351) for w,shift in [(-18,.006),(4,-.013),(18,.008)]]
                     for t in [-.034,.035]],outside=(cos(a),0,sin(a)))
    # Embossed sidewall ribs.
    for k in range(52):
        a = tau*k/52
        for j in [0,.013]:
            tube('Rubber',[tread(a+j,111,312),tread(a+j+.039,109,326)],1.6,4)


def wheel(c,n):
    lathe('Wheel Black',c,n,[(214,-95),(228,-95),(231,-93),(229,-87),(223,-78),
          (221,90),(232,92),(235,97),(235,102),(221,103),(214,94)], 80)
    lathe('Machined',c,n,[(222,98),(234,98),(234,101),(233,104),(225,105),(222,102)],88)
    ring('Alloy',c+n*104,n,232,1.8,92,6)
    disc('Wheel Black',c+n*72,n,91,45,48,7)
    disc('Gunmetal',c+n*90,n,73,23,40,6)
    for j in range(5):
        angle = tau*j/5+pi/2
        def f(x,y,z):
            return c+V((x*cos(angle)-y*sin(angle),0,x*sin(angle)+y*cos(angle)))+n*z
        # Paired machined spoke faces over a gloss black web.
        for sign in [-1,1]:
            points = [(39,9,99),(72,2,99),(139,3,103),(217,3,103),(229,12,101),
                      (222,81,101),(201,79,103),(122,45,102),(66,39,99)]
            a = [f(x,sign*y,z) for x,y,z in points]
            slab('Wheel Black',a,-n*40)
            levels = [(43,7,18,101),(69,6,31,104),(113,12,36,108),(168,21,46,109),
                      (196,24,59,108),(213,23,73,107),(222,24,78,105)]
            rows = []
            for x,lo,hi,z in levels:
                rows.append([f(x,sign*mix(lo,hi,t),z+(.8-abs(.5-t))*4)
                             for t in [0,.055,.5,.94,1]])
            grid('Alloy',rows,outside=n)
            for index in [0,-1]:
                edge = [row[index] for row in rows]
                grid('Steel',[edge,[p-n*5 for p in edge]])
            tube('Chrome',[row[0] for row in rows],1.55,5)
        b = f(57.15*cos(pi/5),57.15*sin(pi/5),101)
        disc('Gap',b,n,16,6,20,2)
        cylinder('Chrome',b,b+n*11,10.7,6,0,False)
        disc('Alloy',b+n*11,n,8.8,1,12)
    disc('Gloss',c+n*104,n,35,11,32,3)
    ring('Chrome',c+n*110,n,31,1.5,36)
    oval('Blue',c+n*111,(23,4,13),22,8)
    tube('Alloy',[c+n*113+V((x,0,z)) for x,z in circle(24,32,14)],1.6,6,True)
    for x,z,s in [(-8,3,8),(7,6,4),(13,1,4),(4,-2,4),(-3,-6,4),(10,-6,4)]:
        p = c+n*115+V((x,0,z))
        face('Alloy',[p+V((dx*s,0,dz*s)) for dx,dz in [(1,0),(.2,.2),(0,.64),(-.2,.2),(-1,0),
                (-.2,-.2),(0,-.64),(.2,-.2)]],n)
    cylinder('Rubber',c+UP*218+n*72,c+UP*204+n*117,4.5,10)


def brake(c,n,side,sg):
    m = c+n*24
    section('Disc '+side,'brakes',(0,sg*677,0),'rotors')
    for d in [-9,9]:
        lathe('Machined',m+n*d,n,[(79,-3),(157,-3),(158,-2),(158,2),(157,3),(79,3)],72)
    for i in range(42):
        a = i*tau/42
        p = m+V((137*cos(a),0,137*sin(a)))
        block('Steel',p,(39,13,4),rot=(0,-a,0))
    for r in range(90,157,8):
        ring('Aluminum',m+n*12,n,r,.45,64,4)
    disc('Steel',m+n*11,n,85,37,48,3)
    disc('Gunmetal',m+n*29,n,76,5,48,2)
    disc('Liner',m+n*32,n,33,5,40,1)
    ring('Steel',m+n*35,n,32,2.2,40)
    for i in range(5):
        a = tau*i/5 + pi/2
        p=m+V((57*cos(a),0,57*sin(a)))+n*32
        disc('Gap',p,n,10,3,18)
        ring('Cast',p+n*1.5,n,10,1,14,5)
    section('Caliper '+side,'brakes',(63,sg*558,102))
    for s in [-1,1]:
        block('Cast',m+V((126,sg*22*s,0)),(63,23,142),11)
        disc('Steel',m+V((126,sg*24*s,0)),n,24,27,28,3)
    block('Cast',m+BACK*164,(17,66,127),8)
    for d in [-51,51]:
        block('Cast',m+BACK*145+UP*d,(47,75,34),11)
        bolt(m+BACK*129+n*38+UP*d,n,6)
    section('Pads '+side,'brakes',(114,sg*608,0),'pads')
    for s in [-1,1]:
        outline = rounded([(86,-56),(121,-73),(141,-64),(153,-34),(154,27),
                           (142,66),(116,74),(88,58),(98,28),(99,-25)],8)
        slab('Pad',[m+V((x,0,z))+n*(s*12) for x,z in outline],n*(s*9),'Gunmetal')
        slab('Steel',[m+V((x,0,z))+n*(s*21) for x,z in outline],n*(s*3))
    section('Brake hose '+side,'brakes',(150,sg*421,182),'lines')
    hoses = [m+V((119,-sg*29,35)),m+V((175,-sg*109,86)),m+V((165,-sg*187,194)),m+V((14,-sg*158,291))]
    pipe('Rubber',hoses,6,10)
    for p in [hoses[0],hoses[-1]]:
        disc('Brass',p,UP,10,33,8,1)
        disc('Steel',p+UP*10,UP,12,9,12)


def suspension(c,n,side,sg):
    section('Hub '+side,'wheels',(0,sg*440,15),'bearing')
    disc('Cast',c-n*25,n,72,74,36,6)
    for h,r,b in [(1,68,13),(10,46,9),(22,37,21)]:
        disc('Aluminum',c+n*h,n,r,b,40,2)
    for i in range(5):
        t = i*tau/5
        p=c+V((cos(t)*57,0,sin(t)*57))
        cylinder('Steel',p,p+n*59,6.3,12)
        ring('Chrome',p+n*55,n,5.8,.86,12,4)
    section('Strut '+side,'suspension',(0,sg*390,522),'struts')
    bottom = c-n*114+UP*19
    axis = (UP-n*.205).normalized()
    cylinder('Gunmetal',bottom,bottom+axis*293,30,32,4)
    cylinder('Chrome',bottom+axis*269,bottom+axis*509,14,28)
    for h,r in [(0,35),(48,39),(234,86),(481,83),(508,63)]:
        disc('Steel',bottom+axis*h,axis,r,16,30,3)
    section('Spring '+side,'suspension',(45,sg*555,573),'springs')
    path = [bottom+axis*(241+230*t)+BACK*(62*sin(t*tau*6))+n*(62*cos(t*tau*6)) for t in seq(144)]
    tube('Satin',path,9,9)
    section('Control arm '+side,'suspension',(0,sg*384,-49),'controlArms')
    a,b,d = c+V((-197,-sg*441,-37)),c+V((193,-sg*407,-49)),c+V((0,-sg*108,-62))
    slab('Cast',[a,b,d],UP*24)
    for p in [a,b,d]:
        disc('Steel',p,UP,37,59,24,6)
        disc('Rubber',p,UP,28,62,24,4)
        bolt(p+UP*31,UP,14)
    section('Tie rod '+side,'suspension',(-102,sg*310,6),'steering')
    cylinder('Steel',c+V((-82,-sg*399,-11)),c+V((-53,-sg*127,35)),14)
    disc('Cast',c+V((-53,-sg*127,35)),UP,28,54,24,5)
    section('Halfshaft '+side,'drivetrain',(0,sg*182,148),'axles')
    cylinder('Steel',c-n*728,c-n*46,16,24)
    for b in [124,592]:
        for i in range(6):
            disc('Rubber',c-n*(b+i*12),n,49-i*3.2,14,24,5)
        disc('Chrome',c-n*(b-9),n,46,7,24)


def wheels():
    for sg,hand in [(-1,'L'),(1,'R')]:
        for x,where,y in [(FRONT,'F',782.32),(REAR,'R',784.86)]:
            side = where+hand
            c=V((x,sg*y,AXLE))
            n=RIGHT*sg
            section('Tire '+side,'wheels',(0,sg*1316,0),'tires')
            tire(c,n)
            section('Rim '+side,'wheels',(0,sg*981,0),'wheels')
            wheel(c,n)
            brake(c,n,side,sg)
            suspension(c,n,side,sg)
