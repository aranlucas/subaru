---
name: verify
description: Verify Forester Roadbook after changes to the vehicle model, viewer, service history or Worker. Use for local builds and a browser-only smoke test.
---

# Verify Forester Roadbook

Use the root `.node-version` and pinned pnpm. Keep the check local and use fictional maintenance records.

1. Run `pnpm install --frozen-lockfile`, `pnpm run lint`, `pnpm run check` and `pnpm test`. Check the Node model and log tests as well as the Vitest results. For Worker changes, also run `pnpm run build`.
2. Run `pnpm run build:browser`, then `pnpm run dev:browser --host 127.0.0.1 --port 0`. Open the printed loopback URL in a fresh browser profile with WebGL.
3. Orbit the loaded car, open and close a door, then separate and reassemble the parts. Look for misplaced windows, disconnected panels or missing materials.
4. In the browser-only service log, record a fictional oil change, reload and verify the date and mileage. Check that the entry stays local. Avoid the hosted log, owner keys and deployment commands.
5. Stop Vite and discard the profile. Report each suite and the viewer and log checks separately, including any checks blocked by missing WebGL.
