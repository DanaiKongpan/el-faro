# Changelog

All notable milestones of the El Faro empirical work. This file is the human-readable
spine of the project's **citable layer**: each tagged release corresponds to a Zenodo
DOI and a closed block of validated results.

Format based on [Keep a Changelog](https://keepachangelog.com/).
Each entry links back conceptually to the ACM COMPASS '26 paper
([DOI 10.1145/3811242.3819995](https://dl.acm.org/doi/10.1145/3811242.3819995)).

Versioning convention for this project:
- **v0.1.x** — single-node intelligence layer
- **v0.2.x** — two-node mesh
- **v0.3.x** — voice layer
- **v0.4.x** — physical autonomy / enclosure
- **v1.0.0** — first full multi-node field pilot (capstone)

---

## [Unreleased]

### Planned
- Thermal validation **inside** a clay enclosure prototype (current data is lid-closed, no enclosure).
- Mesh auto-start on boot (currently manual; node services already auto-start).
- Piper TTS integration (measured viable at ~0.14 RTF; UX activation pattern undecided).
- RAG build phase (`nomic-embed-text` + ChromaDB, two collections: knowledge, memory).
- Multi-node (5–10 node) documented field pilot.

---

## [v0.4.0] — 2026-12-08 — Physical autonomy
### Added
- BIOS "Wake on AC" validated: node powers on automatically when mains is connected.
- Lid-closed operation validated (`HandleLidSwitch=ignore`): system keeps serving with the lid shut.
- Thermal stress data under sustained load, lid closed (see `data/thermal/`).
### Findings
- CPU peaks **87–91 °C** under sustained inference with the lid closed (high threshold 86 °C, critical 100 °C) → **the enclosure cannot be hermetic; it needs active/convective ventilation aligned to the fan airflow.** Clay stabilizes temperature but does not evacuate heat on its own.
- GUI freezes on lid re-open while the system keeps serving over the network → the node is **headless de facto**; SSH administration required.
- Two front LEDs remain visible with the lid closed (one steady = power, one blinking = activity) → free status indicator to expose through the enclosure.

## [v0.3.0] — 2026-10 — Voice input layer
### Added
- Voice input integrated end-to-end: speak into the web UI → local transcription via `whisper.cpp` (base), with an ffmpeg webm/opus → 16 kHz mono WAV step. `/transcribe` endpoint live.
- HTTPS (self-signed) across backend (:8000) and frontend (:5500) so mobile browsers permit microphone access.
### Measured
- Whisper on node #2: tiny 12.9 s / ~80 % accuracy; base 30.4 s / 100 % (10 s clip). Audio encode dominates (26.3 s of 30.4 s), not text decode → "listening is expensive, speaking is cheap" on e-waste hardware.
- Piper TTS viable (~0.14 real-time factor) but not yet integrated.
### Notes
- English-only so far. Verified in-browser on node #2; phone-over-hotspot voice not yet tested.

## [v0.2.0] — 2026-08-10 — Two-node mesh
### Added
- BATMAN-adv Layer-2 mesh over AR9271 USB adapters; IBSS `elfaro-mesh`, 2412 MHz, MTU 1532.
- `hostapd` + `dnsmasq` AP ("ElFaro") so phones reach the node by browser (`dnsmasq` DHCP-only, `port=0`, to avoid the systemd-resolved port-53 conflict).
- End-to-end validation: offline phone → AP → browser UI → local AI answer in ~9 s.
### Findings
- **Generational WiFi discontinuity:** 2011 internal cards support IBSS but not AP; ~2022 cards (MediaTek MT7921) support AP but not IBSS. Neither does both → the **AR9271 USB adapter (`0cf3:9271`, `ath9k_htc`) is a structural BOM component**, not optional.
- Cold start is disk-dominated on HDD: 25.7 s of a 37.1 s first request is loading the model from disk, not inference.

## [v0.1.0] — 2026-08 — Single-node intelligence layer
### Added
- First El Faro node from rescued e-waste: Dell Latitude E6420 (i7-2620M, 8 GB DDR3, 2011), Xubuntu 24.04.4 LTS, Ollama v0.32.5.
- `elfaro3-mini` deployment model (Moondream 1.7B, 4-bit, 80-token output cap).
### Measured
- Warm latency 9 s, ~9.5 tok/s, 2.2 GB RAM. Practical model ceiling on this hardware ≈ 2B params (Llama 3.2 3B collapsed under memory pressure).
### Findings
- The real latency lever is the **output token cap (`num_predict`)**, not context size (`num_ctx`).
- Market value vs functional value gap: the three defects that took this laptop to €0 (locked Windows, dead battery, HDD) are irrelevant to a stationary mains-powered node.

---

*Node cost ~€12 (assuming donated compute): €6 install media + €5.79 AR9271 adapter.*
