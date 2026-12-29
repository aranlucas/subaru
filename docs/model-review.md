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
- In [LED headlights](https://subaru.lucasarango.space/#vehicle/headlights), the cover and guide separate from the projector, turn signal and housing. Select a label or click a piece to inspect it. [Photos of the non-adaptive lamp](https://www.ebay.com/itm/194250387912) inform the stepped rear case, mounting webs, plug and wiring. The inboard tabs use the 733 mm span from the body drawing. Internal optics, wire routing and mounting depths are estimates.
- The split rear lights follow the [outer and liftgate lamp layout](https://subaru.oempartsonline.com/v/2020/subaru/forester/electrical--lighting-exterior). The outer lamps stay on the quarter panels and the inner lamps travel with the liftgate. In [Tail lights](https://subaru.lucasarango.space/#vehicle/tailLights), select **Outer lamp** or **Liftgate lamp** and rotate to inspect its back. [Inner](https://www.ebay.com/itm/144837837503) and [outer](https://www.ebay.com/itm/134331007973) part photos inform the [cases, sockets, reinforcing ribs and harnesses](../model/taillamps.py). The 1,411 mm distance between upper mounts comes from BS-41. The depth of each case and the location of each connector are estimates.
- The rear body sits 52 mm higher at the lamp mounts than in the original reconstruction. This is a fit to the side, rear and rear three-quarter photos. It tapers through the quarters and roof while preserving tire clearances and the specified overall height.
- [Motion definitions](../model/motion.py) supply Blender and Three.js with the same pivots. Windows travel on arcs inside their doors. In Blender, play frames 1–144 to see the controls open and return. The viewer computes support rod endpoints as panels move.
- The outdoor view uses [Shudu Lake by Alex Radosnov](https://polyhaven.com/a/shudu_lake) from Poly Haven, a prefiltered environment map and ACES filmic tone mapping. Studio lighting uses broad reflected light sources. The [Three.js car materials example](https://threejs.org/examples/webgl_materials_car.html) informed the paint and glass setup.

## Compare with the photographs

Open [the comparison viewer](https://subaru.lucasarango.space/#vehicle/compare/rear-angle) and choose one of five [Cars.com gallery](https://www.cars.com/research/subaru-forester-2020/) angles. Blender and Three.js read the same [camera presets](../src/vehicle/cameras.json) and preserve the full 1024 × 676 frame. In **Align**, cyan marks the model and red marks the photograph. **Trace** isolates edges in the live render and photo. Bright white marks coincident edges. Use **Overlay** for natural colors or **Split** to move the dividing line. Double-click to magnify, drag to pan and press Space to hide the controls.

[Camera tests](../tests/model.test.ts) check selected hub and emblem anchors within five pixels. [Geometry tests](../tests/dimensions.test.ts) cast rays through the exported lamp assemblies. The cover must be the first surface hit and the projector lens the second, including on the far side in the oblique view. The same tests check marker contact on both lamps, clearance between the red fingers and the reverse lens, the rear mount span, the direction of the connectors and where the exported rear badge appears in the photo frame.

For numerical comparison, save the five unscaled photographs in one folder and viewer captures in another. Select **Model** and hide controls before capturing at 1024 × 676. Name each set `front-angle.png`, `side.png`, `rear-angle.png`, `front.png` and `rear.png`. Use a Python environment with NumPy, SciPy and Pillow installed.

```sh
python model/compare.py --reference /path/to/photos --model /path/to/captures
```

The [comparison script](../model/compare.py) finds intensity crossings on local probes, then measures nearest visible contour distances in pixels. The rear window and both sections of the tail lamps have dedicated traces. It reports sampling coverage, the mean and the 95th percentile. Glare, occlusion and shadows can shift or hide a crossing. The sampled curves cover only part of the car. Differences remain in the bumper returns, lamp optics, glass reflections and cabin details. The photographs use different tires.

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
