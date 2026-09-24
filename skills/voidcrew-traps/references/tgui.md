# tgui traps

Failures at the boundary between DM `ui_*` procs and the React interfaces. Upstream interfaces live in `tgui/packages/tgui/interfaces/`, Voidcrew's in `tgui/packages/voidcrew_tgui/interfaces/`. The rules file already covers the bare-`&&` "0" rule and the static-catalog rule; this file holds the detail.

## Data between DM and React

### The stray "0" checker, and why nothing else catches it
Biome has no rule for a leaked `0` render, and its plugin system cannot express one, so `bun run tgui:lint` passes code that prints "0". The repo's checker is `tgui/lint/check-leaked-render.mjs`: pass file paths to check what you touched, or run `bun run tgui:lint-render` from `tgui/` to scan everything. The full scan reports a large upstream backlog; fix only Voidcrew files and files you changed. The zero shows only in the state where the flag is off, which is why it survives review. `.length` guards leak the same way on an empty list.
Where: `tgui/lint/check-leaked-render.mjs`, `tgui/package.json`.

### `ui_data()` keys are untyped strings, and a spelling drift reads as "off" forever
`ui_data()` builds a plain assoc list. Nothing checks its keys against the TSX `Data` type: DM compiles, `tsc` is satisfied because the type says the key exists, and Biome is silent. A key sent as `ID_required` and read as `id_required` arrives as `undefined`, which is falsy, so the UI shows the off or empty branch while the backend does the opposite. When a control looks stuck or a flag never turns on, diff the literal key strings on both sides before debugging logic. Upstream sometimes uses SCREAMING or mixed-case keys; those are the ones that drift.
Where: any `ui_data()` and its matching `.tsx`.

### `ui_data()` is resent to every viewer every 0.9 seconds
SStgui runs with `wait = 9`, and `ui_data()` is rebuilt and pushed to each open window on every run, plus after every `ui_act` and shared-state change (search boxes, tabs). `ui_static_data()` is sent on open and again only when you call `update_static_data*`. A big catalog in `ui_data()` costs hundreds of KiB per second per viewer. On localhost this is invisible; remote players feel it as general input lag, because the UI traffic shares the connection that carries their input. Rules:
- Anything that does not change between ticks goes in `ui_static_data()`.
- After moving data to static, a mid-round change must call `update_static_data_for_all_viewers()`, not `update_static_data(user)`, or other viewers keep the old copy.
- The client merges static data into state and keeps the same object reference across partial updates. Wrap `Object.values(data.catalog)` and similar in `useMemo` keyed on `data.catalog`, or every downstream memo recomputes each tick anyway.
Where: `code/controllers/subsystem/tgui.dm`, `code/modules/tgui/tgui.dm` (`get_payload`), `code/modules/tgui/external.dm`.

### A runtime in `ui_static_data()` or `ui_data()` means the window never opens
If either proc runtimes during `ui.open()`, the player sees nothing at all: no window, no message. The only trace is in the runtime log. When "the UI won't open", check the runtime log for the machine's `ui_*` procs first.
Where: any `ui_interact()` path.

### Research machines can start with no techweb, and upstream UIs assume one
This fork sets `no_default_techweb_link` to TRUE, so `CONNECT_TO_RND_SERVER_ROUNDSTART` only links a machine when a reachable ship server exists and otherwise leaves the techweb null until someone multitools it. Upstream `ui_static_data()`, `ui_data()` and `ui_act()` walk `techweb.researched_designs` without a null check, runtime, and the window silently never opens. Every machine ported from tg will arrive with this bug. Add a Voidcrew edit that null-guards the UI procs and joins `techweb.connected_machines` (with a matching `unsync_research_servers()` override), so a destroyed server unlinks it. Modular-computer apps already guard; standalone machines are the risk.
Where: `voidcrew/edits/config.dm`, `code/__DEFINES/research.dm`, `voidcrew/modules/research/edits/component_printer.dm` (template).

### `ui.close()` runs `ui_close()` immediately, so a tracked `ui_user` is already null afterwards
`/datum/tgui/close()` calls `src_object.ui_close(user)` synchronously. If your `ui_close()` clears a `ui_user` var, any `do_thing(ui_user)` after `ui.close()` passes null. Capture the mob in a local before closing. Better, stop tracking a user var: take `ui.user` from the `ui_act(action, params, datum/tgui/ui, datum/ui_state/state)` signature, which also stays correct with several viewers.
Where: `code/modules/tgui/tgui.dm` (`close`).

### A pod's occupant cannot use its UI by default
See `controls_inside` and `GLOB.notcontained_state` in `tg-apis.md`: sleepers, cryo cells and similar close their UI for anyone inside unless configured otherwise.
Where: `code/modules/tgui/states/notcontained.dm`.

## ByondUi map popups

### Reusing one map id across opens gives a black panel on reopen
When a tgui window closes, `terminate_byondui_elements()` destroys each native map control by name (`winset(..., parent="")`). Closed windows are suspended and pooled, not destroyed, so a reopened interface can reconcile the old React tree. The `ByondUi` component only creates its control on mount, so the control killed at close is never recreated and the panel stays black. Later, when the stale pooled window is recycled, its unmount can destroy a live control with the same name in another window. Give every open its own map key from a serial counter, not `REF()` (refs are reused right after qdel), put `key={mapName}` on the `ByondUi` element so React remounts it, and qdel the per-open map view in `ui_close()`. Upstream camera, records and mecha interfaces still use constant ids and share this latent bug; leave them alone unless you are fixing it.
Where: `code/modules/tgui/tgui.dm` (`close`, `terminate_byondui_elements`), `tgui/packages/tgui/renderer.ts` (suspend), `code/_onclick/hud/map_popups.dm`.

### Other known causes of a black or mis-framed map popup
Map popups fail for several independent reasons at once, and fixing one often looks like it did nothing. Check each:
- `show_hud()` calls `client.clear_screen()` on every body-position change (lying down, relog), which strips popup screen objects. Set `clear_with_screen = FALSE` on the popup's view and its background.
- A popup map needs a bounds rectangle: register an `/atom/movable/screen/background` and call `fill_rect()` on it, as the camera console (15x15), gateway (3x3) and MMI view (5x5) do.
- Scale with the control's `zoom` param, not with `transform.Scale()` on the shown appearance. BYOND allocates the map from untransformed bounds and clips the overflow. The mecha console (one object at tile 1,1, `zoom: 5`) is the working precedent. `letterbox` does nothing when `zoom` is not 0.
- The control measures its box once, when it mounts. A reopened window renders its first frame parked at 1x1, so a percent-sized control can lock in a bad size. Mount the `ByondUi` after the window has settled, or register the map from a client-sent "mounted" action as the records consoles effectively do with their `setTimeout`.
- A mob preview wearing emissive or glowing overlays can wake the popup's lighting planes and multiply the view to black. For body previews, hide the lighting-family plane masters in the popup's plane group. Camera popups want lighting; leave them lit.
Where: `code/modules/client/client_procs.dm` (`clear_screen`), `code/_onclick/hud/screen_objects.dm`, `code/game/machinery/computer/camera.dm`, `code/modules/vehicles/mecha/mecha_ui.dm`, `tgui/packages/tgui/interfaces/Mecha/index.tsx`, `tgui/packages/tgui/interfaces/MedicalRecords/RecordTabs.tsx`.
