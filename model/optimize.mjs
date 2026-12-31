import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { dedup, meshopt, prune, weld } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'
import { validateBytes } from 'gltf-validator'
import { readFile, stat } from 'node:fs/promises'

const raw = 'model/build/forester.glb'
const output = 'public/model/forester.glb'
// Thousands of morph accessors repeat glTF defaults. Omit those fields before
// packing the GLB to stay within the Workers asset limit at full precision.
class ForesterIO extends NodeIO {
  async writeJSON(doc, options) {
    const data = await super.writeJSON(doc, options)
    for (const accessor of data.json.accessors ?? []) {
      if (accessor.byteOffset === 0) delete accessor.byteOffset
      if (accessor.normalized === false) delete accessor.normalized
    }
    return data
  }
}

const io = new ForesterIO().registerExtensions(ALL_EXTENSIONS)
await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready])
io.registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder })
const report = await validateBytes(new Uint8Array(await readFile(raw)), {maxIssues: 12})
if (report.issues.numErrors) throw Error(JSON.stringify(report.issues))
console.info('Source', report.info?.totalTriangleCount, 'triangles,', report.issues.numWarnings, 'warnings')
const doc = await io.read(raw)
const nodes = doc.getRoot().listNodes().filter(n=>n.getMesh())
const parts = nodes.map(n=>n.getName())
if (new Set(parts).size !== parts.length || nodes.some(n=>!n.getExtras().system || n.getExtras().explode?.length!==3))
  throw Error('Duplicate names or missing movement metadata')
await doc.transform(dedup(), prune(), weld(), meshopt({encoder:MeshoptEncoder,level:'medium',quantizePosition:16,quantizeNormal:14}))
await io.write(output,doc)
const decoded = await io.read(output)
if (decoded.getRoot().listNodes().filter(n=>n.getMesh()).length!==parts.length) throw Error('Invalid export')
console.info(parts.length, 'parts,', ((await stat(output)).size/1e6).toFixed(2), 'MB')
