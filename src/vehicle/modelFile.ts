// Static routes can briefly serve the previous GLB during a release.
// Check the compiled model's digest before handing its bytes to Three.js.
export async function modelFile(url: string, integrity: string, signal: AbortSignal) {
  async function read(cache: RequestCache) {
    signal.throwIfAborted()
    const response = await fetch(url, { cache, integrity, signal })
    if (!response.ok) throw Error('Model request failed with HTTP ' + response.status)
    return response.arrayBuffer()
  }
  try {
    return await read('default')
  } catch (error) {
    if (signal.aborted) throw error
    await new Promise((resolve) => setTimeout(resolve, 1800))
    return read('reload')
  }
}
