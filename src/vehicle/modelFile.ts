// During a rollout an edge can return the old HTML or GLB for several
// seconds. Keep the current page (and any unsaved edits) alive while the
// new files propagate. Leaving the viewer cancels even a pending delay.
function waitForRelease(ms: number, signal: AbortSignal) {
  return new Promise<void>((resolve, reject) => {
    signal.throwIfAborted()
    const abort = () => {
      clearTimeout(timer)
      reject(signal.reason)
    }
    const timer = setTimeout(() => {
      signal.removeEventListener('abort', abort)
      resolve()
    }, ms)
    signal.addEventListener('abort', abort, { once: true })
  })
}

export async function loadAsset<T>(
  read: (attempt: number) => Promise<T>,
  signal: AbortSignal,
  delays: readonly number[] = [1500, 3500, 6000],
) {
  for (let attempt = 0; ; attempt++) {
    signal.throwIfAborted()
    try {
      return await read(attempt)
    } catch (error) {
      if (signal.aborted || attempt >= delays.length) throw error
      await waitForRelease(delays[attempt], signal)
    }
  }
}

// Static routes can briefly serve the previous GLB during a release.
// Check the compiled model's digest before handing its bytes to Three.js.
export async function modelFile(url: string, integrity: string, signal: AbortSignal) {
  async function read(cache: RequestCache) {
    signal.throwIfAborted()
    const response = await fetch(url, { cache, integrity, signal })
    if (!response.ok) throw Error('Model request failed with HTTP ' + response.status)
    return response.arrayBuffer()
  }
  // Limit repeated downloads of the 3D asset on metered connections.
  return loadAsset((attempt) => read(attempt ? 'reload' : 'default'), signal, [1800, 5000])
}
