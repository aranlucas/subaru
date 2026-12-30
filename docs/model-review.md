# Forester model review

## Which measurements are known?

The main dimensions come from the US [2020 Forester owner's manual, section 12-1, printed page 494](https://cdn.subarunet.com/stis/doc/ownerManual/MSA5M2002A_STIS-opt.pdf#page=498). Subaru's [2020 specifications, page 2](https://s3.amazonaws.com/subarumedia.iconicweb.com/mediasite/specs/2020_Forester_Specs_111819.pdf#page=2) give mirror width and tire fitment by trim.

| Dimension | Target in mm |
| --- | ---: |
| Length | 4,625 |
| Body width | 1,815 |
| Width over mirrors, Base or Premium | 2,054.86 |
| Height without roof rails (published, see below) | 1,715 |
| Height with roof rails | 1,730 |
| Wheelbase | 2,670 |
| Front track | 1,565 |
| Rear track | 1,570 |
| Unladen clearance | 220 |

Mirror width converts Subaru's rounded 80.9 inches to millimetres. The model uses a white Base exterior, wheel covers and Michelin CrossClimate2 tires. The 17-inch wheel and tire model are owner-specified. The 225/60R17 sidewall size and trim are assumptions.

[Dimension tests](../tests/dimensions.test.ts) decode the compressed GLB and compare its assembled geometry with eight of those targets using a 0.5 mm tolerance. They separate the optional roof rails, mirrors and front plate bracket, and locate the axles from tire carcass bounds. Clearance is measured on the chassis with wheel and brake groups excluded. The tolerance measures how accurately the export preserves the design targets. Production cars vary with tire pressure, load, trim and assembly.

The published 1,715 mm height is not reproduced as an overall height. In the model the bare roof crown sits at about 1,698 mm. The antenna fin follows the gallery photographs and reaches 1,736 mm, which the test checks in place of the published figure. The sources used here do not say whether Subaru measures to the fin.

## How the surfaces and moving parts were built

- The [SK body repair manual](https://jdmfsm.info/Auto/Japan/Subaru/Forester/SK%20Forester%20%282019-2024%29/) gives spans, offsets and diagonals in BS-31–34, BS-41, BS-43 and BS-45–46. [The dimension module](../model/dimensions.py) checks 26 distances during a build. The diagrams constrain tower, subframe, camera plate, light, hood and liftgate mounts. Absolute datum placement and some angles are inferred.
- The [SK panel fit diagrams](https://www.manualslib.com/manual/1509372/Subaru-Forester-2019.html?page=321) inform nominal seam widths. Painted surfaces, glass curvature, hinge travel and internal hardware are reconstructed. This is a visual reference. Use Subaru service information for actual repairs.
- The [hood and front fenders](../model/coachwork.py) share an edge that runs from the tip of the lamp to the cowl. A rolled hem and recessed gasket follow this curve. The inner stamping returns around the lamp housing, and the two hinge arms pass through slots in the black cowl cover. The pivot supports extend from the measured mounting feet. The grille has an inset return under the hood. The striker lifts out of a recess in the radiator support.
- [Front fascia](https://www.duraforce.com/products/for-2019-2020-2021-subaru-forester-front-bumper-cover-fascia-w-trailer-hole) and [rear cover](https://www.subieshop.com.au/products/genuine-subaru-forester-sk-19-21-factory-rear-back-bumper-bar-cover-silver-g1u) photos inform the panel boundaries. The assembled cover and inserts move together in the overview. Select a bumper to inspect the cover, inserts, absorber and beam separately. In that view, the front inserts pull out along their retaining posts before dropping. The animation assumes the catches have already been released.
- The [17 × 7 steel wheel](https://www.subaru.com/content/dam/subaru/downloads/pdf/brochures/2020/2020_Forester_Brochure.pdf#page=9) has a [pressed face with 16 oval openings](https://www.hubcaphaven.com/mm5/graphics/00000001/2019_subaru_forester_steel_wheels_rims.jpg). The [28811SJ000 cover](https://www.hubcaphaven.com/p/25442/h60547-subaru-forester-oem-hubcap-wheelcover-17-inch-inch-28811sj000.html) clips over it and has a separate valve opening. The five flat blades, stepped pocket borders, notched rim and vents are traced from the square-on photo on that page. Depths, folds and cap thickness are estimates.
- In [LED headlights](https://subaru.lucasarango.space/#vehicle/headlights), the cover and guide separate from the projector, turn signal and housing. Select a label or click a piece to inspect it. [Photos of the non-adaptive lamp](https://www.ebay.com/itm/194250387912) inform the stepped rear case, mounting webs, plug and wiring. The inboard tabs use the 733 mm span from the body drawing. Internal optics, wire routing and mounting depths are estimates.
- The split rear lights follow the [outer and liftgate lamp layout](https://subaru.oempartsonline.com/v/2020/subaru/forester/electrical--lighting-exterior). The outer lamps stay on the quarter panels and the inner lamps travel with the liftgate. In [Tail lights](https://subaru.lucasarango.space/#vehicle/tailLights), select **Outer lamp** or **Liftgate lamp** and rotate to inspect its back. [Inner](https://www.ebay.com/itm/144837837503) and [outer](https://www.ebay.com/itm/134331007973) part photos inform the [cases, sockets, reinforcing ribs and harnesses](../model/taillamps.py). The 1,411 mm distance between upper mounts comes from BS-41. The depth of each case and the location of each connector are estimates.
- The rear body sits 52 mm higher at the lamp mounts than in the original reconstruction. This is a fit to the side, rear and rear three-quarter photos. It tapers through the quarters and roof while preserving tire clearances and the roof height.
- On the raised liftgate, the rolled steel edge, recessed rain channel and stay mounting land follow the [Cars.com cargo photo](https://www.cars.com/research/subaru-forester-2020/) and [a side view of an open SK hatch](https://minkara.carview.co.jp/userid/524423/car/3726591/8315538/note.aspx). The latter shows a power gate. It helps with the shape of the opening. Channel depth, the hinge profile and the pivot location are estimates.
- This model uses the [manual liftgate arrangement](https://static.nhtsa.gov/odi/tsbs/2022/MC-10215402-0001.pdf#page=1). BS-41 gives a 1,131 mm span between the upper mounting holes and 1,342 mm diagonally to the opposite lamp mount. The struts use a [roughly 645 mm extended length](https://www.liftsupportsdepot.com/lift-supports-depot-pm4170w-o-lift-support-pm4170w-o-w/) and [22 mm tubes with 10 mm rods](https://a-premium.com/product/a-premium-2019-2023-subaru-forester-lift-support-apgs1222). These are replacement part dimensions. The ball centers and closed length are fitted to the model. [Blender](../model/studio.py) and [Three.js](../src/vehicle/linkages.ts) use the same mounting points and tube profile.
- The [cargo lining](../model/cargo.py) runs from the lamp pockets through the side panels to the floor and sill. The painted flange, weatherstrip, molded lamp covers and trim stay on the body. The rubber section narrows above the lamps. A light molded edge follows the inside of the seal across the roof. The hatch carries its inner lamps and strut sockets. The two wiring boots and struts follow both ends of the opening in Three.js. As the hatch opens, the [cabin materials](../src/vehicle/cabinMaterials.ts) brighten the parcel shade and the upper faces of the rear head restraints. This lighting approximation follows the angle of the hinge. The [cargo opening tests](../tests/dimensions.test.ts) use the widths and lift-over height from [Subaru’s dimensions](https://s3.amazonaws.com/subarumedia.iconicweb.com/mediasite/specs/2020_Forester_Specs_111819.pdf#page=2).
- The [seat cushions](../model/seating.py), [instrument panel](../model/cockpit.py), [roof lining](../model/headlining.py), [door trims](../model/door_card.py) and [console](../model/center_console.py) use the cloth interior in the gallery. The rear bench follows Subaru’s [60/40 split](https://www.subaru.com/content/dam/subaru/downloads/pdf/brochures/2020/2020_Forester_Brochure.pdf#page=10). The [backrest frames](https://www.subaruparts.com/v/2020/subaru/forester/body--rear-seat-components) move independently. The center head restraint travels with the larger section. The two cushions share the same rounded front profile and meet along the welt under the seatback split. The side belts attach to the pillars. The upholstery, switches, screen graphics, mounts and running clearances are estimates.
- As each backrest folds, [two Blender shape keys](../model/seat_contact.py) compress the softer upholstery near the hinge and then at the front roll. The exported glTF morph targets use the same hinge angle ranges in Three.js. The hinge positions, pressure profile, buckle travel and contact clearances are visual estimates. The tests sample the gap between the decoded surfaces during the fold and check that the other side remains at rest.
- The [engine cover](../model/intake_cover.py) has a formed edge, three rib banks and registration bosses over the intake manifold. It lifts separately in the parts view. The [engine compartment](../model/powertrain.py) and [cowl](https://www.subarupartsdeal.com/parts-list/2020-subaru-forester/outer_accessories/cowl_panel.html) include the hood lining, air guides, filter housing, duct and wiring. The formed inner fenders wrap around the measured tower mounts and turn up under the cowl. The air guides and fuse box lid are shaped to clear the hood, air filter lid and adjoining rail when opened in the viewer. Their curvature and the fastener positions on the plastic guides are estimates.
- The [parked front wipers](../model/wipers.py) follow the curved glass. Their 650 mm and 425 mm working lengths use the [2020 blade guide](https://yourwiper.com/wiper-sizes/subaru/forester/2020/). The spindle and saddle positions are estimated from the [wiper assembly diagram](https://www.subarupartsdeal.com/parts-list/2020-subaru-forester/body_electronics/wiper_windshilde.html) and engine-bay photograph.
- [Motion definitions](../model/motion.py) supply Blender and Three.js with the same pivots. Windows travel on arcs inside their doors. In Blender, play frames 1–144 to see the controls open and return. The viewer computes support rod endpoints as panels move.
- The outdoor view uses [Shudu Lake by Alex Radosnov](https://polyhaven.com/a/shudu_lake) from Poly Haven, a prefiltered environment map and ACES filmic tone mapping. Studio lighting uses broad reflected light sources. The [Three.js car materials example](https://threejs.org/examples/webgl_materials_car.html) informed the paint and glass setup.

## Compare with the photographs

Open [the comparison viewer](https://subaru.lucasarango.space/#vehicle/compare/dashboard) and choose from 17 angles in the [Cars.com gallery](https://www.cars.com/research/subaru-forester-2020/). There are eight exterior views, eight interior views including the cargo area, and one engine view. The viewer loads each photograph separately from the [source list](../src/vehicle/reference.ts). The model uses actual geometry for all angles.

Blender and Three.js share [camera presets](../src/vehicle/cameras.json) and [shot settings](../src/vehicle/studioPoses.json). Each shot preserves the original 1024 × 676 frame. The dashboard and front-seat cameras each have a fitted principal point, the pixel where the optical axis hits the picture. Three.js uses an off-center projection and Blender uses the same shift measured in sensor widths. The mirror, steering hub, console and window edges constrain these estimates. In Blender, select the timeline markers at frames 145–161 and switch to camera view. The poses open the appropriate door, hood, liftgate or console. Some close-ups move a seat on its runners, recline the driver's seat, clip the near door frame or hide a front seatback to clear the lens. Leaving comparison restores the complete cabin.

Wheel orientation comes from the five openings in the covers and the valve stems. Each wheel, hub, rotor and set of studs rotates together. The caliper stays with the upright. Only the front three-quarter photo uses steering. The [SK alignment table](https://www.manualslib.com/manual/1509372/Subaru-Forester-2019.html?page=325) lists full-lock angles. The photo shows a partial turn, so [the viewer](../src/vehicle/mechanics.ts) estimates the outer angle with Ackermann geometry. Its vertical pivot is an approximation. Returning to orbit restores the straight wheels.

Use the same angle in both layers to inspect the [steering wheel](https://subaru.lucasarango.space/#vehicle/compare/driver), [rear bench](https://subaru.lucasarango.space/#vehicle/compare/rear-seats), [open hatch](https://subaru.lucasarango.space/#vehicle/compare/cargo) or [engine bay](https://subaru.lucasarango.space/#vehicle/compare/engine-bay). In **Align**, cyan marks the model and red marks the photograph. **Trace** isolates edges in the live render and photo. Bright white marks coincident edges. Use **Overlay** for natural colors or **Split** to move the dividing line. Double-click to magnify, drag to pan and press Space to hide the controls.

[Camera tests](../tests/model.test.ts) check selected hub and emblem anchors within five pixels. [Geometry tests](../tests/dimensions.test.ts) cast rays from the cameras to visible controls, seat fabric, cargo trim, service points and lamps. The cabin checks apply the same door angles, lens clipping and seat positions as the viewer. Side views through both rear door openings check that the headliner and luggage panels stay behind the painted door jambs. With the liftgate up, 42 more sightlines check the painted channels above both taillights for exposed trim and flanges. Another 30 cross the channels, seals and upper trim. Across the loading sill, 62 sightlines check that the painted recess covers the bumper flange. The tests compare the recessed surface with the closed gate at five heights on each side and verify that the raised lid clears the roof, antenna and rails. During a Blender rebuild, a mesh collision check moves the entire liftgate, wiper and inner lights past the fixed roof, hinge hardware, stay mounts, outer lamps, pocket trim and upper bumper. It samples every degree from 0° through 95° with four extra positions near closure. The lower compressible seal is outside this test. At full lift the closest sampled point on the painted roof is about 9.5 mm from the gate. The antenna and optional rails have about 96 mm and 55 mm of clearance respectively. These are distances in the exported model. Subaru does not specify them in the dimensional drawings used here.

The bumper check crosses the narrow strip of paint between the far insert and the apron at five heights. The open-hatch checks look down each rain channel and across the inner wall of the lamp case. From both angles, the black housing must hide the painted flange. Both checks use the decoded model. The hood checks measure clearance from the air guides, intake, fasteners and engine cover to the insulating pad. They also check the direction of the painted surfaces at both lamp tips, the slope of the hood shoulder and the position of the seam in both front three-quarter views. For the headlights, each ray passes through the exported assembly. The cover must be the first surface hit and the projector lens the second, including on the far side in the oblique view. The same tests check marker contact on both lamps, clearance between the red fingers and the reverse lens, the rear mount span, the direction of the connectors and where the exported rear badge appears in the photo frame.

The [Blender hood test](../model/check_hood.py) checks the complete moving mesh against 18 fixed parts with the service lids closed. It samples 317 positions through 61° of travel, every 0.025° for the first 2° and every 0.25° thereafter. It found no intersections at these positions. The test includes both light assemblies, the grille, radiator support, cowl, front glass and wipers. Run it on a finished scene from the project root.

```sh
blender --background model/Forester.blend --python-exit-code 1 --python model/check_hood.py
```

For numerical comparison, save the unscaled photographs in one folder and viewer captures in another. Select **Model** and hide controls before capturing at 1024 × 676. Each PNG filename is the view ID from the end of the comparison URL. Use a Python environment with NumPy, SciPy and Pillow installed.

- The exterior check reads `front-angle.png`, `side.png`, `rear-angle.png`, `front.png`, `front-passenger.png`, `passenger.png` and `rear.png`.
- The interior check reads `cargo.png`, `dashboard.png`, `driver.png`, `center-stack.png`, `front-seats.png`, `passenger-dash.png`, `rear-seats.png`, `armrest.png` and `engine-bay.png`.

```sh
python model/compare.py --reference /path/to/photos --model /path/to/captures
python model/compare.py --interior --reference /path/to/photos --model /path/to/captures
```

The [comparison script](../model/compare.py) finds intensity crossings on local probes, then measures nearest visible contour distances in pixels. Traces include the rear window, both sections of each tail lamp, the steering wheel rim, radio, mirror, seat cushions, A-pillars, window sills, armrest insert, hatch seals, cargo lip and engine cover. Window probes start in the bright glass and stop at the first trim edge. This avoids mistaking a reflection or painted door lip for the window boundary. It reports sampling coverage, the mean and the 95th percentile. Glare, occlusion and shadows can shift or hide a crossing. The sampled curves cover only part of the car. Differences remain in the bumper returns, lamp optics, glass reflections, upper windshield corners and cabin details. The photographs use different tires.

### Hood and bumper seams at 1024 × 676

The script samples the center of each dark joint in the photo and the render. Each probe crosses the line at a right angle and requires brighter paint on both sides. This distinguishes a panel gap from a single edge on a lens or tire. The hood probes follow the fender from the lamp toward the windshield. The lower probes follow the painted joint between the lamp and the wheel arch.

| Camera | Hood samples | Hood mean / 95th percentile in px | Bumper samples | Bumper mean / 95th percentile in px |
| --- | ---: | ---: | ---: | ---: |
| [Driver three-quarter](https://subaru.lucasarango.space/#vehicle/compare/front-angle) | 72/72 | 0.27 / 0.65 | 48/48 | 0.84 / 1.31 |
| [Driver side](https://subaru.lucasarango.space/#vehicle/compare/side) | 80/80 | 0.78 / 1.63 | 26/26 | 1.19 / 2.02 |
| [Passenger three-quarter](https://subaru.lucasarango.space/#vehicle/compare/front-passenger) | 69/69 | 0.67 / 1.05 | 41/41 | 0.60 / 1.74 |
| [Passenger side](https://subaru.lucasarango.space/#vehicle/compare/passenger) | 80/80 | 0.14 / 0.37 | 34/34 | 0.72 / 1.93 |

Across the four views, the mean distance is 0.46 px for the 301 hood samples and 0.81 px for the 149 bumper samples. These distances describe the visible edges in those photographs. They do not establish a physical tolerance for a real vehicle.

### Exterior measurements at 1024 × 676

In the [front three-quarter photo](https://subaru.lucasarango.space/#vehicle/compare/front-angle), the far bumper insert is on the left of the frame. The strip of paint between this insert and the lower apron and the silhouette of the turned tire make separate edges. The [rear view](https://subaru.lucasarango.space/#vehicle/compare/rear) shows the closed hatch. Use the cargo view to examine the opening.

| Camera | Sampled edge | Samples used | Mean in pixels | 95th percentile in pixels |
| --- | --- | ---: | ---: | ---: |
| Front three-quarter | Far insert | 60/60 | 0.70 | 1.26 |
| Front three-quarter | Far apron | 52/52 | 0.37 | 1.19 |
| Front three-quarter | Outer corner | 138/138 | 0.67 | 1.44 |
| Front three-quarter | Turned tire | 44/44 | 0.94 | 1.68 |
| Front three-quarter | Near insert | 241/241 | 1.55 | 4.50 |
| Front three-quarter | Headlight | 202/241 | 1.28 | 4.83 |
| Front three-quarter | Windshield | 209/241 | 1.79 | 5.14 |
| Rear | Glass | 230/241 | 0.89 | 1.98 |
| Rear | Combination light | 233/241 | 1.43 | 3.99 |
| Rear | Bumper step | 241/241 | 0.66 | 1.01 |

### Interior measurements at 1024 × 676

The following distances are from **Model** captures in Chrome. The mean describes the sampled line in each row. The 95th percentile shows how far the fit varies along that line. These figures apply to the named edges only. The passenger view has the widest spread, especially toward the outer end of the windshield.

| Camera | Sampled edge | Mean in pixels | 95th percentile in pixels |
| --- | --- | ---: | ---: |
| Dashboard | Left windshield pillar | 1.08 | 2.31 |
| Dashboard | Right windshield pillar | 0.48 | 1.11 |
| Dashboard | Rearview mirror | 0.76 | 1.20 |
| Dashboard | Driver’s seat cushion | 1.00 | 2.53 |
| Dashboard | Passenger’s seat cushion | 1.60 | 3.78 |
| Driver | Steering wheel rim | 0.98 | 1.92 |
| Center stack | Radio display | 1.90 | 2.03 |
| Front seats | Side window sill | 2.58 | 4.69 |
| Passenger | Windshield base | 4.60 | 9.75 |
| Rear seats | Side window sill | 0.39 | 0.83 |
| Armrest | Lid insert | 2.26 | 4.19 |
| Cargo | Left upper seal | 0.33 | 1.33 |
| Cargo | Right upper seal | 0.41 | 0.73 |
| Cargo | Loading lip | 0.18 | 0.50 |

## Inspect highlights and photo alignment in Blender

Open [Forester.blend](../model/Forester.blend). The **Stripes H** and **Stripes V** workspaces use Blender’s [reflection MatCaps](https://docs.blender.org/manual/en/5.2/editors/3dview/display/shading.html). Orbit the view and follow a stripe from the roof across the liftgate shoulder. A sudden kink inside a continuous panel helps locate a tangent or shading problem. The stripes only affect the viewport.

For the same angle overlay in Blender, save all 17 comparison photographs as PNG files named by view ID. Use the same unscaled 1024 × 676 images as the numerical comparison. Run the [review script](../model/photo_review.py) from the project root.

```sh
blender --background model/Forester.blend --python-exit-code 1 --python model/photo_review.py -- /path/to/photos
```

Open `model/build/Forester-review.blend` and select **Layout**. Frames 145–161 switch between the registered cameras. The [camera background](https://docs.blender.org/manual/en/5.3/render/cameras.html) is drawn over the mesh at 44% opacity. Adjust **Opacity** or toggle **Background Images** in Camera Properties. The script packs the photos into this local copy. They stay out of the source scene and the published GLB.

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
