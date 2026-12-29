import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { Object3D, PerspectiveCamera, Vector3 } from 'three'
import { overviewOffset } from '../src/vehicle/explosion'
import { frontLamps, pieceLabel } from '../src/vehicle/callouts'
import { lane, travel, visibility } from '../src/vehicle/transition'
import { Assembly, detailLayout, motionIds, steerFront } from '../src/vehicle/mechanics'
import { makeLinkages } from '../src/vehicle/linkages'
import { references } from '../src/vehicle/reference'

const buffer = readFileSync(new URL('../public/model/forester.glb', import.meta.url))
const { nodes } = JSON.parse(buffer.toString('utf8', 20, 20 + buffer.readUInt32LE(12)))
const components = new Map<string, Assembly>()
for (const node of nodes) {
  if (!node.extras?.component) continue
  const object = new Object3D()
  object.userData = node.extras
  const assembly = new Assembly(object)
  assert(!components.has(assembly.data.component))
  components.set(assembly.data.component, assembly)
}

function get(name: string) {
  const group = components.get(name)
  assert(group, 'Missing assembly ' + name)
  return group
}

test('covers move as assembled units, then separate from the beam, foam and inserts', () => {
  for (const end of ['Front', 'Rear'] as const) {
    const id = end === 'Front' ? 'frontBumper' : 'rearBumper'
    const sign = end === 'Front' ? -1 : 1
    const cover = get(end + ' bumper')
    const stack = [get(end + ' reinforcement'), get(end + ' absorber'), cover]
    const offset = (a: Assembly) => sign * overviewOffset(a).x
    const exploded = (a: Assembly) => sign * detailLayout(id, a)!.x
    for (const project of [offset, exploded]) {
      assert(project(stack[0]) < project(stack[1]))
      assert(project(stack[1]) < project(cover))
    }
    const inserts =
      end === 'Front'
        ? ['Grille', 'Lower grille', 'Front insert L', 'Front insert R', 'Front plate bracket']
        : ['Rear reflectors']
    for (const name of inserts) {
      const piece = get(name)
      assert.equal(piece.data.part, id)
      assert(overviewOffset(piece).equals(overviewOffset(cover)))
      assert(exploded(piece) > exploded(cover))
    }
    for (const a of components.values()) if (a.data.part !== id) assert.equal(detailLayout(id, a), null)
  }
})

test('each rear lamp stays on its panel at every separation and only splits in its own view', () => {
  for (const hand of ['L', 'R'] as const) {
    const inner = get('Gate light ' + hand)
    const outer = get('Tail light ' + hand)
    for (const [lamp, panel] of [
      [inner, get('Liftgate')],
      [outer, get('Quarter ' + hand)],
    ]) {
      for (const kind of ['explode', 'assemble'] as const) {
        const motion = (piece: Assembly, t: number) =>
          overviewOffset(piece).multiplyScalar(1.4 * travel(kind, t, lane(piece, true), piece.data.component))
        for (let frame = 0; frame <= 50; frame++) {
          assert(motion(lamp, frame / 50).equals(motion(panel, frame / 50)))
        }
      }
      for (const kind of ['enter', 'exit'] as const) {
        for (let frame = 0; frame <= 100; frame++) {
          const t = frame / 100
          const carVisible = kind === 'enter' ? visibility(kind, t) < 1 : visibility(kind, t) > 0
          if (carVisible) {
            for (const piece of [lamp, panel]) {
              const amount = travel(kind, t, lane(piece), piece.data.component)
              assert.equal(amount, kind === 'enter' ? 0 : 1)
            }
          }
        }
      }
      assert.equal(detailLayout('rearBumper', lamp), null)
      assert.equal(detailLayout('tailLights', lamp, hand === 'L' ? 'RR' : 'RL'), null)
    }
    assert.equal(pieceLabel('tailLights', inner.data.component), 'Liftgate lamp')
    assert.equal(pieceLabel('tailLights', outer.data.component), 'Outer lamp')
    const corner = hand === 'L' ? 'RL' : 'RR'
    const a = detailLayout('tailLights', inner, corner)
    const b = detailLayout('tailLights', outer, corner)
    assert(a && b)
    assert(a.distanceTo(b) > 0.05)
    assert(hand === 'L' ? a.z < b.z : a.z > b.z)
  }
})

test('each headlight moves as one unit and exposes five distinct pieces in its own view', () => {
  for (const hand of ['L', 'R'] as const) {
    const housing = get('LED headlight ' + hand)
    const positions = new Set<string>()
    for (const [name, label] of frontLamps) {
      const piece = get(name + ' ' + hand)
      assert(overviewOffset(piece).equals(overviewOffset(housing)))
      assert.equal(lane(piece, true), lane(housing, true))
      assert.equal(pieceLabel('headlights', piece.data.component), label)
      assert.equal(detailLayout('headlights', piece, hand === 'L' ? 'FR' : 'FL'), null)
      const offset = detailLayout('headlights', piece, hand === 'L' ? 'FL' : 'FR')
      assert(offset)
      positions.add(offset.toArray().join(','))
    }
    assert.equal(positions.size, 5)
  }
})

test('all movable panels have working pivots or slides and attached glass and lamps', () => {
  const motions = Array.from(components.values()).filter((g) => g.data.motion)
  assert.deepEqual(motions.map((g) => g.data.motion).sort(), [...motionIds].sort())
  for (const g of motions) {
    g.articulation(1)
    if (g.data.hinge) {
      assert(g.pivot.distanceTo(g.pivot.clone().applyMatrix4(g.rotation)) < 1e-6)
      assert(Math.abs(g.data.swing!) > 0.1)
    } else assert(g.slide.length() > 0.1)
    g.articulation(0)
  }
  for (const piece of ['Rear wiper', 'Gate light L', 'Gate light R'])
    assert.equal(get(piece).data.mount, 'hatch')
  for (const side of ['L', 'R'])
    for (const door of ['Front', 'Rear'])
      assert.equal(get(door + ' window ' + side).data.mount, get(door + ' door ' + side).data.motion)
})

test('liftgate struts meet the fixed body and moving eye through the full swing', () => {
  const hatch = get('Liftgate')
  const hood = get('Bonnet')
  const { stayEye, stayFoot } = hatch.data
  assert(stayEye && stayFoot)
  assert(Math.abs(2 * stayFoot[2] - 1.131) < 1e-6)
  const hardware = makeLinkages(
    new Map([
      ['hatch', hatch],
      ['hood', hood],
    ]),
  )
  try {
    for (let frame = 0; frame <= 100; frame++) {
      hatch.articulation(frame / 100)
      hatch.position()
      hardware.update(true)
      hardware.root.updateMatrixWorld()
      for (const [index, side] of [-1, 1].entries()) {
        const piston = hardware.root.children[index * 2]
        const cylinder = hardware.root.children[index * 2 + 1]
        const foot = new Vector3(...stayFoot)
        const eye = new Vector3(...stayEye)
        foot.z *= side
        eye.z *= side
        eye.applyMatrix4(hatch.rotation)
        const end = (o: Object3D, s: number) => new Vector3(0, s * 0.5, 0).applyMatrix4(o.matrixWorld)
        assert(eye.distanceTo(end(cylinder, -1)) < 1e-6)
        assert(foot.distanceTo(end(piston, 1)) < 1e-6)
        assert(end(cylinder, 1).distanceTo(end(piston, -1)) < 1e-6)
        assert(Math.abs(cylinder.scale.y + piston.scale.y - eye.distanceTo(foot)) < 1e-6)
      }
    }
    hardware.update(false)
    assert(!hardware.root.visible)
  } finally {
    hardware.dispose()
    hatch.articulation(0)
    hatch.position()
  }
})

// Gallery coordinates at 1024 × 676. Wheel centres are fitted to the visible
// wheel-cover lip, which sits 107 mm outboard of the wheel centre plane.
// These fixed anchors constrain the camera independently of body styling.
test('registered cameras put hubs and emblems within five pixels of the photographs', () => {
  const f = [-1.3475, 0.351, 0.7825 + 0.107],
    r = [1.3225, 0.351, 0.785 + 0.107]
  const front = [-2.306, 0.892, 0],
    rear = [2.295, 1.113, 0]
  const opposite = ([x, y, z]: number[]) => [x, y, -z]
  const points: Record<string, [number[], number, number][]> = {
    'front-angle': [
      [f, 594.67, 479.84],
      [r, 940.69, 415.15],
      [front, 196, 319],
    ],
    side: [
      [f, 211.93, 448.72],
      [r, 799.51, 447.16],
    ],
    'rear-angle': [
      [opposite(f), 941.2, 435.84],
      [opposite(r), 601.41, 493.02],
      [rear, 196, 258],
    ],
    front: [[front, 512, 346]],
    rear: [[rear, 510, 248]],
  }
  for (const view of references) {
    const { width, height } = view
    const camera = new PerspectiveCamera(view.fov, width / height)
    camera.position.fromArray(view.eye)
    camera.lookAt(new Vector3().fromArray(view.target))
    camera.rotateZ(view.roll)
    camera.updateMatrixWorld()
    for (const [xyz, x, y] of points[view.id]) {
      const p = new Vector3().fromArray(xyz)
      const turn = steerFront(view)
      if (xyz === f && turn) p.applyMatrix4(turn.FL)
      p.project(camera)
      const error = Math.hypot(((1 + p.x) * width) / 2 - x, ((1 - p.y) * height) / 2 - y)
      assert(error < 5, view.id + ' at ' + x + ',' + y + ' missed by ' + error.toFixed(1) + ' pixels')
    }
  }
})
test('gallery steering turns each front stack rigidly about its own kingpin', () => {
  assert.equal(steerFront(), undefined)
  for (const view of references.filter((v) => v.id !== 'front-angle')) assert.equal(steerFront(view), undefined)
  const turn = steerFront(references.find((v) => v.id === 'front-angle'))
  assert(turn)
  const angles = []
  for (const key of ['FL', 'FR'] as const) {
    const pivot = new Vector3(-1.3475, 0.351, key === 'FL' ? 0.734 : -0.734)
    assert(pivot.clone().applyMatrix4(turn[key]).distanceTo(pivot) < 1e-8)
    const axle = pivot
      .clone()
      .add(new Vector3(0, 0, 0.225))
      .applyMatrix4(turn[key])
      .sub(pivot)
    assert(Math.abs(axle.length() - 0.225) < 1e-8)
    angles.push(Math.atan2(-axle.x, axle.z))
    for (const part of ['Wheel cover', 'Steel wheel', 'Rim', 'Tire', 'Hub', 'Disc', 'Caliper']) {
      assert.equal(get(part + ' ' + key).steeringSide, key)
    }
  }
  const [inner, outer] = angles
  assert(inner > outer && outer > 0)
  assert(Math.abs(2.67 / Math.tan(outer) - 2.67 / Math.tan(inner) - 1.468) < 1e-8)
})
