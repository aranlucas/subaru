import { test } from 'node:test'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
import { modelFile } from '../src/vehicle/modelFile'

const model = 'data:application/octet-stream,glTF'
const integrity = 'sha256-' + createHash('sha256').update('glTF').digest('base64')

test('a stale model is rejected and retried once with the same expected digest', async (t) => {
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
