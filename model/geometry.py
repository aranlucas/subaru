"""Small surface-modeling toolkit for the SK Forester.

Design coordinates are millimeters from the front bumper, +Y to the passenger
side, Z up. Build surfaces in that frame, then center the vehicle and convert
to meters at the Blender boundary. Each section is one independently movable
node, even when it has many small pieces of hardware.
"""
from math import atan2, cos, exp, pi, sin, sqrt, tau
from collections import defaultdict
from dataclasses import dataclass, field
from mathutils import Vector, Euler
import bpy
import motion

V = Vector
from dimensions import LENGTH, FRONT, REAR, AXLE
import dimensions as spec
UP = V((0, 0, 1))
RIGHT = V((0, 1, 0))
BACK = V((1, 0, 0))


def clamp(t, a=0., b=1.):
    return min(b, max(a, t))


def mix(a, b, t):
    return a * (1-t) + b*t


def ease(t):
    t = clamp(t)
    return t*t*(3-2*t)


def seq(n, a=0., b=1.):
    return [mix(a, b, i/n) for i in range(n+1)]


def curve(keys, x, tension=0.):
    """Shape-preserving cubic through measured sections."""
    if x <= keys[0][0]:
        return keys[0][1]
    if x >= keys[-1][0]:
        return keys[-1][1]
    for i in range(len(keys)-1):
        a, p = keys[i]
        b, q = keys[i+1]
        if x <= b:
            t = (x-a)/(b-a)
            def slope(j):
                if j < 0 or j+1 == len(keys):
                    return (q-p)/(b-a)
                return (keys[j+1][1]-keys[j][1])/(keys[j+1][0]-keys[j][0])
            def grad(m, n):
                return 0 if m*n <= 0 else (1-tension)*2*m*n/(m+n)
            g = grad(slope(i-1), slope(i))
            h = grad(slope(i), slope(i+1))
            return mix(p, q, ease(t)) + (b-a)*t*(1-t)*(g*(1-t)-h*t)


def spline(points, steps=5, closed=False):
    """Sample an open or continuous cardinal spline."""
    p = list(map(V, points))
    out = []
    for j in range(len(p) if closed else len(p)-1):
        a, b, c, d = [p[i%len(p) if closed else max(0, min(i, len(p)-1))] for i in range(j-1, j+3)]
        for t in seq(steps)[:-1]:
            out.append(b+(c-a)*(.5*t)+(a*2-b*5+c*4-d)*(.5*t*t)+(-a+b*3-c*3+d)*(.5*t*t*t))
    if not closed:
        out.append(p[-1])
    return out


def rounded(points, radius=8., steps=4):
    """Round the corners of a polygon, preserving the straight portions."""
    p = list(map(V, points))
    out = []
    for i, center in enumerate(p):
        prev, nxt = p[i-1]-center, p[(i+1)%len(p)]-center
        r = radius[i] if isinstance(radius, (list, tuple)) else radius
        k = min(r, prev.length*.48, nxt.length*.48)
        if k < 1.e-4:
            out.append(center)
            continue
        a, b = center + prev.normalized()*k, center + nxt.normalized()*k
        out.extend(a*(1-t)**2 + center*(2*t*(1-t)) + b*t*t for t in seq(steps))
    return out


def densify(points, step=30, closed=False):
    p = list(map(V, points))
    out = []
    for a, b in zip(p, p[1:] + ([p[0]] if closed else [])):
        n = max(1, int((a-b).length/step + .99))
        out.extend(mix(a,b,t) for t in seq(n)[:-1])
    if not closed:
        out.append(p[-1])
    return out


def circle(r, n=48, ry=None, center=(0,0), angle=0.):
    return [(center[0]+r*cos(a+angle), center[1]+(ry or r)*sin(a+angle)) for a in seq(n,0,tau)[:-1]]


# sRGB color, metallic, roughness, optional emission strength
FINISH = {
    'Crystal White Pearl': ('e1e2e0', .22, .245),
    'Handle': ('bec1bf', .32, .29),
    'Grip': ('dfdfdb', .19, .26),
    'Heater': ('503f34', .17, .59),
    'Glass': ('22313f', .46, .095),
    'Privacy': ('111922', .45, .105),
    'Side tint': ('26394b', .24, .095),
    'Rear tint': ('121921', .29, .08),
    'Headliner': ('64686c', .04, .73),
    'Weatherstrip': ('16171a', .025, .62),
    'Parcel fabric': ('242427', .008, .91),
    'Load liner': ('1d1c1f', .02, .68),
    'Upper quarter trim': ('c3c0b8', .015, .67),
    'Garnish': ('28292c', .02, .53),
    'Cargo carpet': ('272627', .006, .97),
    'Carpet': ('202126', .01, .98),
    'Upholstery': ('494749', .05, .47),
    'Stitch': ('aaa198', .03, .7),
    'Display': ('071623', .31, .19),
    'Dash grain': ('343336', .015, .64),
    'Dash pad': ('48464a', .01, .61),
    'Carbon trim': ('2d2c31', .12, .44),
    'Piano black': ('151419', .14, .205),
    'Vent black': ('101014', .025, .72),
    'Interior silver': ('aaa9aa', .67, .321),
    'Instrument': ('1b191e', .015, .75),
    'Wheel skin': ('333237', .017, .58),
    'Woven cloth': ('b0afae', .0, .90),
    'Engine polymer': ('333136', .016, .548),
    'Duct resin': ('222124', .007, .649),
    'Cover ribs': ('6c6a70', .19, .38),
    'Hood blanket': ('2a292d', .007, .87),
    'Seat cloth': ('a6a4a1', .004, .86),
    'Seat binding': ('49474a', .005, .71),
    'Padded cloth': ('bab8b5', .002, .83),
    'Key surround': ('2c2b2d', .04, .39),
    'Tray lining': ('363438', .01, .67),
    'Door fabric': ('92908d', .005, .84),
    'Roof felt': ('a5a4a2', .0, .87),
    'LCD blue': ('252848', .04, .36, .56),
    'LCD tile': ('284573', .07, .36, .58),
    'LCD black': ('181623', .04, .42, .35),
    'LCD white': ('aaa9bc', .02, .5, .5),
    'Paper': ('bfbeb8', .002, .92),
    'Warning stripe': ('c29743', .0, .79),
    'Printed ink': ('bcbab8', .01, .59, .065),
    'Tell-tale': ('f75b0f', .01, .51, .43),
    'Hazard': ('63131a', .07, .28),
    'Ice Blue': ('77bff5', .2, .25, .82),
    'Windshield': ('1a2835', .18, .12),
    'Gloss': ('12151a', .20, .18),
    'Rubber': ('16171b', .02, .76),
    'Tire': ('1c1d1f', .03, .67),
    'Tread': ('25272a', .02, .64),
    'Molded rubber': ('37393b', .035, .54),
    'Tire flank': ('212326', .035, .58),
    'Sipe': ('08090b', .01, .96),
    'Cover lens': ('a7bfce', .02, .038),
    'Lamp lens': ('384453', .38, .075),
    'Prism': ('dce5ea', .68, .14),
    'Smoked chrome': ('52575c', .9, .14),
    'Brushed': ('999d9e', .89, .335),
    'Pearl': ('e2e3e2', .095, .335),
    'Air guide': ('0b0b0e', .02, .62),
    'Slat': ('0c0d0e', .15, .35),
    'Ceramic': ('212124', .075, .16),
    'Reveal': ('29292a', .05, .43),
    'Blackout': ('0b0b0e', .05, .57),
    'Louver edge': ('353538', .56,.35),
    'Satin': ('24262b', .11, .49),
    'Trim': ('272a30', .17, .39),
    'Liner': ('101115', .01, .85),
    'Gap': ('07080a', 0., .81),
    'Shadow': ('030304', 0., 1),
    'Frame chrome': ('c8cbd0', .91, .224),
    'Wing chrome': ('dee0e4', .89, .212),
    'Chrome': ('e4e7eb', .975, .16),
    'Aluminum': ('c1c4ca', .83, .26),
    'Alloy': ('d7d9dd', .84, .205),
    'Machined': ('d3d1cd', .89, .32),
    'Cast': ('888d91', .78, .4),
    'Steel': ('63676b', .83, .31),
    'Gunmetal': ('46494f', .78, .29),
    'Wheel cover': ('c7c8c6', .56, .278),
    'Wheel Black': ('15171c', .64, .23),
    'Dark Glass': ('232b35', .68, .14),
    'Reflector': ('c5d0db', .87, .15),
    'Mirror glass': ('d1d3d5', .97, .062),
    'Mirror cap': ('1d1e21', .23, .214),
    'Optic': ('374150', .74, .10),
    'Lamp': ('f3f9ff', .15, .19, 2.1),
    'DRL': ('eef6ff', .19, .20, 1.36),
    'Amber': ('f47b16', .42, .18, .21),
    'Ruby': ('980b0f', .49, .155, .106),
    'Stop': ('fa2919', .33, .17, .42),
    'Red lens': ('630508', .36, .138),
    'Red prism': ('951a10', .44, .195, .12),
    'Blue': ('0a4581', .36, .13),
    'Brightwork': ('e0ecff', .71, .135,.43),
    'White': ('eceef0', .22, .37),
    'Porcelain': ('faf6f0', .05, .3),
    'Filter': ('ede7d7', .03, .81),
    'Leather': ('252931', .06, .61),
    'Thread': ('7c7b77', .05, .73),
    'Yellow': ('ffb619', .22, .29),
    'Copper': ('aa7640', .64, .31),
    'Brass': ('c29458', .77, .28),
    'Red': ('c51e19', .32, .3),
    'Pad': ('514c49', .18, .78),
    'Polymer': ('303234', .17, .47),
    'Tank': ('dfdbbf', .05, .42),
    'Coolant': ('2267bc', .23, .32),
}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    color, metal, rough, *power = FINISH[name]
    rgba = [((int(color[i:i+2],16)/255 + .055)/1.055)**2.4 for i in (0,2,4)] + [1.]
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgba
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = rgba
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rough
    if name in ('Crystal White Pearl', 'Handle', 'Grip', 'Ruby', 'Blue', 'Red lens', 'Gloss'):
        shader.inputs['Coat Weight'].default_value = .58
        shader.inputs['Coat Roughness'].default_value = .14
    if power:
        shader.inputs['Emission Color'].default_value = rgba
        shader.inputs['Emission Strength'].default_value = power[0]
    if name in ('Windshield','Side tint','Rear tint','Cover lens'): 
        shader.inputs['Alpha'].default_value = {'Windshield':.48,'Side tint':.57,'Rear tint':.78,'Cover lens':.145}[name]
        mat.surface_render_method = 'BLENDED'
    return mat


@dataclass
class Section:
    name: str
    system: str
    direction: tuple
    part: str = ''
    vertices: list = field(default_factory=list)
    polygons: list = field(default_factory=list)
    settings: list = field(default_factory=list)
    custom_normals: dict = field(default_factory=dict)

    def make(self):
        if not self.vertices:
            return
        mesh = bpy.data.meshes.new(self.name)
        pivot = motion.pivot(self.name)
        points = self.vertices
        if self.name.startswith(spec.AFT_SECTIONS):
            points = [spec.installed(self.name,p) for p in points]
            if pivot:pivot = spec.installed(self.name,pivot)
        origin = V(pivot or tuple((min(axis)+max(axis))/2 for axis in zip(*points)))
        mesh.from_pydata([(V(p)-origin)*.001 for p in points], [], self.polygons)
        ids = {}
        for name, _ in self.settings:
            if name not in ids:
                ids[name] = len(ids)
                mesh.materials.append(material(name))
        for f, (mat, smooth) in zip(mesh.polygons, self.settings):
            f.material_index = ids[mat]
            f.use_smooth = smooth
        mesh.validate()
        mesh.update()
        if self.custom_normals:
            normals = [(0.,0.,0.)]*len(mesh.vertices)
            for i,normal in self.custom_normals.items():
                # Transform the analytic surface normal by the inverse
                # transpose of the quarter-panel section change.
                if points is self.vertices:
                    normals[i] = normal
                    continue
                x,_,z = self.vertices[i]
                dx = spec.aft_rise(self.name,x+.5,z)-spec.aft_rise(self.name,x-.5,z)
                dz = spec.aft_rise(self.name,x,z+.5)-spec.aft_rise(self.name,x,z-.5)
                nx,ny,nz = normal
                nz /= (1+dz)
                normals[i] = tuple(V((nx-dx*nz,ny,nz)).normalized())
            mesh.normals_split_custom_set_from_vertices(normals)
        obj = bpy.data.objects.new(self.name, mesh)
        collection = bpy.data.collections.get(self.system)
        if not collection:
            collection = bpy.data.collections.new(self.system)
            bpy.context.scene.collection.children.link(collection)
        collection.objects.link(obj)
        obj.location = (origin - V((LENGTH/2,0,0)))*.001
        x,y,z = self.direction
        obj['explode'] = [x*.001, z*.001, -y*.001]
        obj['system'] = self.system
        motion.metadata(obj,self.name)
        if self.part:
            obj['part'] = self.part
        return obj


sections = {}
current = None


def section(name, system='body', direction=(0,0,0), part=''):
    global current
    if name not in sections:
        sections[name] = Section(name, system, direction, part)
    current = sections[name]
    return current


def mesh(mat, pts, faces, smooth=True, outside=None, normals=None):
    offset = len(current.vertices)
    if outside is not None:
        f = faces[len(faces)//2]
        a, b, c = [V(pts[i]) for i in f[:3]]
        # On a wraparound panel the local outward direction can be
        # perpendicular to (or turn past) the original projection axis.
        # Use the surface tangent frame that also supplies the split normals.
        outward = normals[f[0]] if normals is not None and normals[f[0]] is not None else outside
        if (b-a).cross(c-a).dot(V(outward)) < 0:
            faces = [f[::-1] for f in faces]
    if normals is not None:
        for i, vec in enumerate(normals):
            if vec is not None:
                current.custom_normals[offset+i] = tuple(V(vec).normalized())
    current.vertices.extend(pts)
    current.polygons.extend([tuple(i+offset for i in f) for f in faces])
    current.settings.extend([(mat, smooth)]*len(faces))


def grid(mat, rows, wrap=False, loop=False, smooth=True, outside=None, normals=None):
    rows = [list(line) for line in rows]
    m, n = len(rows), len(rows[0])
    assert all(len(row)==n for row in rows)
    index = lambda j, i: (j%m)*n + i%n
    faces = [(index(j,i), index(j,i+1), index(j+1,i+1), index(j+1,i))
             for j in range(m if loop else m-1) for i in range(n if wrap else n-1)]
    mesh(mat, [pt for line in rows for pt in line], faces, smooth, outside, normals)


def patch(mat, fn, nu, nv, outside=None):
    us = seq(nu) if isinstance(nu,int) else nu
    vs = seq(nv) if isinstance(nv,int) else nv
    grid(mat, [[fn(u,v) for u in us] for v in vs], outside=outside)


def face(mat, pts, outside=None, smooth=False):
    pts = list(pts)
    mesh(mat, pts, [tuple(range(len(pts)))], smooth, outside)


def fan(mat, pts, center=None, outside=None):
    pts = list(map(V,pts))
    c = V(center) if center is not None else sum(pts,V()) / len(pts)
    mesh(mat, [c]+pts, [(0,1+i,1+(i+1)%len(pts)) for i in range(len(pts))], True, outside)


def basis(axis):
    z = V(axis).normalized()
    u = (UP if abs(z.z) < .9 else BACK).cross(z).normalized()
    return u, z.cross(u), z


def tube(mat, path, radius, n=8, closed=False, caps=True):
    p = list(map(V,path))
    rows = []
    for i, center in enumerate(p):
        prev = p[i-1] if i or closed else p[0]
        nxt = p[(i+1)%len(p)] if (i+1)<len(p) or closed else center
        z = (nxt-prev).normalized()
        if i == 0:
            u,v,z = basis(z)
        else:
            u = (u - z*z.dot(u)).normalized()
            v = z.cross(u)
        r = radius[i] if isinstance(radius,(list,tuple)) else radius
        rows.append([center + u*a + v*b for a,b in circle(r,n)])
    grid(mat, rows, wrap=True, loop=closed)
    if not closed and caps:
        face(mat, rows[0][::-1])
        face(mat, rows[-1])


def pipe(mat, points, radius, n=8, steps=5, closed=False):
    tube(mat, spline(points,steps,closed),radius,n,closed)


def lathe(mat, center, axis, profile, n=48, closed=True, caps=False, smooth=True):
    """Revolve a section given as (radius, distance along axis) pairs."""
    u,v,z = basis(axis)
    c = V(center)
    rows = [[c + z*h + u*a + v*b for a,b in circle(r,n)] for r,h in profile]
    grid(mat,rows,wrap=True,loop=closed,smooth=smooth)
    if caps:
        face(mat, rows[0], -z)
        face(mat, rows[-1], z)


def cylinder(mat, a, b, radius, n=24, bevel=0, smooth=True):
    a, b = V(a),V(b)
    h = (b-a).length
    d = min(radius*.48,h*.45,bevel)
    profile = [(radius,0),(radius,h)] if d<=0 else [
        (radius-d,0),(radius-d*.29,d*.29),(radius,d),(radius,h-d),(radius-d*.29,h-d*.29),(radius-d,h)]
    lathe(mat,a,b-a,profile,n,False,True,smooth)


def disc(mat, center, axis, radius, width, n=32, bevel=0):
    a = V(axis).normalized()*(width/2)
    cylinder(mat, V(center)-a,V(center)+a,radius,n,bevel)


def ring(mat, center, axis, radius, thickness, n=48, k=8):
    lathe(mat,center,axis,circle(thickness,k,center=(radius,0)),n)


def oval(mat, center, size, segs=24, rings=12, rot=None):
    c = V(center)
    m = Euler(rot).to_matrix() if rot else None
    def point(a,b):
        p = V((size[0]*cos(a)*cos(b),size[1]*sin(a)*cos(b),size[2]*sin(b)))
        return c+(m@p if m else p)
    rows = [[point(a,b) for a in seq(segs,0,tau)[:-1]] for b in seq(rings,-pi*.4999,pi*.4999)]
    grid(mat, rows, True)


def block(mat, center, size, bevel=0, rot=None, segs=3):
    """Box with actual bevel geometry and tangent support rings."""
    c, half = V(center),V(size)*.5
    d = min(min(half)*.98, bevel)
    m = Euler(rot).to_matrix() if rot else None
    def point(x,y,z):
        p = V((x,y,z))
        return c+(m@p if m else p)
    if not d:
        pts = [point(half.x*x,half.y*y,half.z*z) for z in [-1,1] for y in [-1,1] for x in [-1,1]]
        mesh(mat,pts,[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],False)
        return
    rows = []
    for side in [-1,1]:
        for a in seq(segs,-pi*.5,0) if side<0 else seq(segs,0,pi*.5):
            z = side*(half.z-d)+d*sin(a)
            r = max(d*cos(a),.0001)
            row = []
            for i,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                row.extend(point(x*(half.x-d)+r*cos(t),y*(half.y-d)+r*sin(t),z)
                           for t in seq(segs,i*pi/2,(i+1)*pi/2))
            rows.append(row)
    grid(mat, rows, True)
    face(mat,rows[0][::-1])
    face(mat,rows[-1])


def slab(mat, points, vector, sides=None):
    a = list(map(V,points))
    b = [p+V(vector) for p in a]
    face(mat,a,-V(vector))
    face(mat,b,vector)
    grid(sides or mat,[a,b],True, smooth=False, outside=(a[len(a)//2]-sum(a,V())/len(a)))


def bolt(center, axis, radius=5, mat='Aluminum'):
    c, d = V(center), V(axis).normalized()
    disc('Steel', c,d,radius*1.28,radius*.23,14)
    cylinder(mat,c,c+d*radius*.87,radius,6,0,False)
    disc('Gunmetal',c+d*radius*.88,d,radius*.38,.2,6)
# Cache curves once per legend. Form the lettering on the curved surface so
# embossed marks remain attached and legible from oblique viewing angles.
_legends = {}


def lettering(mat,text,fn,bold=.008,bevel=0.,printed=False):
    key=text,bold,bevel,printed
    if key not in _legends:
        font=bpy.data.curves.new('Legend','FONT')
        font.body=text
        font.size=1
        font.offset=bold
        # Printed dial markings use a single layer of triangles. Raised
        # lettering keeps its extrusion on badges and moulded covers.
        font.extrude=0. if printed else .018
        if printed:
            font.fill_mode='FRONT'
        if bevel:
            font.bevel_depth=bevel
            font.bevel_resolution=2
        font.resolution_u=2 if printed else 3
        font.space_character=1.07
        obj=bpy.data.objects.new('Legend',font)
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        glyphs=obj.to_mesh()
        coords=[v.co.copy() for v in glyphs.vertices]
        faces=[tuple(p.vertices) for p in glyphs.polygons]
        mn=[min(p[k] for p in coords) for k in range(3)]
        extent=[max(p[k] for p in coords)-mn[k] for k in range(3)]
        xyz=[[(v[k]-mn[k])/max(.000001,extent[k])-.5 for k in range(3)] for v in coords]
        _legends[key]=xyz,faces
        obj.to_mesh_clear()
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(font)
    coords,faces=_legends[key]
    mesh(mat,[fn(*p) for p in coords],faces,False)
