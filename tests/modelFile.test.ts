import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { loadAsset, modelFile } from '../src/vehicle/modelFile'

const model = 'data:application/octet-stream,glTF'
const integrity = 'sha256-' + createHash('sha256').update('glTF').digest('base64')

test('the viewer can recover after two stale scene responses', async () => {
  const loaded = await loadAsset(async (attempt) => {
    if (attempt < 2) throw new TypeError('HTML returned for the scene module')
    return 'ready'
  }, new AbortController().signal, [0, 0])
  assert.equal(loaded, 'ready')
})

test('a persistent asset failure stops at the retry limit', async () => {
  const attempts: number[] = []
  const request = loadAsset(async (attempt) => {
    attempts.push(attempt)
    throw Error('Missing scene')
  }, new AbortController().signal, [0, 0])
  await assert.rejects(request, /Missing scene/)
  assert.deepEqual(attempts, [0, 1, 2])
})

test('an unmounted viewer cancels the timer before the next request', async (t) => {
  const controller = new AbortController()
  const read = t.mock.fn(async () => { throw Error('Old release') })
  const pending = loadAsset(read, controller.signal)
  await Promise.resolve()
  controller.abort()
  await assert.rejects(pending, { name: 'AbortError' })
  assert.equal(read.mock.callCount(), 1)
})

test('a stale model is rejected and retried with the same expected digest', async (t) => {
  const request = globalThis.fetch
  const attempts: RequestCache[] = []
  t.mock.method(globalThis, 'fetch', (url: string, options: RequestInit) => {
    assert.equal(options.integrity, integrity)
    attempts.push(options.cache!)
    return request(attempts.length === 1 ? 'data:application/octet-stream,previous' : url, options)
  })
  const bytes = await modelFile(model, integrity, new AbortController().signal)
  assert.deepEqual(attempts, ['default', 'reload'])
  assert.equal(new TextDecoder().decode(bytes), 'glTF')
})

test('leaving the viewer cancels the model request without retrying', async (t) => {
  const controller = new AbortController()
  const request = t.mock.method(globalThis, 'fetch', (_url: string, options: RequestInit) => {
    controller.abort()
    options.signal!.throwIfAborted()
  })
  await assert.rejects(modelFile(model, integrity, controller.signal), { name: 'AbortError' })
  assert.equal(request.mock.callCount(), 1)
})
