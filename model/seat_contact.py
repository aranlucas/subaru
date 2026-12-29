"""Compression of the two cloth seat sections during the fold.

The compliant surfaces meet along an estimated plane. The metal floor pan,
head restraints and carpeted luggage panels keep their original shape.
"""
from math import cos, sin, radians, sqrt, pi
import bpy
from geometry import V, UP, BACK, LENGTH, ease
from motion import HINGES
from seating import receivers

# The upholstery rolls into contact near the hinge first, then the knee
# roll. Export these intervals with the targets for the WebGL animation.
STAGES=(('Hip',.12,.74),('Knee',.74,.969))


def compression(p,hinge,angle,back,receiver=False):
    x,y,z=p
    px,_,pz=hinge
    # Compare both surfaces in the fully folded frame. The slightly
    # inclined contact line follows the slope of the bench beneath it.
    c,s=cos(angle),sin(angle)
    u=px+(x-px)*c-(z-pz)*s if back else x
    h=pz+(x-px)*s+(z-pz)*c if back else z
    slope=.147
    # The soft center of each seat nestles into the lumbar recess.
    # Relieve less material here than beneath the projecting bolsters.
    inset=1-ease((abs(abs(y)-390)-72)/139)
    welt=ease((abs(y)-120)/21)*(1-ease((abs(y)-148)/47))
    line=716+slope*(3130-u)+(23*inset+19*welt)*(1-ease((u-3080)/146))
    if receiver:
        # Recess the buckle unchanged on its short flexible anchor.
        return -UP*79,1.
    overlap=line+2-h if back else h-line+2
    if overlap < -36:return V(),0.
    # Ease the change of section over the last few millimetres instead
    # of producing a hard crease at the edge of the contact patch.
    relief=.5*(overlap+sqrt(overlap**2+36))
    displacement=BACK*(relief/(s+slope*c)) if back else -UP*relief
    return displacement,ease((u-2970)/209)


def shape_keys():
    for side,tag in [('L','Left'),('R','Right')]:
        rear='Rear seatback '+side
        motion,hinge,_,degrees=HINGES[rear]
        for name in (rear,tag+' bench cushion'):
            obj=bpy.data.objects[name]
            obj['pressWith']=motion
            obj['contactRange']=[v for _,start,stop in STAGES for v in (start,stop)]
            basis=obj.shape_key_add(name='Basis')
            hip,knee=[obj.shape_key_add(name=label,from_mix=False) for label,_,_ in STAGES]
            lo,hi=receivers.get(name,(0,0))
            for i,key in enumerate(basis.data):
                p=(key.co+obj.location)*1000
                p.x+=LENGTH/2
                delta,t=compression(p,hinge,radians(degrees),name==rear,lo<=i<hi)
                hip.data[i].co=key.co+delta*(t*.001)
                knee.data[i].co=key.co+delta*((1-t)*.001)
    bpy.context.view_layer.update()


def drive_keys(scene):
    # Native Blender drivers follow the panel itself, including when an
    # artist scrubs the timeline or rotates just one backrest by hand.
    for obj in scene.objects:
        if 'pressWith' not in obj:continue
        name='Rear seatback '+obj['pressWith'][-1]
        angle=radians(HINGES[name][3])
        for label,start,stop in STAGES:
            key=obj.data.shape_keys.key_blocks[label]
            driver=key.driver_add('value').driver
            # Interpolated quaternion channels can have non-unit
            # length. Their ratio gives the evaluated hinge angle.
            for channel,i in [('fold',2),('real',0)]:
                variable=driver.variables.new()
                variable.name=channel
                variable.type='SINGLE_PROP'
                target=variable.targets[0]
                target.id=scene.objects[name]
                target.data_path=f'rotation_quaternion[{i}]'
            # Use the same cosine ramp as the Three.js assembly.
            driver.expression=(f'0.5-0.5*cos({pi}*min(1,max(0,'
                               f'(-2*atan2(fold,real)-{start*angle})/{(stop-start)*angle})))')
