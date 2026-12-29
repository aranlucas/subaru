# Forester model review

## Which measurements are known?

The main dimensions come from the US [2020 Forester owner's manual, section 12-1, printed page 494](https://cdn.subarunet.com/stis/doc/ownerManual/MSA5M2002A_STIS-opt.pdf#page=498). Subaru's [2020 specifications, page 2](https://s3.amazonaws.com/subarumedia.iconicweb.com/mediasite/specs/2020_Forester_Specs_111819.pdf#page=2) give mirror width and tire fitment by trim.

| Dimension | Target in mm |
| --- | ---: |
| Length | 4,625 |
| Body width | 1,815 |
| Width over mirrors, Base or Premium | 2,054.86 |
| Height without roof rails | 1,715 |
| Height with roof rails | 1,730 |
| Wheelbase | 2,670 |
| Front track | 1,565 |
| Rear track | 1,570 |
| Unladen clearance | 220 |

Mirror width converts Subaru's rounded 80.9 inches to millimetres. The model uses a white Base exterior, wheel covers and Michelin CrossClimate2 tires. The 17-inch wheel and tire model are owner-specified. The 225/60R17 sidewall size and trim are assumptions.

[Dimension tests](../tests/dimensions.test.ts) decode the compressed GLB and compare its assembled geometry with those nine targets using a 0.5 mm tolerance. They separate the optional roof rails, mirrors and front plate bracket, and locate the axles from tire carcass bounds. Clearance is measured on the chassis with wheel and brake groups excluded. The tolerance measures how accurately the export preserves the design targets. Production cars vary with tire pressure, load, trim and assembly.

## How the surfaces and moving parts were built

- The [SK body repair manual](https://jdmfsm.info/Auto/Japan/Subaru/Forester/SK%20Forester%20%282019-2024%29/) gives spans, offsets and diagonals in BS-31–34, BS-41, BS-43 and BS-45–46. [The dimension module](../model/dimensions.py) checks 26 distances during a build. The diagrams constrain tower, subframe, camera plate, light, hood and liftgate mounts. Absolute datum placement and some angles are inferred.
- The [SK panel fit diagrams](https://www.manualslib.com/manual/1509372/Subaru-Forester-2019.html?page=321) inform nominal seam widths. Painted surfaces, glass curvature, hinge travel and internal hardware are reconstructed. This is a visual reference. Use Subaru service information for actual repairs.
- [Front fascia](https://www.duraforce.com/products/for-2019-2020-2021-subaru-forester-front-bumper-cover-fascia-w-trailer-hole) and [rear cover](https://www.subieshop.com.au/products/genuine-subaru-forester-sk-19-21-factory-rear-back-bumper-bar-cover-silver-g1u) photos inform the panel boundaries. The assembled cover and inserts move together in the overview. Select a bumper to inspect the cover, inserts, absorber and beam separately.
- [Motion definitions](../model/motion.py) supply Blender and Three.js with the same pivots. Windows travel on arcs inside their doors. In Blender, play frames 1–144 to see the controls open and return. The viewer computes support rod endpoints as panels move.
- The outdoor view uses [Shudu Lake by Alex Radosnov](https://polyhaven.com/a/shudu_lake) from Poly Haven, a prefiltered environment map and ACES filmic tone mapping. Studio lighting uses broad reflected light sources. The [Three.js car materials example](https://threejs.org/examples/webgl_materials_car.html) informed the paint and glass setup.

## Compare with the photographs

Open [the comparison viewer](https://subaru.lucasarango.space/#vehicle/compare/rear-angle) and choose one of five [Cars.com gallery](https://www.cars.com/research/subaru-forester-2020/) angles. The [camera presets](../src/vehicle/reference.ts) preserve the full 1024 × 676 frame. In **Align**, cyan marks the model and red marks the photograph. Use **Overlay** for natural colors or **Split** to move the dividing line. Double-click to magnify, drag to pan and press Space to hide the controls.

[Camera tests](../tests/model.test.ts) check selected hub and emblem anchors within five pixels. They do not measure every outline. Local differences remain in the bumper and wheel opening contours, lamp optics, glass reflections and interior details. The photographs use different tires.

## Rebuild the 3D model

The source uses millimetres from the front bumper, with X toward the rear, Y toward the passenger side and Z up. Blender stores the centred vehicle in metres. The glTF export converts to Y up.

Run from the project root with Blender 5.3 and the project dependencies installed. The optional contact shading pass uses a separate Python environment.

```sh
python3 -m venv model/build/venv
model/build/venv/bin/python -m pip install numpy embreex
export FORESTER_PYTHON="$PWD/model/build/venv/bin/python"
blender --background --factory-startup --python-exit-code 1 --python model/build.py
pnpm run model
pnpm test
```

Omit the first three commands to skip the bake. Blender's MCP bridge can also run the build script in an isolated Blender process. The script rebuilds the scene from scratch and overwrites `model/Forester.blend`. Save hand edits separately before regenerating. The optimizer validates the source and writes the Meshopt-compressed `public/model/forester.glb`.
