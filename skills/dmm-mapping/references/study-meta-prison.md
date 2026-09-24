# Study: MetaStation Permanent Prison — the Self-Contained Living Enclave

Source region: 32x31, `/area/station/security/prison*` + execution/transfer wings, MetaStation.
Why it matters: this is TG's canonical *sealed habitat where people actually live* — sleep, eat,
wash, work, farm — behind layered access control. Direct template for hermit dwellings, cult
compounds, and survivor enclaves in voidcrew ruins. Everything below is verified from the .dmm.

## 1. Overall anatomy

A central white-floored corridor (L-shaped) with red trim connects every sub-room; living
functions branch off it. No room is reachable except through the corridor, and the corridor
itself has exactly two exits, both security-gated. Room sizes are tiny: cells 1x2, showers 3x3,
garden 5x6, mess ~8x5, workshop 3x4. The whole living enclave fits in ~20x18 — small rooms feel
lived-in, big rooms feel institutional.

## 2. Minimal living cell recipe (1 wide x 2-3 deep)

- Bed tile: `/obj/structure/bed` + `/obj/item/bedsheet/red` + (station only) `/obj/effect/landmark/start/prisoner`, on `/turf/open/floor/iron/dark`
- Toilet tile: `/obj/structure/toilet/greyscale{dir = 8}` (dir faces away from wall), same dark iron
- Utility tile: `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir = 4}` or scrubber, `/obj/machinery/light/small/directional/south`
- Door: `/obj/machinery/door/airlock/grunge{name = "Cell 2"}` on `/turf/open/floor/iron/dark` — grunge airlock = worn/civilian interior door, the enclave's signature
- Front wall of each cell is a window strip: `/obj/effect/spawner/structure/window/reinforced` + `/obj/structure/cable` on `/turf/open/floor/plating` (key `rxL`) so cells are observable
- Personality version (isolation cell): white iron + `/obj/effect/turf_decal/tile/red/fourcorners`, `/obj/item/toy/plush/beeplushie{desc = "..."; name = "Therabee"}`, wall flasher `/obj/machinery/flasher/directional/north{id = "IsolationFlash"}` paired with a remote `/obj/machinery/button/flasher{id = "IsolationFlash"; pixel_x = -23; pixel_y = 8}` outside

## 3. Communal mess recipe

Floor language: `/turf/open/floor/iron/white` + `/obj/effect/turf_decal/tile/red/opposingcorners` on EVERY mess tile — one repeated decal instantly zones the room.
- Serving line (kitchen/diner divider): `/obj/structure/table/reinforced` + `/obj/structure/reagent_dispensers/servingdish`; pass-through gap is `/obj/machinery/door/window/left/directional/south{name = "Permabrig Kitchen"}`; flanking tiles use `/obj/structure/window/spawner/directional/south` ON the table tiles — a counter you can see and pass food over but not walk through
- Kitchen side: `/obj/structure/sink/kitchen/directional/south`, `/obj/machinery/microwave` on `/obj/structure/table`, condiments table (`saltshaker`/`peppermill`/`enzyme` with small pixel offsets, `/obj/item/book/manual/chef_recipes`)
- Bulk stores as crates, not machines: `/obj/structure/closet/crate` + many `/obj/item/reagent_containers/cup/bowl`, `/obj/item/kitchen/fork/plastic`, `/obj/item/storage/bag/tray/cafeteria`; a second crate with `/obj/item/food/breadslice/plain`, `/obj/item/food/grown/potato`, `/obj/item/food/grown/onion` — raw staples imply ongoing cooking
- Diner side: plain `/obj/structure/table` + `/obj/structure/chair` rows, `/obj/machinery/vending/sustenance` and `/obj/machinery/vending/cola/red`
- Entry: `/obj/machinery/door/airlock/public/glass{name = "Prison Cafeteria"}` + `/obj/machinery/door/firedoor` — interior public doors are unlocked glass; only the perimeter is secured

## 4. Internal garden / farm recipe

Two-layer floor trick: planted tiles are `/turf/open/floor/grass` carrying `/obj/machinery/hydroponics/soil`; the walkway ring around them is `/turf/open/floor/iron` with `/obj/effect/turf_decal/trimline/green/filled/line` (dir per edge, corners with dir 5/9/10/6) — green trim = agriculture zone.
- Soil plots: `/obj/machinery/hydroponics/soil` + `/obj/effect/decal/cleanable/dirt`, tools dropped loose on the plots: `/obj/item/cultivator`, `/obj/item/shovel/spade`, `/obj/item/plant_analyzer`
- Water source (no plumbing needed): `/obj/structure/water_source/puddle` + `/obj/item/reagent_containers/cup/watering_can` on a grass tile
- Processing corner: `/obj/machinery/biogenerator`, `/obj/machinery/seed_extractor`
- Supplies: `/obj/structure/closet/crate/hydroponics` + `/obj/item/paper/guides/jobs/hydroponics` + `/obj/effect/spawner/random/food_or_drink/seed{spawn_all_loot = 1; spawn_random_offset = 1}`
- Perimeter is normal-window glass to the corridor side (`/obj/effect/spawner/structure/window` key `ozR`), r_wall to space — the garden is a visible amenity
- Door: `/obj/machinery/door/airlock/grunge{name = "Prison Forestry"}` + firedoor, no access helper — free access from inside

## 5. Shower / hygiene block (3x3 + laundry annex)

- Whole room `/turf/open/floor/iron/freezer` (white tile look, slip-resistant flavor) inside plain `/turf/closed/wall`
- One shower per tile along a wall: `/obj/machinery/shower/directional/west` (or east) — 3-4 heads
- Scatter flavor: `/obj/effect/spawner/random/trash/soap{spawn_scatter_radius = 1}`
- `/obj/machinery/door/airlock{name = "Prison Showers"}` — plain airlock, privacy not security
- Laundry lives just outside on `/turf/open/floor/iron/cafeteria` + `/obj/effect/turf_decal/tile/blue/opposingcorners{dir = 1}` (blue = wet zone): 2x `/obj/machinery/washing_machine`, `/obj/structure/bedsheetbin` on a table, `/obj/structure/closet/crate/trashcart/laundry` stuffed with `/obj/item/clothing/under/rank/prisoner` x4, behind a `/obj/structure/window/reinforced/spawner/directional/north` counter

## 6. Visitation divider — talking through glass

Three-tile wall slot, all in a row (keys `ilR`/`uTa`/`sUH`):
- Outer tiles: `/obj/structure/table` + `/obj/machinery/door/window/left/directional/east` (right/ on the other) + `/obj/machinery/door/poddoor/shutters{dir = 4; id = "visitation"; name = "Visitation Shutters"}`
- Center tile: `/obj/effect/spawner/structure/window/reinforced` + cable + same shutter
- Each side gets `/obj/structure/chair/stool/directional/*` facing the glass, with `/obj/effect/turf_decal/trimline/red/warning` marking the no-cross line
- Guard-side controls stacked on one wall tile: `/obj/machinery/button/door/directional/north{id = "visitation"; name = "Visitation Shutters"; pixel_x = 6; req_access = list("brig")}` + `/obj/machinery/button/flasher{id = "visitorflash"; pixel_x = -6; pixel_y = 24}`; the flasher itself is `/obj/machinery/flasher/directional/north{id = "visitorflash"}` over the prisoner stool
- Visitor side entered via `/obj/machinery/door/airlock/public/glass{name = "Visitation"}` (public!), prisoner side via the corridor — the divider, not the doors, is the security boundary

## 7. Layered access control (outside → inside)

1. Public/visitor skin: `airlock/public/glass` doors, anyone can reach the glass
2. Staff shell: `/obj/machinery/door/airlock/security/glass{name = "Prison Wing"}` + `/obj/effect/mapping_helpers/airlock/access/all/security/general` + `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi{cycle_id = "perma-entrance"}` — TWO in series form an internal airlock lock; cyclelink makes them interlock
3. Lockdown layer: `/obj/machinery/door/poddoor/preopen{id = "Prison Gate"; name = "Security Blast Door"}` + `/obj/effect/turf_decal/delivery` on the same tiles; windows get `/obj/machinery/door/poddoor/shutters/preopen{dir = 4; id = "PermaLockdown"}`; triggers: `/obj/machinery/button/door/directional/east{id = "Prison Gate"; name = "Prison Wing Lockdown"; req_access = list("brig"); pixel_x = 26; pixel_y = 5}` and a `"PermaLockdown"` "Panic Button"
4. Interior freedom: past the shell, doors are grunge/plain/public — inhabitants roam freely
5. One-way goods/person inlet: `/obj/machinery/disposal/delivery_chute{dir = 4; name = "Prisoner Transfer"}` + `/obj/structure/plasticflaps/opaque` piped to `/obj/structure/disposaloutlet{dir = 8; name = "Prisoner Delivery"}` inside — enter without opening any door. Great for ruin flavor.
6. Bolt-controlled special room: `/obj/machinery/door/airlock/security{aiControlDisabled = 1; id_tag = "prisonereducation"; ...}` + remote `/obj/machinery/button/door/directional/south{id = "prisonereducation"; name = "Door Bolt Control"; normaldoorcontrol = 1; specialfunctions = 4}`

## 8. Flooring & decal language (zone at a glance)

| Zone | Turf | Decal |
|---|---|---|
| Secure corridor | `iron/white` | `turf_decal/trimline/red/filled/line` (+corner) hugging walls |
| Mess | `iron/white` | `tile/red/opposingcorners` |
| Cells / staff rooms | `iron/dark` | none / `tile/neutral/fourcorners` (staff) |
| Yard/commons | `iron` | `stripes/white/line` court markings; `iron/dark/side{dir}` + `/corner` as jogging-track border |
| Garden walkway | `iron` | `trimline/green/filled/line` |
| Garden beds | `floor/grass` | `decal/cleanable/dirt` |
| Showers | `iron/freezer` | none |
| Laundry | `iron/cafeteria` | `tile/blue/opposingcorners{dir = 1}` |
| Medical/sanitarium | `iron/white` | `trimline/blue/filled/line` |
| Danger thresholds | `plating` / `iron/dark` | `stripes/line`, `caution`, `delivery` under blast doors |

Grime pass: sprinkle `/obj/effect/decal/cleanable/dirt` on high-traffic commons/garden tiles only — clean cells + dirty commons reads as "lived in, minimally maintained".

## 9. Wall gear & lighting mood

Per room, on walls (all `directional/<dir>`): one `/obj/machinery/power/apc/auto_name/directional/*`, one `/obj/machinery/airalarm`, one `/obj/machinery/firealarm`, one `/obj/machinery/light_switch`, one `/obj/item/radio/intercom/prison` (subtype = restricted freq; use plain `/obj/item/radio/intercom` for normal), cameras `/obj/machinery/camera/directional/west{c_tag = "Prison Cafeteria"; network = list("ss13","prison")}`.
Lighting grammar: big rooms `/obj/machinery/light/directional/*`; cells, showers, garden, closets `/obj/machinery/light/small/directional/*`; clinical/execution `/obj/machinery/light/cold/directional/*`; derelict corners `/obj/machinery/light/small/dim/directional/west` (used in the mouse closet, with `/mob/living/basic/mouse/brown/tom`).

## 10. Infrastructure (every habitable tile's hidden layer)

- Power spine: `/obj/structure/cable` chains room APC → corridor; windows/doors carry cable through on plating
- Atmos: parallel `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4` + `.../scrubbers/hidden/layer2` down every corridor; each room gets >=1 `/obj/machinery/atmospherics/components/unary/vent_pump/on/layer4{dir}` and >=1 `.../vent_scrubber/on/layer2{dir}`
- Walls: `/turf/closed/wall` between interior rooms, `/turf/closed/wall/r_wall` on the outer envelope, `/turf/closed/wall/mineral/plastitanium` for the execution hard-cell
- Trash flow: `/obj/structure/disposalpipe/segment{dir}` under corridor + `/obj/machinery/disposal/delivery_chute`; laundry/trash carts as physical fallback

## 11. Life texture (what makes it believable, all verified)

Tables with `/obj/item/instrument/harmonica`, `/obj/item/storage/dice`, `/obj/effect/spawner/random/entertainment/deck` and `/arcade`; `/obj/structure/bookcase/random` + `/obj/machinery/computer/libraryconsole/bookmanagement`; `/obj/structure/weightmachine/weightlifter`, `/obj/structure/punching_bag` on `turf_decal/bot`, `/obj/structure/hoop{dir = 8}` + loose `/obj/item/toy/basketball`; work room earns keep: 2x `/obj/machinery/plate_press` + crates of `/obj/item/stack/license_plates/empty/fifty` + `/obj/item/stack/sheet/cardboard{amount = 14}`; contraband seeded where inhabitants would hide it — `/obj/effect/spawner/random/contraband/prison` inside the laundry cart, trash cart, hydro crate, and workshop crate.

## 12. Minimal viable enclave checklist

A believable sealed dwelling needs, per resident group:
- [ ] Sleep: bed + bedsheet per person, behind a door (grunge airlock), small light
- [ ] Sanitation: toilet per 1-2 beds; >=1 shower tile (freezer floor); a sink
- [ ] Food: table+chairs, food prep surface (microwave/table), raw-staples crate, water source
- [ ] Food production OR big stockpile: 3+ hydroponics/soil on grass + watering can + seeds
- [ ] Work/purpose: one machine or craft corner that explains what they DO all day
- [ ] Leisure: 2-3 of {instrument, cards/dice, books, weights, hoop} — no leisure = warehouse, not home
- [ ] Storage: crates/lockers with spare clothes and tools; hidden stash spawner for spice
- [ ] Envelope: r_wall/secure skin outside, cheap walls + free-access doors inside; ONE controlled entrance (double door or blast-gated), optionally one sneaky inlet (chute/maint door)
- [ ] Utilities: APC + cable, vent + scrubber per room, air alarm, lights sized to room
- [ ] Zoning: distinct turf+decal combo per function (sec. 8) so the map reads without labels
