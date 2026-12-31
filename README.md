<img src="assets/icon.svg" width="64" height="64" alt="">

# Forester Roadbook

[Explore the 2020 Forester](https://subaru.lucasarango.space/#vehicle) in Three.js, open panels, separate components, and check the service history for a selected part. The maintenance guide tracks time and mileage. Ask streams answers grounded in saved visits.

Use the Node.js version in `.node-version` and the pnpm version pinned in `package.json`.

- Run `pnpm install` and `pnpm run dev` for the Portless URL of the Cloudflare development server with local SQLite.
- Run `pnpm run dev:browser` for the browser-only viewer and local log.
- Run `pnpm run lint`, `pnpm run check`, `pnpm test` and `pnpm run build` to check the TypeScript, model, log and Worker bundle.
- With an authenticated Cloudflare CLI, `pnpm run deploy:preview` publishes the garage preview and `pnpm run deploy` updates production.

## Service history

The hosted log uses a SQLite-backed Durable Object. Visitors can read dates, mileage, work performed, costs, settings and notes. The owner can import a CARFAX service history PDF, review the parsed records and edit the log. Keep vehicle identifiers and personal information out of notes. Original documents stay in the importing browser. Use **Settings → Data** to export a backup including local originals.

The deployment script creates a private owner key on the deploying computer on first use. Keep it backed up and use the same key when deploying again. Only its verifier is sent to Cloudflare. Never commit the key or a private backup.

## Vehicle

The repository includes the [editable Blender scene](model/Forester.blend), [web asset](public/model/forester.glb) and [modeling scripts](model/build.py). See [measurements and model review](docs/model-review.md) for Subaru sources, reconstruction assumptions, photo alignment and export instructions.
