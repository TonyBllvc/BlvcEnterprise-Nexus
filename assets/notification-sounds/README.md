# Original notification sound prototypes

These WAV files were synthesized specifically for the BlvcEnterprise Nexus documentation package. They are short, simple original tones; no online audio or operating-system sound files were copied.

Format: WAV, PCM, mono, 44.1 kHz, 16-bit. They are prototypes for the proposed local notification system. The application must keep sound disabled by default and expose master/per-event settings, asset preview, volume, quiet hours and reset controls.

| File | Intended event |
|---|---|
| `success.wav` | Successful save/import/approval |
| `info.wav` | Informational notification |
| `warning.wav` | Non-critical attention required |
| `error.wav` | Failed action/import |
| `pending.wav` | Job queued/awaiting action |
| `complete.wav` | Long-running task completed |
| `recovery.wav` | Recovery successfully verified |
| `critical.wav` | Critical incident/safe mode |

The assets are intentionally restrained and should be auditioned before being made the final sound set. Keep the logical filenames stable or update the sound manifest and docs together. Do not remote-fetch sounds at runtime.
