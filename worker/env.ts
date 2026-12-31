declare global {
  namespace Cloudflare {
    interface GlobalProps {
      mainModule: typeof import('./index')
      durableNamespaces: 'RoadbookChat' | 'RoadbookLedger' | 'ReminderAgent'
    }
  }
}
export type Env = {
  ASSETS: Fetcher
  EDITOR_DIGEST?: string
  AI?: Ai
  LOCAL_DEV?: string
}
