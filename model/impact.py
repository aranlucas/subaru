"""Curved bumper beams and energy absorbers, separate from the plastic covers.
Reference reconstruction for the viewer, not collision repair dimensions.
"""
from geometry import *


def reinforcements():
    for rear in (False,True):
        name,part=('Rear','rearBumper') if rear else ('Front','frontBumper')
        direction=1 if rear else -1
        out=BACK*direction
        z=531 if rear else 556
        def point(y,depth,h):
            # Arch the section to follow the toe of the vehicle. Leave room
            # between the cooling pack and the back wall of the front beam.
            inset=depth+(55 if rear else 88)*(y/673)**2
            return V((LENGTH-inset if rear else inset,y,z+h))
        section(name+' reinforcement','body',(direction*245,0,0),part)
        ys=seq(56,-652,652)
        profile=rounded([(94,63),(156,63),(165,52),(165,-49),(154,-63),(95,-63),
                         (84,-47),(84,-17),(93,-10),(93,10),(84,18),(84,48)],6)
        ribs=[[point(y,p.x,p.y) for p in profile] for y in ys]
        grid('Steel',ribs,True,outside=-UP)
        for sg in [-1,1]:
            end=ribs[0 if sg<0 else -1]
            face('Gunmetal',end,sg*RIGHT)
            cylinder('Steel',point(sg*637,124,0),point(sg*659,124,0),20,16,3)
            # The two front fasteners sit on different centres. Both
            # crash boxes end on a flat rail face behind the curved beam.
            upper,lower=([spec.FRONT_UPPER,spec.FRONT_LOWER] if not rear else
                         [(spec.REAR_BEAM[0],spec.REAR_BEAM[1],spec.REAR_BEAM[2]+94),spec.REAR_BEAM])
            hi,lo=(V(spec.handed(p,sg)) for p in (upper,lower))
            foot=(hi+lo)*.5
            nose=point(foot.y,155,0)
            rise=hi.z-lo.z
            block('Gunmetal',(foot+nose)*.5,(abs(nose.x-foot.x),98,100),10)
            block('Steel',foot-out*5,(10,138,rise+42),5)
            for fix in (hi,lo):
                disc('Cast',fix+out*2,out,14,5,20,2)
                bolt(fix+out*4,out,8)
                disc('Steel',fix-out*12,out,11,8,12,2)
            for dy in [-42,42]:
                for dz in [-23,23]:
                    disc('Gunmetal',foot+out+RIGHT*dy+UP*dz,out,6,4,15)
            for y0 in [232,356,582]:
                disc('Gunmetal',point(sg*y0,80,31),out,10,12,16)
                bolt(point(sg*y0,74,31),out,6)
            disc('Trim',point(sg*471,80,-8),out,22,36,28,2)
            disc('Gap',point(sg*471,62,-8),out,15,4,26)
        for dy in [-37,35]:
            tube('Brushed',[point(y,83,dy) for y in ys],1.8,6)
        section(name+' absorber','body',(direction*484,0,0),part)
        cross=rounded([(39,61),(83,55),(84,-54),(42,-62),(25,-47),(25,47)],8)
        # Keep the back of the foam against the beam. The lower part
        # follows the rolled cover, leaving clearance behind the toe.
        def pad(y,depth,h):
            inset=0 if rear else 15+24*ease((13-h)/62)
            return point(y,mix(depth,83,inset/58),h)
        def end_shape(y):
            factor=1-.53*ease((abs(y)-447)/155)
            return [pad(y,83-(83-p.x)*factor,p.y*factor) for p in cross]
        foam=[end_shape(y) for y in seq(74,-597,597)]
        grid('Liner',foam,True)
        for side,pts in [(-1,foam[0]),(1,foam[-1])]:
            face('Liner',pts,side*RIGHT)
        for y in range(-476,477,56):
            p=pad(y,25,0)
            block('Trim',p,(11,21,101),5,(0,0 if rear else -.34,0))
            disc('Liner',p+out*6,out,6,4,10)
