"""Beam wipers and their parked arms, in the local windshield frame."""
from geometry import *


def front_wipers(screen,scuttle):
    section('Front wipers','filters',(-115,0,330),'wipers')
    for driver in (True,False):
        # The nominal 26 and 17 inch blades use 650 and 425 mm rubbers.
        # Follow the curved screen, so the unloaded arm never floats
        # above the glass or disappears below its black ceramic edge.
        length=650 if driver else 425
        # Leave a small gap between the two parked end caps.
        left=.364 if driver else .932
        def pos(t,span):
            h=(.006+.018*t+.002*sin(pi*t) if driver else .015-.009*t)
            return screen(left-span*t,h)
        span=length/752
        samples=seq(58)
        for _ in range(3):
            path=[pos(t,span) for t in samples]
            span*=length/sum((b-a).length for a,b in zip(path,path[1:]))
        points=[pos(t,span) for t in samples]
        assert abs(sum((b-a).length for a,b in zip(points,points[1:]))-length)<.1
        def frame(t):
            u=left-span*t
            edge=screen(u,.116)-screen(u,0)
            along=pos(t+.001,span)-pos(t-.001,span)
            normal=edge.cross(along).normalized()
            if normal.z<0:normal.negate()
            return pos(t,span),normal.cross(along).normalized(),normal
        def shape(t,width,height):
            center,up,normal=frame(t)
            return center+up*width+normal*height
        def beam(mat,profile,stations):
            rows=[[shape(t,w,d) for w,d in profile] for t in stations]
            grid(mat,rows,True)
            for row in (rows[0],rows[-1]):face(mat,row)
        beam('Rubber',[(-.35,-.12),(-1.7,3.3),(-4.6,4.5),(-4.5,6.5),
                       (4.5,6.5),(4.5,4.5),(1.7,3.3),(.35,-.12)],samples)
        beam('Satin',rounded([(-7,5.9),(-7.8,9),(-5,12.7),(-1,14.8),
                              (5,11),(8.2,9),(7,5.9)],1.45,3),samples)
        tube('Trim',[shape(t,-6.5,11.2) for t in samples],1.12,6)
        for t in [0,.969]:
            beam('Garnish',rounded([(-8,5),(-8,11),(-1,16),(8,12),(8,5)],2,3),
                 seq(3,t,t+.031))
        # A sprung saddle, locking tab and transverse pivot attach the
        # blade to a stamped metal arm that gets wider at its spindle.
        d=37/length
        beam('Trim',rounded([(-11,9),(-11,25),(-8,28),(9,28),(11,25),(11,9)],3,3),
             seq(10,.5-d,.5+d))
        beam('Garnish',rounded([(-7,26),(-6,30),(6,30),(7,26)],1.35,3),
             seq(5,.5-d*.76,.5-d*.12))
        base=scuttle(-.67 if driver else -.236,.393 if driver else .695)
        axis=V((-.21,0,1)).normalized()
        ring('Rubber',base+axis*5,axis,21,5,32)
        disc('Satin',base+axis*11,axis,20,21,28,3)
        start=base+axis*22
        end=shape(.509,0,22)
        elbow=mix(start,end,.333)+V((14,0,12))
        catch=end+V((-4,-70,1))
        points=spline([start,elbow,mix(elbow,catch,.56)+UP*5,catch,end],9)
        rows=[]
        for i,p in enumerate(points):
            direction=(points[min(len(points)-1,i+1)]-points[max(i-1,0)]).normalized()
            across=direction.cross(axis).normalized()
            rise=across.cross(direction).normalized()
            width=7+8.5*(1-ease((i-7)/9))
            depth=3.6+3.9*(1-ease((i-11)/6))
            rows.append([p+across*x+rise*y for x,y in
                         rounded([(-width,-depth),(-width,depth),(width,depth),(width,-depth)],2,3)])
        grid('Garnish',rows,True)
        face('Garnish',rows[0])
        face('Garnish',rows[-1])
        disc('Trim',start+axis*6,axis,14,13,27,3)
        disc('Satin',start+axis*12,axis,9,3,21,1)
        cylinder('Satin',rows[9][2],rows[9][9],4,14,1)
