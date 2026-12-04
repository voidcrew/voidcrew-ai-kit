---
name: Voice chat
description: SurfShack13 proximity voice adapted with mandatory local speech recognition
type: module
status: alpha
last-touched: 2026-09-29
---

# Voice chat

Voice conversations also appear in game chat for players who have voice playback disabled.

## Overview

Implemented on `feature/voip-transcripts`, based on Voidcrew master `74f3f4f53de7`.
The source is SurfShack13 revision `8dd5151c514a`. It preserves proximity rooms,
microphone selection, voice activity detection, mute/deafen and distance attenuation.
Audio uses a server relay instead of Surfshack's peer-to-peer WebRTC so the heard
audio and Whisper's transcription input are the same bytes.

## How it works

`Join Voice Chat` issues a single-use invitation tied to the client's current body.
The browser requires an explicit audio/microphone action. `SSvoip` polls an authenticated
loopback HTTP bridge and supplies speaker permissions, body/language epochs and hearing
pairs. Nothing is enabled unless the three private game configuration entries are set.

Before audio starts, the game authorizes an utterance and snapshots its audience,
including players without a voice browser. The browser buffers opening speech until
authorization, then streams bounded 16 kHz mono PCM over the authenticated socket.
The relay sends those same bytes to permitted voice listeners and builds Whisper's
input from them. The loopback Python worker processes audio in memory without saving it.

Captions return through replayable, acknowledged events and use normal `Hear` rendering
for IC language handling, identity, translation and runechat. Recognized text never
enters the say command parser. IC/OOC filters, logging and spam gates also apply.
Live audiences can shrink when listeners leave earshot; late arrivals cannot acquire
earlier speech. Body/language changes invalidate old speech. Closed browser sessions
retain completed captions while recognition finishes; client/body weak references
prevent delivery to a replacement player or body.

Recognition is required for transmitting. Health failure pauses new speech; failed
or unintelligible speech has a visible fallback. Speaker admission, packet sizes,
duration, upload pace, pending jobs and service events are bounded. Abandoned streams
and explicit discards finalize already relayed audio rather than suppressing captions.

## Key files

- `voidcrew/modules/voip/` — configuration, session lifecycle, audience routing, captions and verbs.
- `tools/voicechat/server.js`, `state.js` — browser relay and authenticated game bridge.
- `tools/voicechat/public/` — browser controls, PCM worklet capture and scheduled playback.
- `tools/voicechat/transcriber.py` — local faster-whisper worker.
- `tools/voicechat/config.example.env` — service defaults and matching private game config keys.
- `tools/voicechat/test/` — stream integrity, lifecycle, permission, browser and bridge tests.

## Related systems

- [[comms]] — existing ship/site radio remains separate; voice is proximity-only.
- [[voice_barks]] — synthesized voice barks remain separate from player microphone input.
- [[autotranslate]] — captions pass through the existing IC hearing and translation renderer.

## Status & known issues

- Status: `alpha`; branch implementation, not merged or deployed.
- Human multiplayer microphone/playback testing is still required. Compilation and synthetic
  speech checks do not establish live game behavior or production capacity.
- Public browser hosting requires HTTPS, a preserved Host header and WebSocket forwarding.
  The bridge and transcriber listen only on loopback. The operator must run both services
  and set matching private configuration; the first worker start downloads its model.
- PCM costs 32 KB/s per speaking source plus one forwarded copy per voice listener.
  Base-model CPU recognition and relay capacity need measurement with the intended player count.
- Recognition may mishear names, accents or noise. The Whisper model/device are configurable.
- Full utterances can be withheld from recipients who leave earshot or change bodies mid-speech;
  privacy is preferred over delivering old location information to a new audience.

## Ideas / future work

- Measure caption latency and relay load during multiplayer playtesting.
- Consider an Opus relay after preserving the same authoritative recording and audience gates.
