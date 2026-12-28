"""Native inspection scene. Keep lights and keyframes out of the web asset."""
from math import radians, tan
import bpy
from mathutils import Vector, Quaternion
from motion import HINGES, SLIDERS, ATTACHED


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
            for frame, scale in [(1,0), (54,1), (92,1), (144,0)]:
                obj.rotation_quaternion = Quaternion((x,-z,y), radians(degrees)*scale)
                obj.keyframe_insert(data_path='rotation_quaternion', frame=frame)
        if obj.name in SLIDERS:
            home = obj.location.copy()
            for frame, scale in [(1,0), (32,1), (112,1), (144,0)]:
                obj.location = home + Vector(SLIDERS[obj.name][1]) * (.001*scale)
                obj.keyframe_insert(data_path='location', frame=frame)
    scene.frame_set(1)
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
    camera = bpy.data.cameras.new('Front three-quarter')
    camera.lens = camera.sensor_width * (1024/676) * .5 / tan(radians(13.382162)*.5)
    scene.camera = aim(camera, (-9.386766,-5.577097,1.476787), (-.123665,.198344,.690517))
    scene.camera.rotation_euler.rotate_axis('Z', -.0018292)
    for name, point, width, height, energy in [
            ('Softbox', (-3,-3,5), 5.4, 2.3, 460),
            ('Fill', (-2,3,3), 4, 3, 270),
            ('Shoulder', (4,-1,4), 4, .9, 365)]:
        light = bpy.data.lights.new(name, 'AREA')
        light.shape = 'RECTANGLE'
        light.size, light.size_y, light.energy = width, height, energy
        aim(light, point, (0,0,.7))
    rig.hide_viewport = True
    for area in bpy.context.screen.areas if bpy.context.screen else []:
        if area.type == 'VIEW_3D':
            view = area.spaces.active
            view.overlay.show_overlays = False
            view.shading.color_type = 'MATERIAL'
            view.region_3d.view_location = (0,0,.83)
            view.region_3d.view_distance = 6.7
            view.region_3d.view_rotation = scene.camera.rotation_euler.to_quaternion()
