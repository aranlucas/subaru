import { checkPublicBook } from '../src/data/publicBook'
import { ledger } from './database'
import type { Env } from './env'
import { mutation, reminderRequest } from './schema'
export { RoadbookLedger } from './database'
export { RoadbookChat } from './chat'
export { ReminderAgent } from './reminders'

const hour = 3600
const ownerLifetime = 30 * 24 * hour
const maxBytes = 1_800_000
const asHex = (a: ArrayBuffer) =>
  Array.from(new Uint8Array(a), (b) => b.toString(16).padStart(2, '0')).join('')
const encode = (s: string) => new TextEncoder().encode(s)
async function digest(s: string) {
  return asHex(await crypto.subtle.digest('SHA-256', encode(s)))
}
function cookie(request: Request, key: string) {
  const value = request.headers
    .get('Cookie')
    ?.split(/;\s*/)
    .find((pair) => pair.startsWith(key + '='))
    ?.slice(key.length + 1)
  return value && /^[a-f0-9]{64}$/.test(value) ? value : ''
}
function setCookie(key: string, value: string, lifetime: number, secure: boolean) {
  return (
    key +
    '=' +
    value +
    '; HttpOnly; SameSite=Strict; Path=/; Max-Age=' +
    lifetime +
    (secure ? '; Secure' : '')
  )
}
function response(data: unknown, status = 200, token?: string) {
  const headers = new Headers({
    'Cache-Control': 'private, no-store',
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
  })
  if (token) headers.set('Set-Cookie', token)
  return Response.json(data, { status, headers })
}
const error = (message: string, status = 400) => response({ error: message }, status)
const random = () => asHex(crypto.getRandomValues(new Uint8Array(32)).buffer)
async function requestData(request: Request) {
  if (!request.headers.get('content-type')?.toLowerCase().startsWith('application/json')) return null
  if (Number(request.headers.get('content-length')) > maxBytes) return null
  const stream = request.body?.getReader()
  if (!stream) return null
  const decoder = new TextDecoder()
  let size = 0,
    text = ''
  while (true) {
    const { done, value } = await stream.read()
    if (done) break
    size += value.length
    if (size > maxBytes) {
      await stream.cancel()
      return null
    }
    text += decoder.decode(value, { stream: true })
  }
  try {
    return JSON.parse(text + decoder.decode())
  } catch {
    return null
  }
}

export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const u = new URL(request.url),
      path = u.pathname,
      method = request.method
    if (!path.startsWith('/api/') && !path.startsWith('/agents/')) return env.ASSETS.fetch(request)
    const secure = u.protocol === 'https:'
    const site = request.headers.get('sec-fetch-site')
    const origin = request.headers.get('Origin')
    if ((origin && origin !== u.origin) || (site && site !== 'same-origin' && site !== 'none'))
      return error('Use this site to access the log.', 403)
    if (method !== 'GET' && origin !== u.origin)
      return error('This request needs a matching origin.', 403)
    const chatToken = cookie(request, 'rb_chat')
    if (path === '/api/session' && method === 'GET') {
      const session = chatToken || random()
      return response(
        { room: await digest('chat:' + session), inference: !!env.AI },
        200,
        setCookie('rb_chat', session, 7 * 24 * hour, secure),
      )
    }
    if (path.startsWith('/agents/')) {
      if (!chatToken || method !== 'GET') return error('Chat session unavailable.', 403)
      const room = await digest('chat:' + chatToken)
      const base = '/agents/roadbook-chat/' + room
      const ws = request.headers.get('Upgrade')?.toLowerCase() === 'websocket'
      if (ws ? origin !== u.origin || path !== base : path !== base + '/get-messages')
        return error('Chat session unavailable.', 403)
      // Route to the current preview's SQLite-backed namespace. Only a
      // server-derived name can be forwarded, and no cookie enters the agent.
      const forwarded = new Request(request)
      forwarded.headers.delete('cookie')
      forwarded.headers.delete('authorization')
      forwarded.headers.delete('x-agents-lifecycle-props')
      const routed = await ctx.exports.RoadbookChat.getByName(room).fetch(forwarded)
      if (ws) return routed
      const res = new Response(routed.body, routed)
      res.headers.set('Cache-Control', 'private, no-store')
      return res
    }
    const db = ledger(ctx)
    const token = cookie(request, 'rb_owner')
    // Only the local development runtime may edit without an owner file.
    const local =
      env.LOCAL_DEV === 'true' && !secure && ['127.0.0.1', 'localhost', '[::1]'].includes(u.hostname)
    const editor = async () => local || (!!token && (await db.hasSession(await digest(token))))
    if (path === '/api/login' && method === 'POST') {
      const body = await requestData(request)
      if (
        !env.EDITOR_DIGEST ||
        typeof body?.key !== 'string' ||
        body.key.length !== 64 ||
        !crypto.subtle.timingSafeEqual(encode(await digest(body.key)), encode(env.EDITOR_DIGEST))
      )
        return error('Choose the owner key created for this site.', 403)
      const next = random()
      await db.createSession(await digest(next), Date.now() + ownerLifetime * 1000)
      return response({ owner: true }, 200, setCookie('rb_owner', next, ownerLifetime, secure))
    }
    if (path === '/api/logout' && method === 'POST') {
      if (token) await db.revoke(await digest(token))
      return response({ owner: false }, 200, setCookie('rb_owner', '', 0, secure))
    }
    if (path === '/api/book' && method === 'GET') {
      const [data, owner] = await Promise.all([db.snapshot(), editor()])
      return response({ ...data, owner, local })
    }
    if (path === '/api/book' && method === 'PUT') {
      if (!(await editor())) return error('Enable owner editing in Settings to save changes.', 403)
      const payload = mutation.safeParse(await requestData(request))
      if (!payload.success)
        return error('Check the dates, mileage, part details and note lengths in these records.')
      const { version, ...book } = payload.data
      try {
        checkPublicBook(book)
      } catch {
        return error('Remove vehicle identifiers, email addresses and private report links.')
      }
      const next = await db.save(book, version)
      if (!next) return error('Another tab changed the service log. Reload before saving again.', 409)
      return response({ version: next })
    }
    const action = path.match(/^\/api\/reminders\/(status|enable|disable|test)$/)?.[1]
    if (action && method === 'POST') {
      if (!(await editor())) return error('Enable owner editing in Settings to manage reminders.', 403)
      const input = reminderRequest.safeParse(await requestData(request))
      if (!input.success) return error('This browser’s notification service isn’t supported.')
      const { endpoint, keys } = input.data
      const agent = ctx.exports.ReminderAgent.getByName('forester')
      if (action === 'status') return response(await agent.status(endpoint))
      if (!endpoint) return error('Turn reminders on in this browser first.')
      if (action === 'disable') return response(await agent.disable(endpoint))
      if (action === 'test')
        return (await agent.sendTest(endpoint))
          ? response({ sent: true })
          : error('The notification service didn’t accept the test. Turn reminders off and on again.', 502)
      const status = keys && (await agent.enable({ endpoint, keys }))
      return status ? response(status) : error('Turn reminders off on another device first.')
    }
    return error('Not found.', 404)
  },
} satisfies ExportedHandler<Env>
