"""Run with Blender 5.3 using --background --factory-startup --python model/build.py."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import bpy
from geometry import sections
import dimensions
from coachwork import body, cabin
from cargo import check_swing
from lamps import grille, headlamps, chin, tail
from rolling import wheels
from powertrain import bay, block_and_heads, accessories, air_intake, electrical, cooling, driveline
from bake import bake
from seat_contact import shape_keys
from impact import reinforcements

out = ROOT / 'build'
out.mkdir(exist_ok=True)
dimensions.validate()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'
steps = [body, cabin, grille, headlamps, chin, tail, reinforcements, wheels, bay, block_and_heads, accessories, air_intake, electrical, cooling, driveline]
for step in steps:
    print('Building',step.__name__,flush=True)
    step()
check_swing()
for chunk in sections.values():
    chunk.make()
print(len(sections),'sections')
bpy.context.view_layer.update()
bake(out)
shape_keys()
bpy.context.preferences.filepaths.save_version=0
bpy.ops.export_scene.gltf(filepath=str(out/'forester.glb'), export_format='GLB',
                         export_animations=False,export_extras=True,export_yup=True,
                         export_cameras=False,export_materials='EXPORT',
                         export_vertex_color='NAME',export_vertex_color_name='Shade')
from studio import prepare
prepare()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Forester.blend'),compress=True)
