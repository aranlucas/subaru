"""Native inspection scene. Keep lights and keyframes out of the web asset."""
from math import atan2, radians, tan
import re
from pathlib import Path
import json
import bpy
from mathutils import Matrix, Vector, Quaternion
from motion import HINGES, ATTACHED
from seat_contact import drive_keys


def lift_supports(scene):
    """Native gas springs. The viewer animates the same profile from
    the exported socket positions, so add these after writing the GLB."""
    from geometry import section, lathe, UP
    import dimensions as spec

    gate=scene.objects['Liftgate']
    frame=scene.objects['Rear gate frame']
    def socket(name,parent,location):
        target=bpy.data.objects.new(name,None)
        parent.users_collection[0].objects.link(target)
        target.empty_display_size=.008
        target.parent=parent
        target.location=parent.matrix_world.inverted()@location
        return target
    def link(name,material,profile,start,end):
        part=section(name)
        lathe(material,(spec.LENGTH*.5,0,0),UP,profile,24)
        obj=part.make()
        # Rebase the turned part at its socket, with local Z along it.
        obj.data.transform(Matrix.Translation(obj.location))
        obj.parent=start
        obj.location=(0,0,0)
        align=obj.constraints.new('DAMPED_TRACK')
        align.target=end
        align.track_axis='TRACK_Z'
    for side,hand in [(1,'R'),(-1,'L')]:
        def point(key):
            x,z,y=gate[key]
            return Vector((x,y*side,z))
        foot=socket('Stay foot '+hand,frame,point('stayFoot'))
        eye=socket('Stay eye '+hand,gate,point('stayEye'))
        link('Stay cylinder '+hand,'Garnish',spec.STAY_SLEEVE,foot,eye)
        # The excess shaft retracts inside the hollow cylinder.
        link('Stay rod '+hand,'Brushed',[(5,0),(5,316)],eye,foot)


def photo_timeline(scene, cameras, set_ups):
    """Still frames after the normal mechanical cycle. Native camera markers
    switch lenses and animate the same assemblies as the browser viewer."""
    scene.frame_set(144)
    scene.frame_end=144+len(cameras)
    scene.timeline_markers['Closed'].camera=scene.camera
    wheels=re.compile(r'^(Tire|Rim|Steel wheel|Wheel cover|Lug nuts|Hub|Disc|Knuckle|Caliper|Inner pad|Outer pad) ([FR][LR])$')
    stationary={'Knuckle','Caliper','Inner pad','Outer pad'}
    movers={obj.name:obj for obj in scene.objects if wheels.match(obj.name) or
            obj.name in ('Front seatback L','Front seatback R','Left front seat','Right front seat')}
    homes={name:obj.location.copy() for name,obj in movers.items()}

    def pose(name,frame,pivot,axis,angle,slide=0.,roll=0.):
        obj=movers[name]
        q=Quaternion(axis,angle)
        p=Vector(pivot)
        obj.rotation_mode='QUATERNION'
        # The hub's local axle is -Y in Blender (+Z in Three.js).
        # The steering pivot lies on it, so the combined quaternion
        # turns the rotating stack without spinning the brake caliper.
        q=q@Quaternion((0,-1,0),radians(roll))
        obj.rotation_quaternion=q
        obj.location=p+q@(homes[name]-p)+Vector((slide,0,0))
        for prop in ('location','rotation_quaternion'):
            obj.keyframe_insert(data_path=prop,frame=frame,group='Photo alignment')

    for frame,key in enumerate([None,*cameras],start=144):
        shot=set_ups.get(key,{})
        if key is not None:
            camera=cameras[key]
            camera.data.clip_start=shot.get('near',.018)
            marker=scene.timeline_markers.new(camera.data.name,frame=frame)
            marker.camera=camera
            for name,(motion,_,(x,y,z),angle) in HINGES.items():
                obj=scene.objects[name]
                turn=angle if motion in shot.get('open',()) else 0
                obj.rotation_quaternion=Quaternion((x,-z,y),radians(turn))
                obj.keyframe_insert(data_path='rotation_quaternion',frame=frame)
        steer=radians(shot.get('steering',0))
        outer=atan2(2.67,2.67/tan(steer)+1.468) if steer else 0
        for name,obj in movers.items():
            wheel=wheels.match(name)
            if wheel:
                component,corner=wheel.groups()
                left=corner[1]=='L'
                front=corner[0]=='F'
                pivot=(-1.3475 if front else 1.3225,-.734 if left else .734,.351)
                yaw=(-steer if left else -outer) if front else 0.
                roll=0 if component in stationary else shot.get('wheelRoll',{}).get(corner,0)
                pose(name,frame,pivot,(0,0,1),yaw,roll=roll)
            else:
                obj.hide_viewport=obj.hide_render=name in shot.get('cutaway',())
                for prop in ('hide_viewport','hide_render'):
                    obj.keyframe_insert(data_path=prop,frame=frame,group='Photo alignment')
                driver=shot.get('driverSeat',{})
                angle=driver.get('recline',0) if name=='Front seatback L' else 0
                slide=(shot.get('passengerSlide',0) if name in ('Front seatback R','Right front seat')
                       else driver.get('slide',0))
                pose(name,frame,(.1025,-.381,.681),(0,1,0),radians(angle),slide)
    scene.frame_set(1)


def reflection_workspaces():
    """Keep both stripe directions available without changing the paint."""
    # The builder uses factory startup. Duplicate Layout in this file only.
    # A windowless Python module may have no viewport to duplicate.
    if not bpy.ops.workspace.duplicate.poll():
        return
    for axis in ('horizontal', 'vertical'):
        previous = set(bpy.data.workspaces)
        bpy.ops.workspace.duplicate()
        workspace, = set(bpy.data.workspaces) - previous
        workspace.name = 'Stripes ' + axis[0].upper()
        for screen in workspace.screens:
            for area in screen.areas:
                if area.type != 'VIEW_3D':
                    continue
                view = area.spaces.active
                view.overlay.show_overlays = False
                view.shading.type = 'SOLID'
                view.shading.light = 'MATCAP'
                view.shading.studio_light = 'check_reflection_' + axis + '.exr'
                view.shading.color_type = 'SINGLE'
                view.shading.single_color = (.86, .86, .86)
                view.shading.show_object_outline = False
                view.region_3d.view_perspective = 'CAMERA'


def prepare():
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, 144
    for label, frame in [('Closed', 1), ('Open', 54), ('Close', 92)]:
        scene.timeline_markers.new(label, frame=frame)
    for obj in list(scene.objects):
        if obj.name.startswith(('Rim ', 'Roof rail ')):
            obj.hide_set(True)
            obj.hide_render = True
        if obj.name in ATTACHED:
            parent = scene.objects[ATTACHED[obj.name]]
            obj.parent = parent
            obj.matrix_parent_inverse = parent.matrix_world.inverted()
        if obj.name in HINGES:
            _, _, (x,y,z), degrees = HINGES[obj.name]
            obj.rotation_mode = 'QUATERNION'
            start,end = (32,112) if ' window ' in obj.name else (54,92)
            for frame, scale in [(1,0), (start,1), (end,1), (144,0)]:
                obj.rotation_quaternion = Quaternion((x,-z,y), radians(degrees)*scale)
                obj.keyframe_insert(data_path='rotation_quaternion', frame=frame)
    drive_keys(scene)
    scene.frame_set(1)
    lift_supports(scene)
    rig = bpy.data.collections.new('Studio')
    scene.collection.children.link(rig)

    def aim(data, location, target):
        obj = bpy.data.objects.new(data.name, data)
        rig.objects.link(obj)
        obj.location = location
        obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
        return obj

    scene.render.resolution_x, scene.render.resolution_y = 2048, 1352
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.world = bpy.data.worlds.new('Ambient')
    scene.world.color = (.32,.32,.32)
    # Share the registered inspection cameras with Three.js.
    # Web Y-up maps to Blender Z-up and positive Z points to the driver.
    poses=Path(__file__).resolve().parents[1]/'src'/'vehicle'/'cameras.json'
    def to_blender(xyz):
        x,y,z=xyz
        return x,-z,y
    cameras={}
    for key,view in json.loads(poses.read_text()).items():
        camera=bpy.data.cameras.new(view['label'])
        aspect=view['width']/view['height']
        camera.sensor_fit='HORIZONTAL'
        # Three.js specifies a vertical FOV. Convert the horizontal
        # film gate to its height before computing focal length.
        camera.lens=camera.sensor_width/(2*aspect*tan(radians(view['fov'])*.5))
        if 'principalPoint' in view:
            # Blender's horizontal film fit uses sensor widths for both
            # shifts. Image rows run down, camera Y points up.
            cx,cy=view['principalPoint']
            camera.shift_x=.5-cx/view['width']
            camera.shift_y=(cy-view['height']/2)/view['width']
        obj=aim(camera,to_blender(view['eye']),to_blender(view['target']))
        obj.name='View / '+view['label']
        obj.rotation_euler.rotate_axis('Z',view['roll'])
        cameras[key]=obj
        if key=='front-angle':
            scene.camera=obj
    photo_timeline(scene,cameras,json.loads(poses.with_name('studioPoses.json').read_text()))
    for name, point, width, height, energy in [
            ('Softbox', (-3,-3,5), 5.4, 2.3, 460),
            ('Fill', (-2,3,3), 4, 3, 270),
            ('Shoulder', (4,-1,4), 4, .9, 365)]:
        light = bpy.data.lights.new(name, 'AREA')
        light.shape = 'RECTANGLE'
        light.size, light.size_y, light.energy = width, height, energy
        aim(light, point, (0,0,.7))
    # Keep the camera transforms evaluated when switching the active view.
    # The initial workspace hides overlays, so wires stay out of the way.
    bpy.context.view_layer.update()
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = (0,0,.83)
            view.region_3d.view_distance = 6.7
            view.region_3d.view_rotation = scene.camera.rotation_euler.to_quaternion()
    reflection_workspaces()
