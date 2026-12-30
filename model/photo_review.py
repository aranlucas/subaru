"""Make a private Blender inspection copy using a local comparison gallery."""
import json
from pathlib import Path
import sys

import bpy


def review(folder):
    base = Path(__file__).resolve().parent
    views = json.loads((base.parent / 'src/vehicle/cameras.json').read_text())
    scene = bpy.context.scene
    target = base / 'build/Forester-review.blend'
    if Path(bpy.data.filepath) != base / 'Forester.blend':
        raise ValueError('Open model/Forester.blend before preparing a review copy')
    for key, shot in views.items():
        camera = scene.objects['View / ' + shot['label']].data
        image = bpy.data.images.load(str(folder / (key + '.png')))
        if tuple(image.size) != (shot['width'], shot['height']):
            raise ValueError(f'{key} must have its original frame dimensions')
        image.pack()
        image.filepath = '//references/' + key + '.png'
        image.name = key
        ref = camera.background_images.new()
        ref.image = image
        ref.display_depth = 'FRONT'
        ref.frame_method = 'FIT'
        ref.alpha = .44
        camera.show_background_images = True
    # The normal modeling workspace shows the reference. The reflection
    # workspaces keep overlays off for inspecting bare surface curvature.
    scene.frame_set(145)
    for screen in bpy.data.workspaces['Layout'].screens:
        for area in screen.areas:
            if area.type != 'VIEW_3D':
                continue
            view = area.spaces.active
            view.region_3d.view_perspective = 'CAMERA'
            view.overlay.show_overlays = True
            view.overlay.show_extras = False
            view.overlay.show_relationship_lines = False
            view.overlay.show_cursor = False
            view.overlay.show_floor = False
            view.overlay.show_axis_x = view.overlay.show_axis_y = False
            view.overlay.show_text = False
    target.parent.mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True, copy=True,
                               relative_remap=False)


if __name__ == '__main__':
    review(Path(sys.argv[sys.argv.index('--') + 1]).resolve())
