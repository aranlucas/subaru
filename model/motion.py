"""Articulation for the Blender asset and the web viewer.

Positions below are measured / reconstructed pivot points in the modeling
coordinate frame, not directions from the individual mesh bounding boxes.
"""
from math import radians
import dimensions as spec

# Name, viewer id, hinge point, axis in glTF, signed swing in degrees
HINGES = {
    # The mounting bolt and pin are separate ends of the hinge arm.
    'Bonnet': ('hood', (spec.HOOD_BRACKET[0]+109,0,1111), (0,0,-1), 61),
    # Allow the wraparound tips to rise clear of the rain gutters. The
    # recessed hinge axis lies forward of the middle of the roof cut.
    'Liftgate': ('hatch', (4057,0,1628), (0,0,1), 95),
    'Fuel door': ('fuel', (3829,874,977), (0,1,0), 101),
    'Glove box': ('glovebox', (1709,375,715), (0,0,-1), 36),
    'Console lid': ('console', spec.CONSOLE_PIN, (0,0,-1), 94),
    'Air box lid': ('airbox', (712,548,882), (0,0,-1), 52),
    'Rear seatback L': ('seatL', (3270,-401,764), (0,0,1), 95),
    'Rear seatback R': ('seatR', (3270,268,764), (0,0,1), 95),
    'Fuse box lid': ('fuseLid', (882,-580,956), (0,0,-1), 77),
    'Cargo cover': ('cargoFloor', (3520,0,705), (0,0,1), 43),
}
ATTACHED = { 'Rear wiper':'Liftgate','Gate light L':'Liftgate','Gate light R':'Liftgate' }
for hand, sign in [('L',-1),('R',1)]:
    for pos,x,angle in [('Front',1441,68),('Rear',2558,84)]:
        door = f'{pos} door {hand}'
        HINGES[door] = (f'{pos.lower()}{hand}',(x,sign*829,777),(0,1,0),sign*angle)
        pane = f'{pos} window {hand}'
        # The pane follows the curvature of its regulator rails. A straight
        # slide exposes the bottom lip through the concave outer door skin.
        # This virtual axis is parallel to the beltline, inside the cabin.
        height, travel = (883,19.95) if pos=='Front' else (945,15.6)
        HINGES[pane] = (f'window{pos[0]}{hand}',(x+460,-sign*643,height),(1,0,0),-sign*travel)
        ATTACHED[pane] = door


def pivot(name):
    return HINGES.get(name,(None,None))[1]


def metadata(obj,name):
    obj['component'] = name
    if name=='Liftgate':
        obj['staySleeve']=[v*.001 for pair in spec.STAY_SLEEVE for v in pair]
        for key,point in [('stayFoot',spec.STAY_FOOT),('stayEye',spec.STAY_EYE)]:
            x,y,z=spec.installed('Liftgate' if key=='stayEye' else 'Luggage tub',point)
            obj[key]=[(x-spec.LENGTH/2)*.001,z*.001,y*.001]
        for index,key in enumerate(['loomFeet','loomEyes']):
            positions=[]
            for pair in spec.GATE_LOOMS:
                x,y,z=spec.installed('Liftgate' if index else 'Rear gate frame',pair[index])
                positions.extend(((x-spec.LENGTH/2)*.001,z*.001,-y*.001))
            obj[key]=positions
    if name in HINGES:
        key, point, axis, degrees = HINGES[name]
        x,y,z=spec.installed(name,point)
        obj['motion'] = key
        obj['hinge'] = [(x-spec.LENGTH/2)*.001,z*.001,-y*.001]
        obj['axis'] = list(map(float,axis))
        obj['swing'] = radians(degrees)
    if ATTACHED.get(name):
        obj['mount'] = HINGES[ATTACHED[name]][0]
