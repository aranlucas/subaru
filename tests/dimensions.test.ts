import { test } from 'node:test'
import assert from 'node:assert/strict'
import { fileURLToPath } from 'node:url'
import { NodeIO, getBounds } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { MeshoptDecoder } from 'meshoptimizer'
import { Box3, Matrix4, Vector3 } from 'three'

// Measure the shipped vertices after mesh compression, in millimetres.
// Subaru owner's manual, section 12-1 (p. 494). Mirrors and the removable
// front registration bracket are measured separately from painted width and length.
test('assembled body, chassis, stock tire centres and both roof configurations', async () => {
  await MeshoptDecoder.ready
  const io = new NodeIO()
    .registerExtensions(ALL_EXTENSIONS)
    .registerDependencies({ 'meshopt.decoder': MeshoptDecoder })
  const doc = await io.read(fileURLToPath(new URL('../public/model/forester.glb', import.meta.url)))
  const closed = new Box3(),
    rails = new Box3(),
    body = new Box3(),
    chassis = new Box3()
  const tires = new Map<string, Vector3>()
  for (const node of doc.getRoot().listNodes()) {
    if (!node.getMesh()) continue
    const name = node.getName()
    const { min, max } = getBounds(node)
    const box = new Box3(
      new Vector3(...min).multiplyScalar(1000),
      new Vector3(...max).multiplyScalar(1000),
    )
    if (name === 'Front plate bracket' || name.startsWith('Rim ')) continue
    if (name.startsWith('Roof rail ')) {
      rails.union(box)
      continue
    }
    closed.union(box)
    if (!name.startsWith('Front door ')) body.union(box)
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
    roof: [closed.max.y, 1715],
    rails: [rails.max.y, 1730],
    clearance: [chassis.min.y, 220],
    wheelbase: [tires.get('RL')!.x - tires.get('FL')!.x, 2670],
    frontTrack: [tires.get('FL')!.z - tires.get('FR')!.z, 1565],
    rearTrack: [tires.get('RL')!.z - tires.get('RR')!.z, 1570],
  }
  const errors = Object.entries(distances).filter(
    ([, [value, expected]]) => Math.abs(value - expected) > 0.5,
  )
  assert.deepEqual(errors, [], JSON.stringify(distances))
})
