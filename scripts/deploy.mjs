import { createHash, randomBytes } from 'node:crypto'
import { chmod, mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises'
import { homedir, tmpdir } from 'node:os'
import { join } from 'node:path'
import { spawnSync } from 'node:child_process'

const mode = process.argv[2]
if (!['production', 'preview', 'check'].includes(mode))
  throw new Error('Choose preview, production or check.')
const args =
  mode === 'preview'
    ? ['previews', 'deploy', '--preview-name', 'garage']
    : ['deploy', ...(mode === 'check' ? ['--dry-run'] : [])]
const folder = join(homedir(), '.local', 'share', 'forester-roadbook')
const keyPath = join(folder, 'Owner.roadbook')
await mkdir(folder, { recursive: true, mode: 0o700 })
try {
  await writeFile(keyPath, randomBytes(32).toString('hex') + '\n', { flag: 'wx', mode: 0o600 })
} catch (err) {
  if (err.code !== 'EEXIST') throw err
}
await chmod(keyPath, 0o600)
const key = (await readFile(keyPath, 'utf8')).trim()
if (!/^[a-f0-9]{64}$/.test(key))
  throw new Error('The existing editor key has an invalid format. It was left untouched.')
const directory = await mkdtemp(join(tmpdir(), 'roadbook-'))
const secrets = join(directory, 'preview.json')
try {
  // Only the verifier is deployed. No secret is placed in the browser bundle.
  await writeFile(
    secrets,
    JSON.stringify({ EDITOR_DIGEST: createHash('sha256').update(key).digest('hex') }),
    { mode: 0o600 },
  )
  const run = spawnSync('cf', [...args, '--secrets-file', secrets], { stdio: 'inherit' })
  if (run.error) throw run.error
  process.exitCode = run.status ?? 1
} finally {
  await rm(directory, { recursive: true, force: true })
}
