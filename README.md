<img src="assets/icon.svg" width="64" height="64" alt="">

# Forester Roadbook

[Explore the 2020 Forester](https://subaru.lucasarango.space/#vehicle) in Three.js, open panels, separate components, and check the service history for a selected part. The maintenance guide tracks time and mileage. Ask streams answers grounded in saved visits.

Use the Node.js version in `.node-version` and the pnpm version pinned in `package.json`.

- Run `pnpm install` and `pnpm run dev` for the Cloudflare development server with local SQLite.
- Run `pnpm run dev:browser` for the browser-only viewer and local log.
- Run `pnpm run check`, `pnpm test` and `pnpm run build` to check the TypeScript, model, log and Worker bundle.
- With an authenticated Cloudflare CLI, `pnpm run deploy:preview` publishes the garage preview and `pnpm run deploy` updates production.

## Service history

The hosted log uses a SQLite-backed Durable Object. Visitors can read dates, mileage, work performed, costs, settings and notes. The owner can import a CARFAX service history PDF, review the parsed records and edit the log. Keep vehicle identifiers and personal information out of notes. Original documents stay in the importing browser. Use **Settings → Data** to export a backup including local originals.

The deployment script creates a private owner key on the deploying computer on first use. Keep it backed up and use the same key when deploying again. Only its verifier is sent to Cloudflare. Never commit the key or a private backup.

## Plan and quotes

**Plan** groups Subaru's intervals by mileage stop, checks each item against the log and estimates dates from the last 18 months of odometer readings. Estimates never mark work as due. A stop can be added to a calendar.

Selected work becomes a short request for [Haggle Bells](https://github.com/aranlucas/haggle-bells). Copy it, paste it into a new Live request and approve the calls there. Enter the totals back in the plan to compare quotes for the same work and log the visit. Quotes stay in the browser. They are not part of the shared log or backups.

## Reminders

A `ReminderAgent` Durable Object wakes every day at 17:00 UTC, reads the current log and estimates service dates from yearly mileage. It sends a notification a month and a week before each mileage stop, monthly while recorded work is overdue, and when the last dated reading is three months old. It sends at most one a day.

The owner turns this on for each browser under **Plan → Reminders**. On iPhone and iPad, add Roadbook to the Home Screen and open it from there first. The agent creates and keeps its own Web Push keys, so there is nothing to configure. It stops waking when the last device is turned off.

## Vehicle

The repository includes the [editable Blender scene](model/Forester.blend), [web asset](public/model/forester.glb) and [modeling scripts](model/build.py). See [measurements and model review](docs/model-review.md) for Subaru sources, reconstruction assumptions, photo alignment and export instructions.
