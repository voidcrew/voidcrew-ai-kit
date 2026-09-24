---
name: Voice Barks
description: Goon-style speech blips. Each speaker has a voice pack, pitch and speed; hearers get short sound barks as text appears. Configurable per character and per listener.
type: feature
status: stable
category: crew-rp
related: [modules/preferences, modules/antagonist, modules/trade, modules/npc_ships]
last-touched: 2026-09-07
---

# Voice Barks

> Plays a per-character "bark" sound when a mob speaks, ported from Monkestation (originally SPLURT, FluffySTG, Citadel and Goonstation).

## Overview

When something speaks, the speaker's voice pack plays short sounds to everyone in earshot, with pitch and speed set by the speaker's preferences. Long lines play a string of barks; short lines play one. Whispers, yells, questions, ghost hearing and sign language are handled. Players choose a pack in a preview screen; listeners can shorten, flatten, simplify or mute barks. Admins can reload the pack file or disable barks globally.

Barks are separate from the upstream TTS system (`voice` var, SStts). The bark var is named `bark_voice` to avoid that clash.

## How it works

- **Packs** — `config/voidcrew/voice_packs.toml`, parsed by `gen_voice_packs()` (`voice_packs.dm`) with `rustg_read_toml_file`. Each pack is a `/datum/voice_pack` with talk, ask and exclaim sounds (ask and exclaim fall back to talk), pitch and speed ranges, and volume. IDs are `group.pack`. `hidden` packs exist for atoms but are not selectable; `allow_random` packs form `GLOB.random_voice_packs`. Missing sound files `stack_trace` at load. A fallback pack is built if the TOML file is missing. Sounds live in `voidcrew/sound/voice/barks/`.
- **Globals** (`_globals.dm`) — `GLOB.voice_pack_list`, `voice_pack_groups_visible`, `voice_pack_groups_all`, `random_voice_packs`, and the admin kill switch `GLOB.voices_enabled`.
- **Per-atom voice** — `atom_movable.dm` adds `bark_voice` (a `/datum/atom_voice`) and `long_bark_start_time` to every movable. `get_bark_voice()` creates one lazily from `initial_voice_pack_id()`; living mobs default to a random pack. `/datum/atom_voice` holds pack, `pitch`, `pitch_range`, `speed`, `base_volume`, plus `set_from_prefs()` and `randomise()`.
- **Speech hook** — `speech_hook.dm` extends `/mob/living/send_speech()` and `/atom/movable/send_speech()`. After the message is sent it rebuilds the hearer list (whisper range, line of sight, ghosts with ghost-ears) and calls `start_barking()`. Custom emotes, sign language and `TRAIT_UNKNOWN` speakers skip barks.
- **Playback** — `start_barking()` splits hearers into short and long by the listener's `barks_short` preference and skips anyone whose bark volume is 0. `long_bark()` queues up to 24 `short_bark()` timers (capped at about 1.5 s); a new line invalidates old queued barks through `long_bark_start_time`. `short_bark()` uses `playsound_local` on `CHANNEL_VOICES` with the listener's `sound_barks_volume` as `volume_preference`.
- **Hooks** (`integration.dm`) — NPC humans get a random voice in `Initialize`; silicons load from prefs on `Login`; cows use `goon.cow`; changeling profiles copy and restore the voice. Admin verbs "Toggle Voice Barks" and "Reload Voice Packs"; smite "Normalise voicepack".
- **Preferences** (`preferences.dm`) — character: `voice_pack` (only visible packs, labelled "Group: Name"), `bark_speech_speed`, `bark_speech_pitch`, `bark_pitch_range`. Player: `barks_short`, `barks_limited_pitch`, `voice_sounds_only_simple`, and `sound_barks_volume` (0 to 100, 0 mutes). `/datum/preference_middleware/bark` opens the voice screen and plays a preview (2 s cooldown).
- **UI** — `voice_screen.dm`, tgui `VoiceScreen` (`tgui/packages/voidcrew_tgui/interfaces/VoiceScreen.tsx`) plus `preferences/features/bark_voice.tsx`.
- **Other users** — trader NPCs set their pack from `trader_voice_pack` on their shop; pirate holograms pick a faction pack.

## Key files

- `voidcrew/modules/voice_barks/_defines.dm` — defaults, `CHANNEL_VOICES`, TOML path
- `voidcrew/modules/voice_barks/_globals.dm` — global lists and kill switch
- `voidcrew/modules/voice_barks/voice_packs.dm` — `/datum/voice_pack`, TOML loading
- `voidcrew/modules/voice_barks/atom_voice.dm` — `/datum/atom_voice`, `start_barking` / `long_bark` / `short_bark`
- `voidcrew/modules/voice_barks/atom_movable.dm` — `bark_voice` on all movables
- `voidcrew/modules/voice_barks/speech_hook.dm` — `send_speech` overrides
- `voidcrew/modules/voice_barks/integration.dm` — init and login hooks, changeling, admin verbs, smite
- `voidcrew/modules/voice_barks/preferences.dm` — preferences and middleware
- `voidcrew/modules/voice_barks/voice_screen.dm` — voice picker backend
- `config/voidcrew/voice_packs.toml` — pack definitions

## Related systems

- [[modules/preferences]] — bark settings ride the normal preferences pipeline and middleware pattern
- [[modules/antagonist]] — changelings copy and restore `bark_voice` when transforming
- [[modules/trade]] — every trader NPC speaks through a configured bark pack
- [[modules/npc_ships]] — pirate negotiation holograms bark with a faction pack

## Status & known issues

- Status: stable
- [ ] `CHANNEL_VOICES` is 1010, the same number as `CHANNEL_ECON_SCAN` (`voidcrew/_DEFINES/ship_combat.dm`). Both are also inside the range SSsounds hands out dynamically (`CHANNEL_HIGHEST_AVAILABLE` is 1011). The econ-scan stop sound can cut a bark, a bark can replace the scan loop, and a dynamically reserved channel can collide with either.
- [ ] The TOML fallback only triggers on a missing file. A malformed file is not caught separately.
- [ ] `goon.cow` is hard-coded; if the TOML drops that key, cows fall silent.
- Last meaningful change: 2026-09-07 (listener volume slider, visible-only pack list, missing-file checks)

## Ideas / future work

- Per-job default voice packs layered over the random default.
- Mute a specific speaker by ckey.
- Listener options inside the voice screen instead of the general prefs panel.
- More packs sourced from existing /tg/ sounds.
- **TTS layer** — real text-to-speech for ships or everyone, possibly reusing this per-character voice plumbing.
