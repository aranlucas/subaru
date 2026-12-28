"""Articulation for the Blender asset and the web viewer.

Positions below are measured / reconstructed pivot points in the modeling
coordinate frame, not directions from the individual mesh bounding boxes.
"""
from math import radians
import dimensions as spec

# Name, viewer id, hinge point, axis in glTF, signed swing in degrees
HINGES = {
    'Bonnet': ('hood', (1222,0,1110), (0,0,-1), 61),
    'Liftgate': ('hatch', (4071,0,1532), (0,0,1), 95),
    'Fuel door': ('fuel', (3812,874,983), (0,1,0), 101),
    'Glove box': ('glovebox', (1709,375,715), (0,0,-1), 36),
    'Console lid': ('console', (2390,0,745), (0,0,-1), 68),
    'Air box lid': ('airbox', (712,548,882), (0,0,-1), 52),
    'Rear seatback L': ('seatL', (3301,-268,766), (0,0,1), 95),
    'Rear seatback R': ('seatR', (3301,401,766), (0,0,1), 95),
    'Fuse box lid': ('fuseLid', (882,-580,956), (0,0,-1), 77),
    'Cargo cover': ('cargoFloor', (3540,0,725), (0,0,1), 43),
}
# Per-panel travel in millimeters in Blender axes.
SLIDERS = {}
ATTACHED = { 'Rear wiper':'Liftgate','Gate light L':'Liftgate','Gate light R':'Liftgate' }
for hand, sign in [('L',-1),('R',1)]:
    for pos,x,angle in [('Front',1457,68),('Rear',2587,84)]:
        door = f'{pos} door {hand}'
        HINGES[door] = (f'{pos.lower()}{hand}',(x,sign*829,777),(0,1,0),sign*angle)
        pane = f'{pos} window {hand}'
        SLIDERS[pane] = (f'window{pos[0]}{hand}',(10,sign*73,-477 if pos=='Front' else -352))
        ATTACHED[pane] = door


def pivot(name):
    return HINGES.get(name,(None,None))[1]


def metadata(obj,name):
    obj['component'] = name
    if name=='Liftgate':
        for key,point in [('stayFoot',spec.STAY_BRACKET),('stayEye',spec.STAY_EYE)]:
            x,y,z=point
            obj[key]=[(x-spec.LENGTH/2)*.001,z*.001,y*.001]
    if name in HINGES:
        key, (x,y,z), axis, degrees = HINGES[name]
        obj['motion'] = key
        obj['hinge'] = [(x-2312.5)*.001,z*.001,-y*.001]
        obj['axis'] = list(map(float,axis))
        obj['swing'] = radians(degrees)
    if name in SLIDERS:
        key,(x,y,z) = SLIDERS[name]
        obj['motion'] = key
        obj['slide'] = [x*.001,z*.001,-y*.001]
    if ATTACHED.get(name):
        obj['mount'] = HINGES[ATTACHED[name]][0]
