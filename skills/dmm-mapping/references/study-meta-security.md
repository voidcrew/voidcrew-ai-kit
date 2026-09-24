# Study: MetaStation Security Wing (brig, armory, courtroom, det office)

Source: 43x43 crop of MetaStation around `/area/station/security/*`. All typepaths below are
verified literals from the .dmm. Useful for: outpost security posts, ship brig rooms, guard
posts in ruins, any "authority" room that needs to read as sec at a glance.

## The red/sec decal language (read this first)

Security rooms are keyed by *which red* is on the floor:

- Officer/public sec space (`iron` floor): `/obj/effect/turf_decal/trimline/red/filled/line{dir=X}`
  hugging the walls, `/obj/effect/turf_decal/trimline/red/filled/corner` at turns. This is the
  workhorse — brig hallway, sec office, processing.
- Warden/control space: same trimline but `dark_red` — `/obj/effect/turf_decal/trimline/dark_red/filled/line`.
  One-word tonal shift that says "inner sanctum" without changing floor type.
- Armory/secure storage: `/turf/open/floor/iron/dark` + `/obj/effect/turf_decal/tile/blue/half/contrasted{dir=X}`
  under each storage rack (blue = defensive gear rows) and `/obj/effect/turf_decal/tile/red/half/contrasted{dir=8}`
  under weapon racks. Equipment tiles get `/obj/effect/turf_decal/tile/neutral/fourcorners`.
- Sec medical: `/turf/open/floor/iron/white` + `trimline/blue/filled` border. Prison: dirty iron +
  `/obj/effect/turf_decal/stripes/white/line` + liberal `/obj/effect/decal/cleanable/dirt`.
- Furniture accents anywhere: `tile/red/half/contrasted` under chairs/tables facing the room,
  `tile/red/anticorner/contrasted{dir}` at desk corners.
- Under any poddoor/shutter: `/obj/effect/turf_decal/delivery`. Mech/cargo shutters add
  `/obj/effect/turf_decal/caution/stand_clear{dir}` + `/obj/effect/turf_decal/box`.
- `/obj/effect/turf_decal/box/red` under suit storage units; `/obj/effect/turf_decal/bot` under
  bot parking and equipment-spawn landmarks.
- Hallway *outside* sec gets `/obj/effect/turf_decal/tile/red{dir}` edge tiles — the department
  bleeds one tile of color into the corridor.

## Brig cell recipe (Cells 1-3, each 2x2 + door tile)

Per cell, four ingredients share an `id` string ("Cell 1" etc.):

1. Door: `/obj/machinery/door/window/brigdoor/security/cell/left/directional/south{id="Cell 1"; name="Cell 1"}`
   — a windoor, not a full airlock, sitting on the hallway trimline (`trimline/red/filled/line` on the door tile).
2. Timer readout on the *hallway* side, wall-mounted by pixel offset:
   `/obj/machinery/status_display/door_timer{id="Cell 1"; name="Cell 1"; pixel_y=-32}`
   (corner placement uses `pixel_x=32; pixel_y=-32`). Offset of ±32 = "on the adjacent wall".
3. Interior flasher, mounted low on the side wall: `/obj/machinery/flasher/directional/west{id="Cell 3"; pixel_y=-22}`.
4. Locker keyed to the cell: `/obj/structure/closet/secure_closet/brig{id="Cell 2"; name="Cell 2 locker"}`.

Interior kit: `/obj/structure/bed` + `/obj/item/bedsheet`, a dirt decal or two, `light/small`.
Exterior cell windows are `/obj/effect/spawner/structure/window/reinforced` on plating with
`/obj/machinery/door/poddoor/preopen{id="Secure Gate"; name="Brig Shutters"}` so the warden can blind them.

Flasher/door buttons cluster at staffed positions, never in the cells:
`/obj/machinery/button/flasher{id="secentranceflasher"; name="Brig Entrance Flasher"; pixel_x=-6; pixel_y=-38; req_access=list("security")}`
— two buttons per tile via ±6 pixel_x is the standard bank layout.

Holding cell variant: wider windoor `/obj/machinery/door/window/brigdoor/security/holding/left/directional/south{id="Holding Cell"}`,
interior gets chairs + `/obj/machinery/flasher/directional/east{id="holdingflash"}` and a
restraint bed (`/obj/structure/bed` + straight_jacket + blindfold + muzzle items stacked on it).

## Front desk / processing funnel

Entrance is a two-door interlock, both glass sec airlocks sharing a cycle id:
- Outer: `/obj/machinery/door/airlock/security/glass{id_tag="outerbrig"; name="Brig"}` +
  `/obj/machinery/scanner_gate/preset_guns` on the same tile (weapons check *in the doorway*),
  + `/obj/machinery/flasher/directional/east{id="secentranceflasher"; pixel_y=-5}`.
- Inner: same but `id_tag="innerbrig"`. Both carry
  `/obj/effect/mapping_helpers/airlock/cyclelink_helper_multi{cycle_id="brig-entrance"}` and
  `/obj/effect/mapping_helpers/airlock/access/all/security/entrance`.
- Remote openers live on the warden-side table: `/obj/machinery/button/door{id="outerbrig"; normaldoorcontrol=1; pixel_x=6; pixel_y=7; req_access=list("security")}` (pair with `innerbrig` at `pixel_x=-6`).

Warden reception desk = one tile stacking FIVE things:
`/obj/structure/table/reinforced` + `/obj/machinery/door/window/right/directional/south{name="Reception Window"}`
(public side, no access) + `/obj/machinery/door/window/brigdoor/left/directional/north{name="Brig Control Desk"; req_access=list("armory")}`
(secure side) + `/obj/machinery/door/firedoor` + `/obj/machinery/door/poddoor/shutters/preopen{id="briglockdown"; name="Warden Desk Shutters"}`.
Donut box on top. This double-windoor sandwich is the canonical SS13 service window.

Warden's button bank (3 buttons, one tile): ids `"Secure Gate"` (cell windows, `specialfunctions=4`),
`"briglockdown"`, `"Prison Gate"` at pixel (−6,7), (6,7), (0,−3). Processing extras: gulag teleporter +
`/obj/machinery/computer/prisoner/gulag_teleporter_computer`, `/obj/machinery/gulag_item_reclaimer{pixel_y=24}`,
prisoner transfer chute `/obj/machinery/disposal/delivery_chute{dir=4; name="Prisoner Transfer"}` +
`/obj/structure/plasticflaps/opaque{name="Prisoner Transfer"}`.

## Armory pattern

- Shell: `/turf/closed/wall/r_wall` throughout (`/area/station/ai_monitored/security/armory`).
  Interior glass walls onto the gear room are covered by
  `/obj/machinery/door/poddoor/shutters/window{id="armory"; name="Armory Shutters"}` with the
  button inside (`/obj/machinery/button/door/directional/south{id="armory"; req_access=list("armory")}`).
- Stock = `/obj/structure/rack` + random spawners, never literal guns (loadout varies per round):
  `/obj/effect/spawner/random/armory/{e_gun,laser_gun,shotgun,disablers,riot_armor,bulletproof_armor,riot_helmet,bulletproof_helmet,riot_shield,dragnet,barrier_grenades}`.
  One exception rack of exotics placed literally (ionrifle, battle_rifle, temperature gun).
- Access layering, three rings: gear room doors take `access/all/security/brig` →
  "Secure Gear Storage" door takes `access/all/security/armory` → armory proper
  `/obj/machinery/door/airlock/security{name="Armory"}` + `access/all/security/armory` + cyclelink + delivery decal.
- Issue window mirrors the warden desk: reinforced table + `brigdoor/left/directional/north{name="Weapon Distribution"; req_access=list("armory")}` + plain `door/window/left/directional/south{name="Requests Window"}` + firedoor.
- Guardian: `/mob/living/simple_animal/bot/secbot/beepsky/armsky` on a `bot` decal. No turrets in
  the armory itself (turrets are AI-upload flavor: `/obj/machinery/porta_turret/ai{dir}`).
- Watchers: motion cameras, including one floating in space outside:
  `/obj/machinery/camera/motion/directional/south{c_tag="Armory - External"; use_power=0}` on `/turf/open/space/basic`.
- Details: `/obj/structure/secure_safe/directional/north{name="armory safe A"}`, contraband locker
  (`/obj/structure/closet/secure_closet{name="contraband locker"; req_access=list("armory")}` +
  `/obj/effect/spawner/random/contraband/armory`).

## Courtroom

Symmetry along the bench axis; roles are told through *named chairs* + colored corner decals:
- Judge: `/obj/structure/chair{name="Judge"}` ×3 on `tile/blue/anticorner/contrasted`.
- Prosecution: `/obj/structure/chair{dir=4; name="Prosecution"}` on `tile/red/anticorner/contrasted`.
- Defense: `/obj/structure/chair{dir=8; name="Defense"}` on `tile/green/anticorner/contrasted`; Bailiff chair too.
- Bench dressing: wood tables with `/obj/item/gavelblock` + `/obj/item/gavelhammer`, red/blue folders,
  space-law books, court intercom (`broadcasting=1; listening=0`).
- Gallery: rows of `/obj/structure/chair{dir=1}` on `iron/dark`, separated from the floor by plain
  (non-reinforced!) `/obj/effect/spawner/structure/window` — civilians look in, nothing secure here.
- Court cell in the corner: windoor `/obj/machinery/door/window/left/directional/south{name="Court Cell"; req_access=list("brig")}`
  plus a real airlock on the sec side (`/obj/machinery/door/airlock/security{name="Court Cell"}` + brig access).
- Public doors are `/obj/machinery/door/airlock/grunge{name="Courtroom"}` (worn civic feel) or
  public/glass with `access/any/security/court` + `access/any/security/general` (any-of list = multiple depts allowed).

## Detective office (noir kit — how one room gets personality)

Floors do the mood: `/turf/open/floor/iron/grimy` for the working office, `/turf/open/floor/carpet`
for the inner room. Then ~10 props, all small-item set dressing on wood:
- `/obj/structure/table/wood` + `/obj/item/flashlight/lamp/green{pixel_x=1; pixel_y=5}` (the banker's lamp),
  `/obj/item/taperecorder`, `/obj/item/storage/box/evidence`, `/obj/item/flashlight/seclite`,
  `/obj/item/storage/fancy/cigarettes`, `/obj/item/camera/detective`, `/obj/item/paper_bin/carbon` + `/obj/item/pen`.
- `/obj/structure/detectiveboard/directional/east` + `/obj/machinery/computer/security/wooden_tv{pixel_x=3; pixel_y=2}`
  on the same desk as the shutter button — the "stakeout corner".
- `/obj/machinery/door/poddoor/shutters/preopen{dir=1; id="detective_shutters"}` over every window,
  button `/obj/machinery/button/door/directional/north{id="detective_shutters"; req_access=list("detective")}`.
- Reception nook split off by interior glass: `/obj/structure/window/reinforced/spawner/directional/north`
  + `/obj/machinery/door/window/left/directional/north` + `/obj/structure/secure_safe/directional/west`.
- `/obj/machinery/vending/wardrobe/det_wardrobe`, `/obj/structure/filingcabinet`, `/obj/structure/closet/secure_closet/detective`.
Lesson: personality = floor swap + one signature lamp/board + consistent small-item pixel scatter. No custom types needed.

## Interrogation + observation pair

Two rooms divided by `/obj/effect/spawner/structure/window/reinforced/tinted` (one-way mirror stand-in).
- Interrogation side (`iron/dark` + `iron/grimy`): table + `/obj/item/taperecorder`, facing chairs
  (`dir=4` vs `dir=8`), hot mic: `/obj/item/radio/intercom/directional/south{broadcasting=1; frequency=1423; listening=0; name="Interrogation Intercom"}`,
  camera on its own network: `/obj/machinery/camera/directional/east{c_tag="Interrogation room"; network=list("interrogation")}`.
- Observation side (grimy): chairs + `/obj/machinery/computer/security/telescreen/interrogation/directional/west`,
  door `/obj/machinery/door/airlock/security{name="Interrogation Monitoring"}`. A second interrogation
  telescreen hangs out in the brig hallway — the feed is the point, mount it where officers idle.

## Firing range

- Lane divider: a column of `/obj/effect/turf_decal/stripes/line{dir=8}` + `/obj/structure/window/reinforced/spawner/directional/west`,
  entered via `/obj/machinery/door/window/right/directional/west{name="Shooting Range"}` — windoor, not airlock.
- Downrange: `/obj/item/target/syndicate` + `/obj/structure/training_machine` (mobile target rig)
  + `/obj/effect/spawner/random/engineering/tracking_beacon`.
- Prep side (`iron/dark`, neutral contrasted decals): rack of practice guns
  (`/obj/item/gun/energy/laser/practice`, `.../laser/carbine/practice`), table with `/obj/machinery/recharger{pixel_y=4}`,
  table with `/obj/item/clothing/glasses/sunglasses` + `/obj/item/clothing/ears/earmuffs{pixel_y=7}`,
  restock crate `/obj/structure/closet/crate/secure{name="Firing Range Gear Crate"; req_access=list("security")}` full of `/obj/item/target[/alien|/clown|/syndicate]`.

## Security wall gear vocabulary

- `/obj/machinery/flasher/directional/X{id=...}` — cells (pixel_y=-22), doors (pixel_y=-5), release points (pixel_y=20).
- `/obj/machinery/flasher/portable` ×2-3 parked in gear storage.
- `/obj/structure/reagent_dispensers/wall/peppertank/directional/east` — office + gear room walls.
- `/obj/machinery/vending/wallmed/directional/west` (infirmary), `/obj/machinery/computer/security/telescreen/prison/directional/X`
  (warden, office, law office — prison feed everywhere staff sit).
- `/obj/item/radio/intercom/prison/directional/north` — the *prison* intercom variant inside prisoner-reachable rooms.
- Recharger-on-table (`/obj/machinery/recharger{pixel_y=4}`) appears in lockers, warden, brig hall, range — the sec equivalent of a coffee machine.
- Vendors: `/obj/machinery/vending/security`, `/obj/machinery/vending/wardrobe/sec_wardrobe`; spawn landmarks `/obj/effect/landmark/secequipment` on `bot` decals flank the office desk.

## Lighting + infrastructure (copy this baseline)

- Big rooms: `/obj/machinery/light/directional/X` mid-wall. Cells, closets, desks: `/obj/machinery/light/small/directional/X`.
  Open floors: `/obj/machinery/light/floor`. Sanitarium uses `/obj/machinery/light/cold/directional/north` (clinical tint).
  `/obj/machinery/light_switch/directional/X` beside most doors (offset variant `pixel_y=-12` when sharing a wall).
- Every trafficked tile carries `/obj/structure/cable` + `/obj/machinery/atmospherics/pipe/smart/manifold4w/supply/hidden/layer4`
  + `/obj/machinery/atmospherics/pipe/smart/manifold4w/scrubbers/hidden/layer2`. One
  `vent_pump/on/layer4` + one `vent_scrubber/on/layer2` pair per room.
- Per area: one `/obj/machinery/power/apc/auto_name/directional/X`, one `airalarm/directional/X`,
  one `firealarm/directional/X`, one camera with structured c_tag ("Security - Office - Port");
  prison cameras use `network=list("ss13","prison")`.
- Doors: always `/obj/machinery/door/firedoor` stacked with the airlock; access via
  `/obj/effect/mapping_helpers/airlock/access/all/security/{entrance,general,brig,armory,hos,detective}`
  (or `access/any/...` to OR multiple depts); `cyclelink_helper`/`cyclelink_helper_multi{cycle_id}` for interlocks;
  `/obj/effect/mapping_helpers/airlock/unres{dir}` for one-way maintenance doors.
- Glass walls: `/obj/effect/spawner/structure/window/reinforced` + `/obj/structure/cable` on
  `/turf/open/floor/plating`; add a `poddoor/preopen{id}` on the same tile wherever lockdown should blind it.
- External airlocks: `/obj/machinery/door/airlock/external` + cyclelink pair, `/obj/machinery/atmospherics/components/unary/airlock_pump/unbolt_only{dir}`
  inside the chamber, `/obj/structure/sign/warning/vacuum/external/directional/north` on approach.

## Transplant notes for voidcrew

- A ship brig only needs: 1 cell (windoor + timer + flasher + brig locker + bed), the trimline red
  border, and a recharger table. The id-linked four-piece kit is the irreducible core.
- A guard post in a ruin = detective-office method: pick a floor (grimy), one signature wall item
  (telescreen or detectiveboard), a rack with 1-2 `spawner/random/armory/*` entries for loot.
- An outpost security office = front-desk sandwich (table/reinforced + two windoors + shutter)
  facing the public corridor, plus the button bank tile behind it. That one tile *is* the genre.
