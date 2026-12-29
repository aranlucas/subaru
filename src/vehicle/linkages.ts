import {
  BufferAttribute,
  BufferGeometry,
  CylinderGeometry,
  DynamicDrawUsage,
  Group,
  LatheGeometry,
  Mesh,
  MeshStandardMaterial,
  Vector2,
  Vector3,
} from 'three'
import type { Assembly, Motion } from './mechanics'

const up = new Vector3(0, 1, 0)
const direction = new Vector3()
const point = new Vector3()
function span(mesh: Mesh, first: Vector3, last: Vector3) {
  direction.subVectors(last, first)
  mesh.position.lerpVectors(first, last, 0.5)
  mesh.scale.y = direction.length()
  mesh.quaternion.setFromUnitVectors(up, direction.normalize())
}

// The two conduits cross the hinge line obliquely. Each loop bows out
// of the roof channel as the distance between its grommets changes.
// Reuse one indexed surface for the entire swing, including the cuffs.
const rings = 64,
  sides = 12
function harness(foot: Vector3, eye: Vector3, hatch: Assembly, rubber: MeshStandardMaterial) {
  const geometry = new BufferGeometry()
  const position = new BufferAttribute(new Float32Array((rings + 1) * sides * 3), 3)
  geometry.setAttribute('position', position.setUsage(DynamicDrawUsage))
  const indices: number[] = []
  const radii: number[] = []
  for (let i = 0; i <= rings; i++) {
    const t = i / rings
    const ridge = 0.0103 + 0.0018 * Math.cos((i * Math.PI) / 2)
    radii.push(t <= 0.08 || t >= 0.92 ? 0.0145 : ridge)
    for (let j = 0; j < sides && i < rings; j++) {
      const a = i * sides + j,
        b = i * sides + ((j + 1) % sides)
      indices.push(a, b, a + sides, b, b + sides, a + sides)
    }
  }
  geometry.setIndex(indices)
  const mesh = new Mesh(geometry, rubber)
  mesh.name = 'Liftgate wiring boot'
  mesh.frustumCulled = false
  const axis = new Vector3(),
    u = new Vector3(),
    v = new Vector3()
  const anchor = new Vector3(),
    last = new Vector3(NaN, 0, 0)
  const center = new Vector3(),
    radial = new Vector3()
  const directions = Array.from({ length: sides }, (_, j) => {
    const angle = (2 * Math.PI * j) / sides
    return [Math.cos(angle), Math.sin(angle)]
  })
  function update() {
    anchor.copy(eye).applyMatrix4(hatch.transform)
    if (anchor.equals(last)) return
    last.copy(anchor)
    const bow = 0.027 + 0.042 * Math.min(1, Math.max(0, (anchor.y - foot.y + 0.025) * 16))
    for (let i = 0; i <= rings; i++) {
      const t = i / rings
      center.lerpVectors(foot, anchor, t)
      center.x += 4 * bow * t * (1 - t)
      axis.subVectors(anchor, foot)
      axis.x += 4 * bow * (1 - 2 * t)
      axis.normalize()
      u.crossVectors(up, axis).normalize()
      v.crossVectors(axis, u)
      for (let j = 0; j < sides; j++) {
        const [x, y] = directions[j]
        radial
          .copy(center)
          .addScaledVector(u, x * radii[i])
          .addScaledVector(v, y * radii[i])
        position.setXYZ(i * sides + j, radial.x, radial.y, radial.z)
      }
    }
    position.needsUpdate = true
    geometry.computeVertexNormals()
    geometry.computeBoundingSphere()
  }
  return { mesh, update }
}

// Both ends remain on their respective brackets at every angle.
export function makeLinkages(motions: Map<Motion, Assembly>) {
  const root = new Group()
  const hatch = motions.get('hatch')!
  const profile = hatch.data.staySleeve
  const length = profile?.at(-1) ?? 0.354
  const rings: Vector2[] = []
  // span() centres each part on local Y and scales it to unit length.
  // The closed end of the pressure tube sits at +Y, on the fixed foot.
  if (profile) {
    for (let i = profile.length - 2; i >= 0; i -= 2) {
      rings.push(new Vector2(profile[i], 0.5 - profile[i + 1] / length))
    }
  }
  const sleeveGeometry = rings.length
    ? new LatheGeometry(rings, 24)
    : new CylinderGeometry(0.011, 0.011, 1, 20)
  const rodGeometry = new CylinderGeometry(0.005, 0.005, 1, 12)
  const black = new MeshStandardMaterial({
    color: 0x202024,
    roughness: 0.44,
    metalness: 0.22,
  })
  const silver = new MeshStandardMaterial({
    color: 0xafb4bb,
    roughness: 0.26,
    metalness: 0.76,
  })
  const jaws = [-1, 1].map((side) => {
    // Both brackets are authored in the Blender rig, in the closed position.
    const foot = new Vector3().fromArray(hatch.data.stayFoot!)
    const mount = new Vector3().fromArray(hatch.data.stayEye!)
    foot.z *= side
    mount.z *= side
    const piston = new Mesh(rodGeometry, silver)
    const cylinder = new Mesh(sleeveGeometry, black)
    root.add(piston, cylinder)
    const join = new Vector3()
    return () => {
      point.copy(mount).applyMatrix4(hatch.transform)
      // The black pressure tube pivots at the body. Its chrome rod
      // slides out toward the socket on the gate as the hatch rises.
      join.copy(point).sub(foot).setLength(length).add(foot)
      span(cylinder, join, foot)
      span(piston, point, join)
    }
  })
  const prop = new Mesh(rodGeometry, silver)
  const stayFoot = new Vector3(-1.812, 0.893, 0.569)
  const stayEnd = new Vector3(-1.88, 1.011, 0.542)
  root.add(prop)
  const rubber = new MeshStandardMaterial({ color: 0x171619, roughness: 0.68 })
  const boots = (hatch.data.loomFeet && hatch.data.loomEyes ? [0, 3] : []).map((i) =>
    harness(
      new Vector3().fromArray(hatch.data.loomFeet!, i),
      new Vector3().fromArray(hatch.data.loomEyes!, i),
      hatch,
      rubber,
    ),
  )
  root.add(...boots.map((boot) => boot.mesh))
  return {
    root,
    update(assembled: boolean) {
      root.visible = assembled
      if (!assembled) return
      for (const jaw of jaws) jaw()
      for (const boot of boots) boot.update()
      const hood = motions.get('hood')!
      prop.visible = hood.angle > 0.2
      if (prop.visible) span(prop, stayFoot, point.copy(stayEnd).applyMatrix4(hood.transform))
    },
    dispose() {
      for (const boot of boots) boot.mesh.geometry.dispose()
      rubber.dispose()
      sleeveGeometry.dispose()
      rodGeometry.dispose()
      black.dispose()
      silver.dispose()
    },
  }
}
