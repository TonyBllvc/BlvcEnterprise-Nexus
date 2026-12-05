# Notification sounds and settings

## 1. Asset policy

The package includes original, locally synthesized short WAV cues under `assets/notification-sounds/`. They are first-party prototype tones generated for this project; no external audio is fetched or required. Keep sound assets local. Do not hotlink remote audio or use unlicensed third-party samples. The owner may replace the supplied sounds later, keeping the logical filenames/manifest stable.

## 2. Master defaults

- Master sound: **OFF by default**.
- All individual event sound toggles: **OFF by default**.
- Volume default: 35% when enabled.
- No autoplay before user interaction; browsers require an interaction to unlock audio playback.
- Respect quiet hours and reduced-distraction preferences.
- Never use sound as the only way to communicate a critical state.

## 3. Sound event catalogue

| Logical event | Suggested asset | Intended use | Default enabled |
|---|---|---|---|
| `success` | `success.wav` | Successful save/import/approval | No |
| `info` | `info.wav` | Non-urgent information | No |
| `warning` | `warning.wav` | Attention needed; non-critical | No |
| `error` | `error.wav` | Failed action/import | No |
| `pending` | `pending.wav` | Job queued or awaiting input | No |
| `job_complete` | `complete.wav` | Long job completed/export ready | No |
| `recovery` | `recovery.wav` | Recovery completed and verified | No |
| `critical` | `critical.wav` | Critical incident/safe mode | No |

Potential later events: model promotion ready, import conflict, kill-switch arm/disarm, live approval required. Map these to the existing catalogue or add an event only after review.

## 4. Settings page

Provide a dedicated Platform Settings > Notifications & Sounds page. Controls:
- Master sound enable/disable.
- Per-event enable/disable.
- Per-event selected asset and preview button.
- Master volume and optional per-event volume.
- Toast/notification positions and direction are configured in Component Behaviour settings; sound settings remain adjacent but distinct.
- Quiet hours and mute-until controls.
- Test notification and reset-to-default.
- Optional soul-specific preference overrides, inheriting platform settings by default.

Settings must persist. The runtime must avoid playing duplicate sounds for retried/deduplicated notifications. Critical state still appears visually and in the notification centre when sound is disabled.

## 5. UX and accessibility

Use short, low-volume, non-startling cues. No continuous loops. Do not repeatedly play alert sounds for the same incident. A critical notification may use a distinct cue, but it must not create panic or imply an emergency outside the application. Provide text, severity and actionable detail. Respect browser audio policy and provide a clear audio-unlock interaction if needed.

## 6. Original asset list

- `success.wav`
- `info.wav`
- `warning.wav`
- `error.wav`
- `pending.wav`
- `complete.wav`
- `recovery.wav`
- `critical.wav`

See `assets/notification-sounds/README.md` for the included prototype assets and format. The application implementation must reference assets through a central sound manifest, not scattered file paths.
