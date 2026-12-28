# Sounds – origin and licences

The timer ringtones are played on the display (the app ships the same sounds) and on speakers (`timer_sounds.py`).
All files were converted to MP3 (44.1 kHz, mono, 128 kbit/s CBR, no ID3/Xing header) so they can be joined into
one ringing stream.

| File | Origin | Licence |
|------|--------|---------|
| `oxygen.mp3`, `osmium.mp3`, `cesium.mp3`, `timing.mp3`, `scandium.mp3`, `departure.mp3`, `helium.mp3`, `carbon.mp3`, `platinum.mp3`, `argon.mp3` | Android Open Source Project, [`frameworks/base/data/sounds/alarms/ogg`](https://android.googlesource.com/platform/frameworks/base/+/refs/heads/main/data/sounds/alarms/ogg/) – Copyright The Android Open Source Project | [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) |
| `voice_pe.mp3` | [Home Assistant Voice Preview Edition sounds](https://github.com/esphome/home-assistant-voice-pe/tree/dev/sounds) (`timer_finished.flac`) © 2024 by [Clayton Charles Tapp](https://www.cctaudio.com/) | [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/) |
| `gong.mp3`, `silence.mp3` | HA Panel | MIT (like the integration) |

Changes: format conversion only (OGG/FLAC → MP3, stereo → mono where applicable).
