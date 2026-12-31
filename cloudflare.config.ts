import { bindings, defineConfig, exports } from 'cf/config'

export default defineConfig(({ isPreview, mode }) => ({
  worker: {
    name: 'forester-roadbook',
    entrypoint: './worker/index.ts',
    ...(!isPreview
      ? { domains: ['subaru.lucasarango.space'], workersDev: true, previewUrls: true }
      : {}),
    compatibilityDate: '2026-12-24',
    compatibilityFlags: ['nodejs_compat'],
    assets: {
      runWorkerFirst: ['/api/*', '/agents/*'],
      notFoundHandling: 'single-page-application',
    },
    exports: {
      RoadbookLedger: exports.durableObject({ storage: 'sqlite' }),
      RoadbookChat: exports.durableObject({ storage: 'sqlite' }),
      ReminderAgent: exports.durableObject({ storage: 'sqlite' }),
    },
    env: {
      ASSETS: bindings.assets(),
      // Preview exports resolve inside the preview's namespace via ctx.exports.
      // No database, Agent or service is shared with a production deployment.
      ...(isPreview || mode === 'production'
        ? { AI: bindings.ai(), EDITOR_DIGEST: bindings.secret() }
        : {}),
      ...(mode === 'development' && !isPreview ? { LOCAL_DEV: bindings.text('true') } : {}),
    },
  },
}))
