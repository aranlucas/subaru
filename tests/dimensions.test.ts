import { test } from 'node:test'
import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
import { NodeIO, getBounds } from '@gltf-transform/core'
import { Assembly, comparisonPose, inPhoto, photoNear, projectLens, seatPosition } from '../src/vehicle/mechanics'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import {
  Box3,
  BufferAttribute,
  BufferGeometry,
  DoubleSide,
  Matrix4,
  Mesh,
  MeshBasicMaterial,
  Object3D,
  PerspectiveCamera,
  Raycaster,
  Triangle,
  Vector2,
  Vector3,
} from 'three'
import { references, type Reference } from '../src/vehicle/reference'
import { frontLamps, gateLens, tailLens } from '../src/vehicle/callouts'

const asset = (async () => {
  await MeshoptDecoder.ready
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
  return io.read(fileURLToPath(new URL('../public/model/forester.glb', import.meta.url)))
})()

// Measure the shipped vertices after mesh compression, in millimetres.
// Subaru owner's manual, section 12-1 (p. 494). Mirrors and the removable
// front registration bracket are measured separately from painted width and length.
test('assembled body, chassis, stock tire centres and both roof configurations', async () => {
  const doc = await asset
  const closed = new Box3(),
    rails = new Box3(),
    body = new Box3(),
    chassis = new Box3()
  const tires = new Map<string, Vector3>()
  for (const node of doc.getRoot().listNodes()) {
    if (!node.getMesh()) continue
    const name = node.getName()
    const { min, max } = getBounds(node)
    const box = new Box3(new Vector3(...min).multiplyScalar(1000), new Vector3(...max).multiplyScalar(1000))
    if (name === 'Front plate bracket' || name.startsWith('Rim ')) continue
    if (name.startsWith('Roof rail ')) {
      rails.union(box)
      continue
    }
    closed.union(box)
    if (!name.startsWith('Front door ')) body.union(box)
    else {
      // The mirror is integral to the door mesh. Include the full lower
      // shell when checking width, stopping below its mirror stalk.
      const matrix = new Matrix4().fromArray(node.getWorldMatrix())
      const point = new Vector3()
      const xyz: [number, number, number] = [0, 0, 0]
      for (const primitive of node.getMesh()!.listPrimitives()) {
        const position = primitive.getAttribute('POSITION')!
        for (let i = 0; i < position.getCount(); i++) {
          position.getElement(i, xyz)
          point.fromArray(xyz).applyMatrix4(matrix).multiplyScalar(1000)
          if (point.y < 1030) body.expandByPoint(point)
        }
      }
    }
    if (!/^(wheels|brakes)$/.test(String(node.getExtras().system))) chassis.union(box)
    if (name.startsWith('Tire ')) {
      // Ignore raised lettering on the outer sidewall when locating the centre plane.
      const carcass = node
        .getMesh()!
        .listPrimitives()
        .find((p) => p.getMaterial()?.getName() === 'Tire')!
      const position = carcass.getAttribute('POSITION')!
      const matrix = new Matrix4().fromArray(node.getWorldMatrix())
      const point = new Vector3(),
        bounds = new Box3()
      const xyz: [number, number, number] = [0, 0, 0]
      for (let i = 0; i < position.getCount(); i++) {
        position.getElement(i, xyz)
        bounds.expandByPoint(point.fromArray(xyz).applyMatrix4(matrix))
      }
      tires.set(name.slice(-2), bounds.getCenter(new Vector3()).multiplyScalar(1000))
    }
  }
  const size = closed.getSize(new Vector3())
  const distances: Record<string, [number, number]> = {
    length: [size.x, 4625],
    width: [body.getSize(new Vector3()).z, 1815],
    mirrors: [size.z, 2054.86],
    // The published 1,715 mm sits between the bare roof and the fin that the
    // gallery photographs show, so the fin is held to its photo-fitted height.
    antenna: [closed.max.y, 1736],
    rails: [rails.max.y, 1730],
    clearance: [chassis.min.y, 220],
    wheelbase: [tires.get('RL')!.x - tires.get('FL')!.x, 2670],
    frontTrack: [tires.get('FL')!.z - tires.get('FR')!.z, 1565],
    rearTrack: [tires.get('RL')!.z - tires.get('RR')!.z, 1570],
  }
  const errors = Object.entries(distances).filter(
    ([, [value, expected]]) => !Number.isFinite(value) || Math.abs(value - expected) > 0.5,
  )
  assert.deepEqual(errors, [], JSON.stringify(distances))
})
test('four curved panes travel within the door cavity when lowered', async () => {
  const doc = await asset
  const panes = doc
    .getRoot()
    .listNodes()
    .filter((n) => /^(Front|Rear) window [LR]$/.test(n.getName()))
  assert.equal(panes.length, 4)
  for (const pane of panes) {
    const object = new Object3D()
    object.userData = pane.getExtras()
    const glass = new Assembly(object)
    const world = new Matrix4().fromArray(pane.getWorldMatrix())
    const points: Vector3[] = []
    const xyz: [number, number, number] = [0, 0, 0]
    for (const primitive of pane.getMesh()!.listPrimitives()) {
      const position = primitive.getAttribute('POSITION')!
      for (let i = 0; i < position.getCount(); i++) {
        position.getElement(i, xyz)
        points.push(new Vector3(...xyz).applyMatrix4(world))
      }
    }
    const front = pane.getName().startsWith('Front')
    const v = new Vector3()
    let top = Infinity
    // Sample both ends and interior positions. A straight drop pushed the
    // bottom edge out through the shoulder as the top tilted into the cabin.
    for (let frame = 0; frame <= 20; frame++) {
      glass.articulation(frame / 20)
      let highest = -Infinity
      for (const p of points) {
        v.copy(p).applyMatrix4(glass.rotation)
        highest = Math.max(highest, v.y)
        if (v.y < 1.06) assert(Math.abs(v.z) < 0.845, pane.getName())
      }
      assert(highest < top)
      top = highest
    }
    assert(top < (front ? 1.16 : 1.34))
    assert(points.every((p) => Math.abs(v.copy(p).applyMatrix4(glass.rotation).z) > 0.7))
  }
})
async function positionsFor(part: string, material: string) {
  const node = (await asset)
    .getRoot()
    .listNodes()
    .find((n) => n.getName() === part)
  const primitive = node
    ?.getMesh()
    ?.listPrimitives()
    .find((p) => p.getMaterial()?.getName() === material)
  assert(node && primitive, part + ' needs ' + material)
  const world = new Matrix4().fromArray(node.getWorldMatrix())
  const buffer = primitive.getAttribute('POSITION')!
  const xyz: [number, number, number] = [0, 0, 0]
  const points = Array.from({ length: buffer.getCount() }, (_, i) => {
    buffer.getElement(i, xyz)
    return new Vector3(...xyz).applyMatrix4(world).multiplyScalar(1000)
  })
  return { points, indices: primitive.getIndices() }
}

test('rear light plugs face inwards and the outer lamps land on the body mounting span', async () => {
  // SK repair diagram BS-41. Use the steel bosses, not the optical centres.
  const bolts: Vector3[] = []
  for (const hand of ['L', 'R']) {
    const sign = hand === 'L' ? 1 : -1
    const outer = 'Tail light ' + hand
    const gate = 'Gate light ' + hand
    const envelope = async (assembly: string, material: string) =>
      new Box3().setFromPoints((await positionsFor(assembly, material)).points)
    const bolt = (await envelope(outer, 'Steel')).getCenter(new Vector3())
    bolts.push(bolt)
    const outerPlug = (await envelope(outer, 'Brass')).getCenter(new Vector3())
    const gatePlug = (await envelope(gate, 'Brass')).getCenter(new Vector3())
    const chamber = (await envelope(outer, 'Prism')).getCenter(new Vector3())
    const reverse = (await envelope(gate, 'Prism')).getCenter(new Vector3())
    assert(sign * (chamber.z - outerPlug.z) > 35)
    assert(reverse.x - gatePlug.x > 35)
    assert(sign * (chamber.z - reverse.z) > 105)
    assert(Math.abs(chamber.y - reverse.y) < 16)
    assert(Math.abs(bolt.y - 1134.73) < 0.5)
  }
  assert(Math.abs(bolts[0].distanceTo(bolts[1]) - 1411) < 0.5)
  // BS-41 points 59 and 60. Measure the upper mounting holes, which
  // are inboard of the ball joints supporting the moving struts.
  const inserts = (await positionsFor('Rear gate frame', 'Brushed')).points
  const mounts = [-1, 1].map((side) => new Box3()
    .setFromPoints(inserts.filter((point) => point.y > 1510 && side * point.z > 500))
    .getCenter(new Vector3()))
  assert(Math.abs(mounts[0].distanceTo(mounts[1]) - 1131) < 0.5)
  for (const [i, point] of mounts.entries()) {
    assert(Math.abs(point.distanceTo(bolts[i]) - 1342) < 0.5)
  }
})

test('the red flutes stay above the clear reversing lenses', async () => {
  // Follow the actual incline of the bottom light guide from the inner
  // corner to the split. Allow the width of the seam under the guide.
  const foot = (points: Vector3[], span: number) =>
    Math.min(...points.filter((p) => Math.abs(Math.abs(p.z) - span) < 5).map((p) => p.y))
  for (const hand of ['L', 'R']) {
    const lamp = 'Gate light ' + hand
    const guide = await positionsFor(lamp, 'Stop')
    const flutes = await positionsFor(lamp, 'Ruby')
    for (let span = 635; span <= 750; span += 8) {
      const protrusion = foot(guide.points, span) - foot(flutes.points, span)
      assert(Number.isFinite(protrusion) && protrusion < 3, lamp + ' red insert protrudes at ' + span + ' mm')
    }
  }
})

test('lamp markers touch the correct optical piece on both sides', async () => {
  const optics = new Map([
    ['Projector', 'Lamp lens'],
    ['Headlight cover', 'Cover lens'],
    ['Reflector', 'Prism'],
    ['Light guide', 'DRL'],
    ['LED headlight', 'Liner'],
  ])
  const triangle = new Triangle()
  const closest = new Vector3()
  for (const hand of ['L', 'R']) {
    for (const [name, anchor] of [
      ['Gate light', gateLens],
      ['Tail light', tailLens],
      ...frontLamps.map(([name, , anchor]) => [name, anchor] as const),
    ] as const) {
      const part = name + ' ' + hand
      const target = new Vector3(...anchor).multiplyScalar(1000)
      if (hand === 'R') target.z *= -1
      const { points, indices } = await positionsFor(part, optics.get(name) ?? 'Red lens')
      assert(indices)
      let distance = Infinity
      for (let i = 0; i < indices.getCount(); i += 3) {
        triangle.set(
          points[indices.getScalar(i)],
          points[indices.getScalar(i + 1)],
          points[indices.getScalar(i + 2)],
        )
        distance = Math.min(distance, triangle.closestPointToPoint(target, closest).distanceTo(target))
      }
      assert(distance < 1, part + ' marker misses its surface by ' + distance + ' mm')
    }
  }
})

test('registered rear emblem follows the exported liftgate', async () => {
  const { points } = await positionsFor('Liftgate', 'Blue')
  const at = new Box3().setFromPoints(points).getCenter(new Vector3()).multiplyScalar(0.001)
  for (const [id, x, y] of [
    ['rear', 510, 248],
    ['rear-angle', 196, 258],
  ] as const) {
    const view = references.find((v) => v.id === id)!
    const camera = new PerspectiveCamera(view.fov, view.width / view.height)
    camera.position.fromArray(view.eye)
    camera.lookAt(new Vector3().fromArray(view.target))
    camera.rotateZ(view.roll)
    camera.updateMatrixWorld()
    const p = at.clone().project(camera)
    assert(
      Math.hypot(((1 + p.x) * view.width) / 2 - x, ((1 - p.y) * view.height) / 2 - y) < 5,
      id + ' misses the blue oval',
    )
  }
})

async function surfacesFor(include: RegExp) {
  const shells: Mesh[] = []
  const material = new MeshBasicMaterial({ side: DoubleSide })
  for (const node of (await asset).getRoot().listNodes()) {
    const name = node.getName()
    if (!include.test(name)) continue
    for (const primitive of node.getMesh()?.listPrimitives() ?? []) {
      const geometry = new BufferGeometry()
      function vertices(source: Pick<typeof primitive, 'getAttribute'>) {
        const p = source.getAttribute('POSITION')!
        const positions = new Float32Array(3 * p.getCount())
        const xyz = [0, 0, 0]
        for (let i = 0; i < p.getCount(); i++) positions.set(p.getElement(i, xyz), i * 3)
        return new BufferAttribute(positions, 3)
      }
      geometry.setAttribute('position', vertices(primitive))
      if (primitive.listTargets().length) {
        geometry.morphAttributes.position = primitive.listTargets().map(vertices)
        geometry.morphTargetsRelative = true
      }
      geometry.setIndex(new BufferAttribute(new Uint32Array(primitive.getIndices()!.getArray()!), 1))
      const mesh = new Mesh(geometry, material)
      mesh.matrixWorld.fromArray(node.getWorldMatrix())
      mesh.userData = node.getExtras()
      mesh.name = name + ' / ' + primitive.getMaterial()?.getName()
      shells.push(mesh)
    }
  }
  return shells
}

test('the rear bench meets at the split and compresses under each folding section', async () => {
  const meshes = await surfacesFor(/^(Left bench cushion|Right bench cushion|Rear seatback [LR])$/)
  const base = meshes.filter(m => m.name.includes('bench cushion'))
  const backs = meshes.filter(m => m.name.includes('seatback'))
  const assemblies = meshes.map(mesh => {
    mesh.matrix.copy(mesh.matrixWorld)
    mesh.matrixAutoUpdate = false
    const expected = /^(Left bench cushion|Rear seatback L)/.test(mesh.name) ? 'seatL' : 'seatR'
    assert.equal(mesh.userData.pressWith, expected)
    assert.equal(mesh.morphTargetInfluences?.length, 2, mesh.name)
    return new Assembly(mesh)
  })
  const ray = new Raycaster(new Vector3(), new Vector3(0, -1, 0))
  // Transverse sections across the seam in the uncompressed bench.
  for (const x of [2912, 2952, 3075]) {
    let previous = 0
    for (let y = -280; y <= 280; y += 4) {
      ray.ray.origin.set((x - 2312.5) / 1000, 1.64, y / 1000)
      const hit = ray.intersectObjects(base, false)[0]
      assert(hit, 'gap in the upholstery at ' + x + ', ' + y)
      assert(!previous || Math.abs(previous - hit.point.y) < .006, 'step across the bench')
      previous = hit.point.y
    }
  }
  for (const hand of ['seatL', 'seatR']) {
    for (const progress of [0, .16, .32, .46, .58, .68, .76, .83, .88, .925, .96, .98, 1, 0]) {
      for (const part of assemblies) {
        const fraction = part.data.pressWith === hand ? progress : 0
        part.press(fraction)
        part.articulation(fraction)
        part.position()
        part.object.updateMatrixWorld(true)
        if (fraction === 0 || fraction === 1) {
          assert.deepEqual((part.object as Mesh).morphTargetInfluences, [fraction, fraction])
        }
      }
      // Top of cushion to bottom of backrest. The center pad belongs
      // to the wider passenger-side section. Sample both at the hinge.
      let checked = 0
      for (const x of [2886, 2940, 3060, 3120, 3196, 3220, 3250, 3260, 3290]) {
        const stations = hand === 'seatL' ? [172, 211, 392, 581] : [74, 0, -146, -211, -392, -581]
        for (const y of stations) {
          ray.ray.origin.set((x - 2312.5) / 1000, 1.64, y / 1000)
          const lower = ray.intersectObjects(base, false)[0]
          const upper = ray.intersectObjects(backs, false).at(-1)
          if (!upper) continue
          const gap = upper.point.y - lower.point.y
          assert(gap > -.001, hand + ' intersects at ' + [progress, x, y, gap * 1000].join(', '))
          if (progress === 1 && x === 3060) assert(gap < .022, 'floating folded backrest')
          checked++
        }
      }
      assert(checked >= (progress === 1 ? 35 : 4), hand + ' contact surface missing')
    }
  }
})

test('the closed hood lining clears the air guides, intake, fasteners and engine cover', async () => {
  const parts = await surfacesFor(/^(Bonnet|Air inlet and duct|Engine cover|Engine cradle)$/)
  const pad = parts.find((mesh) => mesh.name === 'Bonnet / Hood blanket')!
  const down = new Raycaster(new Vector3(), new Vector3(0, -1, 0))
  const p = new Vector3()
  for (const name of ['Air inlet and duct', 'Engine cover', 'Engine cradle']) {
    let checked = 0
    let gap = Infinity
    // A vertical line needs to be cast only once per local column.
    // Keep the highest vertex so a low bolt head cannot mask a taller one.
    const columns = new Map<string, Vector3>()
    for (const part of parts.filter((mesh) => mesh.userData.component === name)) {
      const points = part.geometry.getAttribute('position')
      for (let i = 0; i < points.count; i++) {
        p.fromBufferAttribute(points, i).applyMatrix4(part.matrixWorld)
        if (p.y < .94) continue
        const key = p.x + ',' + p.z
        const high = columns.get(key)
        if (!high || high.y < p.y) columns.set(key, p.clone())
      }
    }
    for (const top of columns.values()) {
      down.ray.origin.set(top.x, 1.5, top.z)
      const hit = down.intersectObject(pad, false).at(-1)
      if (!hit) continue // the insulation stops short of the outer rim
      gap = Math.min(gap, hit.point.y - top.y)
      checked++
    }
    assert(checked > 100, name + ' did not pass under the hood lining')
    assert(gap > .001, name + ' has ' + (1000 * gap).toFixed(2) + ' mm to the hood lining')
  }
})

// Pose the same decoded primitives as the live viewer. Ray tests see
// both the intended landmark and any nearer parts obscuring the lens.
function registeredSurfaces(shells: Mesh[], view: Reference) {
  const { open } = comparisonPose(view)
  const rotation = new Map<string, Matrix4>()
  for (const shell of shells) {
    const { motion } = shell.userData
    if (motion && open.includes(motion) && !rotation.has(motion)) {
      const obj = new Object3D()
      obj.userData = shell.userData
      rotation.set(motion, new Assembly(obj).articulation(1))
    }
  }
  return shells.flatMap((shell) => {
    const { component, mount, motion } = shell.userData
    if (!inPhoto(component, view)) return []
    const moved = rotation.get(motion) ?? seatPosition(component, view)
    const parent = rotation.get(mount)
    if (!moved && !parent) return [shell]
    const copy = shell.clone(false)
    if (moved) copy.matrixWorld.premultiply(moved)
    if (parent) copy.matrixWorld.premultiply(parent)
    return [copy]
  })
}

function sightlines(shells: Mesh[], id: string) {
  const view = references.find((v) => v.id === id)!
  const camera = new PerspectiveCamera(view.fov, view.width / view.height)
  camera.position.fromArray(view.eye)
  camera.lookAt(new Vector3().fromArray(view.target))
  camera.rotateZ(view.roll)
  camera.updateMatrixWorld()
  camera.near = photoNear(view)
  projectLens(camera, view.width / view.height, view)
  const ray = new Raycaster()
  const direction = camera.getWorldDirection(new Vector3())
  return (x: number, y: number) => {
    ray.setFromCamera(new Vector2((x * 2) / view.width - 1, 1 - (y * 2) / view.height), camera)
    ray.near = camera.near / ray.ray.direction.dot(direction)
    return ray.intersectObjects(shells, false).map((hit) => hit.object.name)
  }
}

test('photo sightlines reach the assembled controls, upholstery and service points', async () => {
  // Pixel positions are picked on the 1024 × 676 photos. A camera can
  // project a target correctly while a door, the roof or a seat hides it.
  const marks: Record<string, [number, number, RegExp][]> = {
    dashboard: [
      [309, 390, /^Steering column \/ Blue/], [510, 358, /^Dashboard \/ LCD/],
      [512, 168, /Mirror glass/], [116, 401, /^Front door L/], [900, 403, /^Front door R/],
      [284, 604, /^Left front seat/], [744, 605, /^Right front seat/],
      [256, 521, /Carpet/], [713, 530, /Carpet/], [510, 521, /^Center console/],
      // Foam behind the glass must stay beneath both upper pillar covers.
      [151, 133, /^Pillars L \/ Roof felt/], [154, 138, /^Pillars L \/ Roof felt/],
      [875, 133, /^Pillars R \/ Roof felt/], [872, 138, /^Pillars R \/ Roof felt/],
    ],
    driver: [
      [449, 371, /^Steering column \/ Blue/], [448, 139, /^Steering column \/ Wheel skin/],
      [368, 207, /^Dashboard \/ Instrument/], [543, 210, /^Dashboard \/ Instrument/],
      [841, 263, /^Dashboard \/ LCD/], [772, 111, /^Dashboard \/ LCD/],
    ],
    'center-stack': [
      [513, 66, /LCD black/], [513, 244, /LCD blue/], [371, 406, /Instrument/],
      [645, 407, /Instrument/], [517, 550, /Hazard/],
      [393, 600, /Wheel skin/], [642, 600, /Wheel skin/],
    ],
    'front-seats': [
      [918, 156, /^Front seatback L \/ Seat cloth/], [649, 90, /^Front seatback R \/ Seat cloth/],
      [118, 442, /^Steering column \/ Blue/], [235, 448, /^Center console/],
      [512, 419, /^Console lid/], [274, 193, /^Front door R/], [781, 355, /^Front seatback L/],
      // The scraper must cover the painted hem below the open glass.
      [360, 156, /^Front door R \/ Trim/], [394, 159, /^Front door R \/ Dash grain/],
      [472, 164, /^Front door R \/ Rubber/], [504, 162, /^Front door R \/ Dash grain/],
    ],
    'passenger-dash': [
      [190, 270, /^Steering column \/ Blue/], [439, 249, /LCD blue/], [919, 317, /^Dashboard/],
      [659, 418, /^Glove box/], [389, 465, /^Center console/], [65, 270, /^Front door L/],
    ],
    'rear-seats': [
      [790, 109, /^Rear seatback L \/ Seat cloth/], [585, 136, /^Rear seatback R \/ Seat cloth/],
      [483, 68, /^Rear seatback R \/ Seat cloth/], [86, 174, /^Rear door R/],
      [714, 279, /^Rear seatback L \/ Woven cloth/], [337, 443, /^Right bench cushion/],
      [498, 603, /^Left bench cushion/],
    ],
    armrest: [
      [585, 110, /^Console lid/], [629, 247, /^Console lid/],
      [494, 431, /^Center console/], [205, 599, /^Center console/], [64, 618, /^Center console/],
    ],
    'engine-bay': [
      [513, 295, /^Engine cover/], [512, 334, /^Engine cover/], [558, 410, /Cover ribs/],
      [958, 517, /^Washer bottle/], [717, 288, /^Brake fluid reservoir/],
      [118, 383, /^ABS hydraulics/], [83, 489, /^Air box lid/], [221, 566, /^Air inlet and duct/],
      [150, 277, /^Engine cradle \/ Duct resin/], [820, 254, /^Engine cradle \/ Duct resin/],
    ],
  }
  const shells = (await surfacesFor(/^(?!Rim |Roof rail )/)).filter(
    (s) => !/ \/ (Side tint|Rear tint|Windshield)$/.test(s.name)
  )
  for (const view of references.filter((v) => v.group !== 'Exterior' && v.id !== 'cargo')) {
    const hit = sightlines(registeredSurfaces(shells, view), view.id)
    if (view.id === 'dashboard') {
      // Probe either side of the photographed glass edge. The outside
      // ray must reach the moulding and the inside one must see sky.
      for (const [y, left, right] of [
        [149, 170, 856], [166, 180, 846], [189, 193, 833],
        [212, 206, 820], [235, 218, 807], [254, 229, 797],
      ]) {
        assert.match(hit(left - 6, y)[0], /^Pillars L \/ (Roof felt|Headliner)$/)
        assert.match(hit(right + 6, y)[0], /^Pillars R \/ (Roof felt|Headliner)$/)
        assert.equal(hit(left + 6, y).length, 0, 'obstruction at the left pillar, row ' + y)
        assert.equal(hit(right - 6, y).length, 0, 'obstruction at the right pillar, row ' + y)
      }
    }
    for (const [x, y, expected] of marks[view.id]) {
      const first = hit(x, y)[0]
      assert.match(first ?? '', expected, view.id + ' ' + x + ', ' + y + ' sees ' + first)
    }
  }
})

test('rear door openings have a painted return up to the quarter window', async () => {
  // Look through the open doors from either side. The luggage closeout
  // and headlining must remain inboard of the exposed steel pressing.
  const panels = await surfacesFor(/^(Wheelhouse R|Pillars |Underbody|Rear gate frame|Quarter |Rear seatback )/)
  const ray = new Raycaster()
  for (const side of [-1, 1]) {
    const hand = side > 0 ? 'L' : 'R'
    ray.ray.direction.set(0, 0, -side)
    for (const x of [3373, 3387, 3411, 3438, 3463, 3480]) {
      for (const z of [851, 998, 1064, 1097, 1112, 1130, 1150, 1178]) {
        ray.ray.origin.set((x - 2312.5) / 1000, z / 1000, 1.25 * side)
        const first = ray.intersectObjects(panels, false)[0]?.object.name
        assert.equal(first, 'Wheelhouse R' + hand + ' / Crystal White Pearl', hand + ' jamb at ' + x + ', ' + z)
      }
    }
  }
})

test('the trunk opening maintains the published clear widths and lift-over height', async () => {
  const { points } = await positionsFor('Rear gate frame', 'Weatherstrip')
  const opening = (z: number) => {
    const slice = points.filter((p) => Math.abs(p.y - z) < 4)
    const lip = (side: number) => Math.min(...slice.map((p) => p.z * side).filter((w) => w > 0))
    return lip(-1) + lip(1)
  }
  assert(Math.abs(opening(1060) - 51.2 * 25.4) < 2)
  assert(Math.abs(opening(851) - 49.5 * 25.4) < 2)
  const tubs = (await positionsFor('Rear gate frame', 'Load liner')).points.filter(
    (p) => p.x > 1150 && p.x < 1580 && p.y > 780,
  )
  assert(Math.abs(2 * Math.min(...tubs.map((p) => Math.abs(p.z))) - 43.3 * 25.4) < 1)
  const floor = new Box3().setFromPoints((await positionsFor('Cargo cover', 'Cargo carpet')).points)
  assert(Math.abs(floor.getSize(new Vector3()).x - 35.7 * 25.4) < 1)
  assert(Math.abs(floor.max.y - 28.4 * 25.4) < 1)
})

test('the open gate has finished jambs with no view into the lamp pockets or wheel wells', async () => {
  const bodies = await surfacesFor(
    /^(Lamp surround |Rear gate frame|Rear bumper|Tail light |Quarter |Wheelhouse |Tire R|Fuel filler|Underbody|Luggage tub|Cargo shade|Rear seatback |Cargo cover)/,
  )
  const lookup = sightlines(bodies, 'cargo')
  for (const x of [889, 900, 913]) {
    for (const y of [309, 351, 381, 412]) {
      assert.match(lookup(x, y)[0], /^Lamp surround R /)
      assert.match(lookup(1024 - x, y)[0], /^Lamp surround L /)
    }
  }
  // The bumper flange must stay underneath the white loading sill,
  // including where the sill curves down under the latch.
  for (let x = 268; x <= 756; x += 8) {
    const y = Math.round(567 - 6 * ((x - 513) / 244) ** 2)
    assert.equal(lookup(x, y)[0], 'Rear gate frame / Crystal White Pearl', 'sill at ' + x + ', ' + y)
  }
  // Cross the painted gutter, compressed rubber bulb and ivory interior
  // return on both sides of the open gate, below the stay brackets.
  for (const [y, left] of [[170, 197], [190, 187], [210, 178], [230, 169], [250, 161]]) {
    for (const x of [left, 1024 - left]) {
      const inward = x < 512 ? 1 : -1
      assert.equal(lookup(x - 6 * inward, y)[0], 'Rear gate frame / Crystal White Pearl')
      assert.equal(lookup(x + 7 * inward, y)[0], 'Rear gate frame / Weatherstrip')
      assert.equal(lookup(x + 19 * inward, y)[0], 'Rear gate frame / Upper quarter trim')
    }
  }
  const points = [
    [738, 437],
    [820, 186],
    [866, 504],
    [874, 458],
    [897, 316],
  ]
  for (let x = 756; x < 917; x += 17) for (let y = 294; y <= 500; y += 17) points.push([x, y])
  for (const [u, v] of points) {
    for (const x of [u, 1024 - u]) {
      const hit = lookup(x, v)[0]
      assert.match(
        hit ?? '',
        /^(Lamp surround |Rear gate frame|Rear bumper|Quarter |Cargo shade|Rear seatback |Cargo cover)/,
        x + ', ' + v + ' exposed ' + hit,
      )
    }
  }
})

test('the D-pillar lining and quarter flanges stay behind both painted rain channels', async () => {
  const panels = await surfacesFor(/^(Rear gate frame|Roof panel|Pillars |Quarter |Lamp surround |Tail light )/)
  const ray = new Raycaster(new Vector3(), new Vector3(-1, 0, 0))
  // Millimetres from the centreline, height above ground. Trace the two
  // exposed returns above the lamps and up to the support strut brackets.
  const channel = [
    [745, 1261], [739, 1265], [762, 1265], [728, 1271], [741, 1271],
    [722, 1281], [736, 1281], [717, 1290], [730, 1290], [709, 1305],
    [725, 1305], [699, 1325], [686, 1350], [673, 1375], [657, 1400],
    [643, 1425], [632, 1450], [623, 1500], [587, 1547], [589, 1558], [590, 1561],
  ]
  for (const side of [-1, 1]) {
    for (const [width, height] of channel) {
      ray.ray.origin.set(3, height / 1000, side * width / 1000)
      const first = ray.intersectObjects(panels, false)[0]?.object.name
      assert.equal(first, 'Rear gate frame / Crystal White Pearl', 'channel at ' + side * width + ', ' + height)
    }
  }
})

test('the liftgate uncovers a recessed rain channel behind each rear pillar', async () => {
  const closed = await surfacesFor(/^(Rear gate frame|Roof panel|Pillars |Quarter |Lamp surround |Tail light |Gate light |Liftgate$)/)
  const opened = registeredSurfaces(closed, references.find((v) => v.id === 'cargo')!)
  const ray = new Raycaster(new Vector3(), new Vector3(-1, 0, 0))
  // The profile is reconstructed from the open-gate photographs. Check
  // the actual depth of the pressed steel, independent of colour and AO.
  for (const side of [-1, 1]) {
    for (const [height, floor, lip] of [[1280, 718, 753], [1330, 696, 731],
      [1410, 657, 691], [1470, 623, 657], [1530, 595, 627]]) {
      const profile = [floor, lip].map((width) => {
        const where = [side * width, height].join(', ')
        ray.ray.origin.set(3, height / 1000, side * width / 1000)
        const exposed = ray.intersectObjects(opened, false)[0]
        const covered = ray.intersectObjects(closed, false)[0]
        assert.equal(exposed?.object.name, 'Rear gate frame / Crystal White Pearl', 'open at ' + where)
        assert.equal(covered?.object.name, 'Liftgate / Crystal White Pearl', 'closed at ' + where)
        assert(covered.distance < exposed.distance)
        return exposed.distance * 1000
      })
      const depth = profile[0] - profile[1]
      assert(depth > 15 && depth < 38, 'rain channel at ' + height + ' is ' + depth + ' mm deep')
    }
  }
})

test('the quarter and drain channel sit under the fixed lamp casing', async () => {
  const shells = await surfacesFor(/^(Rear gate frame|Quarter |Lamp surround |Tail light |Gate light |Liftgate$)/)
  const opened = registeredSurfaces(shells, references.find((v) => v.id === 'cargo')!)
  const ray = new Raycaster()
  // Look down each painted channel towards the lamp crown. A thin strip
  // of the steel ledge used to come through the case at this angle.
  for (const [hand, side] of [['L', 1], ['R', -1]] as const) {
    const eye = new Vector3(5.1168, 3.0568, side * 2.93)
    for (const [x, y, z] of [[4423, 802, 1203], [4374, 814, 1206], [4366, 812, 1205],
      [4361, 815, 1206], [4357, 809, 1205], [4347, 818, 1206], [4322, 818, 1207],
      [4304, 804, 1203]]) {
      const aim = new Vector3(x - 2312.5, z, side * y).multiplyScalar(.001)
      ray.set(eye, aim.sub(eye).normalize())
      const first = ray.intersectObjects(opened, false)[0]?.object.name
      assert.equal(first, 'Tail light ' + hand + ' / Polymer', 'lamp crown at ' + [x, y, z])
    }
    // Looking straight into the opening revealed an exposed strip of
    // metal between the service cover and the stationary lamp housing.
    const behind = new Vector3(4.2025, 1.436, side * .507)
    for (const [x, y, z] of [[4461, 794, 1155], [4458, 793, 1138], [4473, 793, 1093],
      [4478, 789, 1066], [4485, 787, 1024]]) {
      const aim = new Vector3(x - 2312.5, z, side * y).multiplyScalar(.001)
      ray.set(behind, aim.sub(behind).normalize())
      const first = ray.intersectObjects(opened, false)[0]?.object.name
      assert.equal(first, 'Tail light ' + hand + ' / Polymer', 'lamp return at ' + [x, y, z])
    }
  }
})

test('the painted bumper covers both lamp trim returns below the indicators', async () => {
  const parts = await surfacesFor(/^(Rear bumper$|Lamp surround |Tail light )/)
  const ray = new Raycaster(new Vector3(), new Vector3(-1, 0, 0))
  for (const side of [-1, 1]) {
    for (const height of [948, 954, 960]) {
      for (const width of [788, 791, 794]) {
        ray.ray.origin.set(3, height / 1000, side * width / 1000)
        const first = ray.intersectObjects(parts, false)[0]?.object.name
        assert.equal(first, 'Rear bumper / Crystal White Pearl', 'below lamp at ' + side * width + ', ' + height)
      }
    }
  }
})

test('the raised liftgate clears the painted roof, antenna and optional roof rails', async () => {
  const paint = 'Crystal White Pearl'
  const roof = new Box3().setFromPoints((await positionsFor('Roof panel', paint)).points)
  const fin = new Box3().setFromPoints((await positionsFor('Roof panel', 'Grip')).points)
  const rails = new Box3()
  for (const side of ['L', 'R']) {
    for (const material of ['Rubber', 'Trim', 'Satin', 'Gunmetal']) {
      rails.union(new Box3().setFromPoints((await positionsFor('Roof rail ' + side, material)).points))
    }
  }
  const shells = await surfacesFor(/^Liftgate$/)
  const lid = shells.find((mesh) => mesh.name === 'Liftgate / ' + paint)!
  const transform = lid.matrixWorld.clone()
  const hinge = new Assembly(lid)
  const vertices = lid.geometry.getAttribute('position')
  const point = new Vector3()
  // In the fully open position, even the leading edge must be aft of
  // the fixed roof. Measure the decoded vertices, not a rotated AABB.
  const raised = transform.premultiply(hinge.articulation(1))
  let forward = Infinity
  for (let i = 0; i < vertices.count; i++) {
    point.fromBufferAttribute(vertices, i).applyMatrix4(raised)
    forward = Math.min(forward, point.x * 1000)
  }
  assert(Number.isFinite(forward))
  assert(forward > roof.max.x + 5, 'roof clearance ' + (forward - roof.max.x))
  assert(forward > fin.max.x + 70, 'antenna clearance ' + (forward - fin.max.x))
  assert(forward > rails.max.x + 20, 'rail clearance ' + (forward - rails.max.x))
})

test('both ends of each liftgate stay bracket sit flush against the pressed channel', async () => {
  const parts = await surfacesFor(/^Rear gate frame$/)
  const ray = new Raycaster(new Vector3(), new Vector3(-1, 0, 0))
  for (const sign of [-1, 1]) {
    // Sample either side of the fasteners, clear of the bolt heads.
    for (const [width, height] of [[633, 1426], [614, 1426], [627, 1439], [608, 1439],
      [589, 1517], [571, 1517], [587, 1520], [570, 1520]]) {
      ray.ray.origin.set(3, height / 1000, sign * width / 1000)
      const hits = ray.intersectObjects(parts, false)
      const depth = (material: string) => hits.find((hit) =>
        hit.object.name === 'Rear gate frame / ' + material)?.distance
      const metal = depth('Crystal White Pearl')
      const bracket = depth('Garnish')
      assert(metal && bracket, 'missing mount or channel at ' + width + ', ' + height)
      assert(Math.abs(1000 * (metal - bracket) - 5.5) < .65,
        'mount lifted from the channel at ' + width + ', ' + height)
    }
  }
})

test('the rear lamp cases stay behind the painted brow and unbroken upper shoulders', async () => {
  const shells = await surfacesFor(/^(Gate light|Tail light|Liftgate|Quarter|Lamp surround|Rear gate frame)\b/)
  const lookup = sightlines(shells, 'rear')
  for (const [x, y] of [
    [717, 233],
    [305, 232], // Inner ends of the upper red guides
    [763, 201],
    [259, 199], // Body colour between glass and lamp
    [763, 245],
    [259, 244], // Painted tips inside the C-shaped cutouts
  ]) {
    assert.equal(lookup(x, y)[0], 'Liftgate / Crystal White Pearl', 'exposed hardware at ' + x + ', ' + y)
  }
  for (const [x, y, hand] of [
    [771, 235, 'R'],
    [251, 233, 'L'],
  ] as const) {
    assert(lookup(x, y)[0].startsWith('Gate light ' + hand + ' / '))
  }
  // The apron and the panel beneath the glass used to leave a slit
  // above the split lamp. Follow it in the oblique gallery photograph.
  const angle = sightlines(shells, 'rear-angle')
  for (let i = 0; i < 9; i++) {
    assert.equal(angle(438.5 - i * .31, 218.5 + i)[0], 'Liftgate / Crystal White Pearl')
  }
})

test('the rear indicators show through the clear ribs on both sides', async () => {
  const rear = sightlines(await surfacesFor(/^Tail light /), 'rear')
  for (const [hand, x, y] of [
    ['L', 217, 283],
    ['R', 804, 284],
  ] as const) {
    // Sample across the flutes, rather than relying on one fortuitous
    // sightline between them. Both amber and clear surfaces must show.
    let amber = 0
    let samples = 0
    for (let dx = -5; dx <= 5; dx++) {
      for (let dy = -7; dy <= 7; dy++) {
        const first = rear(x + dx, y + dy)[0]
        assert(first?.startsWith('Tail light ' + hand + ' / '))
        if (first.endsWith(' / Amber')) amber++
        samples++
      }
    }
    assert(amber > samples * 0.25 && amber < samples * 0.85, hand + ' indicator coverage ' + amber / samples)
  }
})

test('paint separates the far insert from the lower apron in the front three-quarter view', async () => {
  const parts = await surfacesFor(/^(Front bumper|Front insert |Lower grille|Front absorber|Front reinforcement)/)
  const first = sightlines(parts, 'front-angle')
  // Three adjacent materials, in projection. The shell must return
  // between the detachable insert and the moulded lower apron.
  for (const [y, paint] of [[426, 53], [438, 51], [446, 50], [452, 50], [458, 49]]) {
    assert.match(first(43, y)[0], /^Front insert R \/ (Trim|Satin|Gunmetal|Liner)$/, 'insert at ' + y)
    assert.equal(first(paint, y)[0], 'Front bumper / Crystal White Pearl', 'return at ' + y)
    assert.equal(first(65, y)[0], 'Front bumper / Trim', 'apron at ' + y)
  }
})

// A good perimeter alone can hide a service cap embedded in the lens.
test('the cover and projector are visible through both headlamp apertures', async () => {
  const shells = await surfacesFor(
    /^(LED headlight|Projector|Light guide|Reflector|Headlight cover|Fender|Front bumper|Grille|Bonnet)\b/,
  )
  for (const [id, hand, x, y] of [
    ['front', 'L', 772, 337],
    ['front', 'R', 253, 337],
    ['front-angle', 'L', 444, 315],
    ['front-angle', 'R', 68, 310],
  ] as const) {
    const lookup = sightlines(shells, id)
    for (const [dx, dy] of [
      [0, 0],
      [-4, 0],
      [4, 0],
      [0, 5],
      [0, -5],
    ]) {
      const layers = lookup(x + dx, y + dy)
      const context = id + ' ' + hand + ' projection at ' + (x + dx) + ', ' + (y + dy)
      assert.equal(layers[0], 'Headlight cover ' + hand + ' / Cover lens', context + ' is missing the cover')
      assert.equal(layers[1], 'Projector ' + hand + ' / Lamp lens', context + ' is blocked by ' + layers[1])
    }
  }
  // The lower mounting foot used to sit in front of the chrome barrel.
  const front = sightlines(shells, 'front')
  for (const [x, hand] of [
    [778, 'L'],
    [245, 'R'],
  ] as const) {
    for (const y of [353, 354, 355]) {
      assert(
        front(x, y)[1]?.startsWith('Projector ' + hand + ' / '),
        'bracket in front of ' + hand + ' optic',
      )
    }
  }
})

test('the painted bumper covers its five retainers below each headlamp', async () => {
  const bumper = await surfacesFor(/^Front bumper$/)
  const paint = bumper.filter((mesh) => mesh.name.endsWith(' / Crystal White Pearl'))
  const clips = bumper.filter((mesh) => mesh.name.endsWith(' / Satin'))
  const ray = new Raycaster()
  // Probe the outer lip of each clip from the side, including the
  // two that follow the corner of the headlamp towards the wheel.
  for (const side of [-1, 1]) {
    ray.ray.direction.set(0, 0, -side)
    for (const [x, z] of [[108, 815], [159, 825], [195, 816], [265, 830], [381, 864]]) {
      ray.ray.origin.set((x - 2312.5) / 1000, z / 1000, side * 1.06)
      const skin = ray.intersectObjects(paint, false)[0]
      const clip = ray.intersectObjects(clips, false)[0]
      assert(skin && clip && clip.distance - skin.distance > .001, 'exposed bumper clip at ' + [side, x, z])
    }
  }
})

test('the hood rolls into both headlamp tips without a folded face or exposed trim', async () => {
  const parts = await surfacesFor(/^(Bonnet|Cowl|LED headlight|Headlight cover|Light guide|Engine cradle|Fender |Front bumper)/)
  const paint = ' / Crystal White Pearl'
  const bonnet = parts.find((part) => part.name === 'Bonnet' + paint)!
  const down = new Raycaster(new Vector3(), new Vector3(0, -1, 0))
  for (const [id, hand, side, seam] of [
    ['front-angle', 'L', 1, [[547, 258], [565, 254], [583, 250], [591, 247]]],
    ['front-passenger', 'R', -1, [[459, 263], [443, 258.5], [428, 254.5], [420, 252]]],
  ] as const) {
    // Bracket the photographed gap in both 1024 × 676 views. A doubled
    // brow, mounting rail or protruding gasket must not break the paint.
    const at = sightlines(parts, id)
    const wing = 'Fender ' + hand
    for (const [x, y] of seam) {
      assert.equal(at(x, y - 3)[0], 'Bonnet' + paint, id + ' above seam at ' + x)
      assert.equal(at(x, y + 3)[0], wing + paint, id + ' below seam at ' + x)
    }

    // Seven-millimetre sections across the roll. The slope should
    // increase progressively from the crown to the folded edge.
    for (const x of [612, 648, 685, 722, 769, 820, 872, 935]) {
      let previous = 0
      let angle = 0
      for (let width = 747; width <= 789; width += 7) {
        down.ray.origin.set((x - 2312.5) / 1000, 1.5, side * width / 1000)
        const hits = down.intersectObject(bonnet, false)
        const where = hand + ' hood at ' + [x, width]
        assert.equal(hits.length, 1, where + ' doubles back or is missing')
        const height = hits[0].point.y
        if (previous) {
          const slope = Math.atan2(previous - height, .007)
          assert(slope > 0 && slope < Math.PI / 3, where + ' reverses or pinches')
          if (angle) assert(slope > angle - .015 && slope < angle + .17, where + ' has a sharp crease')
          angle = slope
        }
        previous = height
      }
    }

    // The painted cowl and wing continue past the hood corner. The
    // hidden hem previously emitted black triangles right on this join.
    const nearCowl = (p: Vector3) => p.x > -1337.5 && p.x < -965.5 && p.y > 1036 && p.z * side > 775
    const steel = (await positionsFor(wing, 'Crystal White Pearl')).points.filter(nearCowl)
    const trim = (await positionsFor(wing, 'Trim')).points.filter(nearCowl)
    assert(steel.length > 300, wing + ' has no painted cowl return')
    assert(!trim.some((p) => steel.some((q) => p.distanceTo(q) < .1)), wing + ' trim breaks through paint')
  }
})

test('both front wings face out around the pointed return behind the headlight', async () => {
  for (const hand of ['L', 'R']) {
    const name = 'Fender ' + hand
    const { points, indices } = await positionsFor(name, 'Crystal White Pearl')
    assert(indices)
    let area = 0,
      reversed = 0
    const side = hand === 'L' ? 1 : -1
    for (let j = 0; j < indices.getCount(); j += 3) {
      const a = points[indices.getScalar(j)]
      // Cover the whole corner from the lower bumper cut up to
      // the tucked lens tip and out to its join with the side skin.
      if (a.x < -1940 || a.x > -1583 || a.y < 790 || a.y > 1052 || a.z * side < 785) continue
      const b = points[indices.getScalar(j + 1)]
      const c = points[indices.getScalar(j + 2)]
      const signed = side * b.clone().sub(a).cross(c.clone().sub(a)).z * 0.5
      area += Math.abs(signed)
      if (signed < 0) reversed -= signed
    }
    assert(area > 42000, name + ' has no lamp return')
    assert(reversed < 0.001 * area, name + ' exposes ' + reversed.toFixed(1) + ' mm² of back faces')
  }
})

test('the wheel cover overhangs the 17 × 7 rim and the tire retains its 225/60R17 proportions', async () => {
  for (const key of ['FL', 'FR', 'RL', 'RR']) {
    const front = key.startsWith('F')
    const hubX = front ? -1347.5 : 1322.5
    const track = front ? 1565 : 1570
    const hubZ = ((key.endsWith('L') ? 1 : -1) * track) / 2
    const radius = (p: Vector3) => Math.hypot(p.x - hubX, p.y - 351)
    const outer = (points: Vector3[]) => points.reduce((hi, p) => Math.max(hi, radius(p)), 0)
    const { points: crown } = await positionsFor('Tire ' + key, 'Tread')
    const { points: tire } = await positionsFor('Tire ' + key, 'Tire')
    const { points: face } = await positionsFor('Wheel cover ' + key, 'Wheel cover')
    assert(Math.abs(outer(crown) * 2 - (17 * 25.4 + 2 * 225 * 0.6)) < 0.5)
    assert(Math.abs(new Box3().setFromPoints(tire).getSize(new Vector3()).z - 225) < 0.5)
    assert(Math.abs(outer(face) - 241.4) < 0.5)
    for (const type of ['Rim ', 'Steel wheel ']) {
      const { points } = await positionsFor(type + key, 'Wheel Black')
      for (const sign of [1, -1]) {
        const seat = points.filter((p) => Math.abs(p.z - hubZ - (sign * 7 * 25.4) / 2) < 0.06)
        assert(seat.length >= 90 && Math.abs(outer(seat) * 2 - 17 * 25.4) < 0.5, type + key + ' bead seat')
      }
    }
  }
})
