---
name: Autotranslate
description: Opt-in Russian/English auto-translation of player speech, OOC and adminhelps, with an in-place text morph in chat and runechat
type: feature
status: wip
category: crew-rp
related: [modules/preferences, modules/comms]
last-touched: 2026-09-08
---

# Autotranslate

> Players who opt in see other players' Russian or English lines appear in the original language first, then morph letter by letter into their chosen language once a translation backend answers.

## Overview

The server has both English- and Russian-speaking players. This module lets each player pick "Translate to English", "Translate to Russian" or "Off" (the default) in game preferences. Player speech they hear, OOC, and adminhelp/PM traffic in the other language is shown immediately in the original, marked as pending, and then rewritten in place when the translation arrives. Nothing is translated for players who leave it off, so the cost scales with opt-ins.

The whole feature is inert unless the server config sets a translation endpoint. Only RU and EN are supported.

## How it works

Configuration (`config.dm`, entries go in `config/game_options.txt`):

- `TRANSLATE_HTTP_URL` — base URL of a LibreTranslate-compatible endpoint. Unset means the feature is off.
- `TRANSLATE_HTTP_TOKEN` (hidden), `TRANSLATE_HTTP_TIMEOUT_SECONDS` (default 5).
- `TRANSLATE_OUTPUT_BLOCKED_WORD` (hidden, repeatable) — words that cause an English translation to be rejected. The list is kept in private server config, not in code.

Subsystem (`SSautotranslate.dm`):

- `Initialize()` compiles the output filter, then either installs `/datum/translation_provider/none` (no URL, or the startup `probe()` fails) or `/datum/translation_provider/libretranslate`.
- Requests are keyed on (source, target, text). Identical requests subscribe to the one in flight, and results go into an in-memory cache (5,000 entries, dies with the round). `save_cache()` / `load_cache()` are stubs.
- Requests time out after 8 s (`TRANSLATION_REQUEST_TIMEOUT`).

Providers (`provider.dm`, `libretranslate.dm`):

- `/datum/translation_provider` is poll-based: `begin()` starts work, `poll()` reports. The LibreTranslate provider uses rustg async HTTP, so the game loop never blocks after startup.
- `/datum/translation_request/succeed()` runs `autotranslate_output_acceptable()` before caching or display. Empty output, or English output matching the blocked-word filter, fails the request and the original text stays.

Gates (`hear.dm`):

- `/mob/proc/try_begin_translation()` is called from `Hear()` in `code/modules/mob/living/living_say.dm` and `code/modules/mob/dead/observer/observer_say.dm`. It skips emotes, speech the listener does not understand, obscured (eavesdropped) speech, non-player speakers and your own lines.
- `/client/proc/try_begin_chat_translation()` checks the preference, detects the source language (`autotranslate_detect_language()`: any multi-byte character means Russian), and skips same-language lines. Also used by OOC (`code/modules/client/verbs/ooc.dm`).
- `/client/proc/try_begin_adminhelp_translation()` strips HTML first and is called from `adminhelp.dm` and `adminpm.dm`.

Display (`translated_speech.dm`, `runechat.dm`, `text_morph.dm`):

- `/datum/translated_speech` is the per-listener handle. `wrapped_text()` wraps the spoken text in a span with a `data-tsl-id` so the chat panel can find it (ids include a per-boot prefix so restored chat history cannot collide). The caller then builds the runechat bubble, attaches it, and calls `begin()`.
- Runechat: the morph runs server-side in DM (`/datum/text_morph`, 0.5 s at 20 fps, 3 scrambled characters ahead of the reveal). The bubble gets extra read time scaled to the translation length (2–6 s).
- Chat panel: DM sends one `internal/translation` message with the final text, and tgui-panel plays the animation (`tgui/packages/tgui-panel/chat/translation.ts`, styles in `Translation.scss`).
- `translation_charlist()` splits text by UTF-8 character and keeps HTML entities whole so animation frames never contain half a character or entity.

Debug verbs (`debug.dm`, `R_DEBUG`): Test Translation Morph, Translation: Use Debug Provider (a fake backend that mangles text after a delay), Translation: Disable, Translation: Clear Cache, Translation: Diagnose, Translation: Stats.

## Key files

- `voidcrew/modules/autotranslate/_autotranslate.dm` — constants, id generation, character splitting, language detection, span wrapper
- `voidcrew/modules/autotranslate/SSautotranslate.dm` — subsystem, dedupe, cache, polling
- `voidcrew/modules/autotranslate/provider.dm`, `libretranslate.dm` — provider interface, output check, LibreTranslate backend
- `voidcrew/modules/autotranslate/hear.dm` — gates for speech, OOC and adminhelp
- `voidcrew/modules/autotranslate/translated_speech.dm`, `runechat.dm`, `text_morph.dm` — per-listener handle and the two display paths
- `voidcrew/modules/autotranslate/config.dm`, `preferences.dm` — config entries and the `autotranslate_target` preference
- `voidcrew/modules/autotranslate/debug.dm` — debug verbs and fake provider
- `tgui/packages/tgui-panel/chat/translation.ts` (+ `translation.test.ts`), `tgui/packages/voidcrew_tgui/preferences/features/autotranslate.tsx`
- `code/modules/unit_tests/voidcrew_autotranslate_morph.dm`, `voidcrew_autotranslate_output.dm` — morph and output-filter tests

## Related systems

- [[modules/preferences]] — the opt-in is a player game preference.
- [[modules/comms]] — radio speech reaches listeners through the same `Hear()` path, so it is translated too (the speaker is resolved through the radio's virtual speaker).
- Upstream say, OOC and admin PM code — five VOIDCREW EDIT call sites wire the gates in (`living_say.dm`, `observer_say.dm`, `ooc.dm`, `adminhelp.dm`, `adminpm.dm`).

## Status & known issues

- Status: wip
- [ ] Language detection is "any multi-byte character = Russian". It misses translit (Russian typed in Latin letters), and adding a third language needs a real detector.
- [ ] The cache is per-round only; `save_cache()` / `load_cache()` are stubs. Persisting it is the largest cost saving available.
- Last meaningful change: 2026-09-08 (English output filter from private config; 09-07 OOC, adminhelp and observer translation)

## Ideas / future work

- Persist the translation cache across rounds.
- A local CTranslate2 provider (the provider interface was written with it in mind).
