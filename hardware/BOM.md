# Bill of Materials — one El Faro node

| Component | Example | Cost | Note |
|---|---|---|---|
| Compute | Recycled laptop, Intel i5/i7, ≥8 GB RAM | €0 (donated) | Stationary, mains-powered; locked OS / dead battery / HDD are all fine |
| Install media | USB stick ≥8 GB | €6 | Xubuntu installer (see docs/deployment-guide.md) |
| WiFi adapter | **Atheros AR9271** (`0cf3:9271`, `ath9k_htc`) | €5.79 | **Structural, not optional** — see note below |
| **Total per functional node** | | **~€12** | assuming donated compute |

## Why the AR9271 is structural

Generational WiFi discontinuity, measured across two nodes:

| Capability | Intel Centrino 6300 (2011) | MediaTek MT7921 (~2022) |
|---|---|---|
| IBSS / ad-hoc (needed for mesh) | ✅ | ❌ |
| AP / hotspot (needed for phone clients) | ❌ | ✅ |

Neither generation does both. The AR9271 USB adapter does IBSS **and** AP **and** mesh
point, and using the same adapter on every node also homogenizes the driver
(`ath9k_htc`), which shrinks the debugging space on heterogeneous donated hardware.

Verify on arrival: `lsusb | grep -i atheros` → must show `0cf3:9271`.

## Validated nodes

| Node | Machine | CPU | RAM | OS | Role |
|---|---|---|---|---|---|
| node #2 | Dell Latitude E6420 (2011) | i7-2620M | 8 GB DDR3 | Xubuntu 24.04.4 | Primary inference server |
| capstone | 2× Lenovo ThinkPad T470s (loaned) | i7-7500U | 24 GB | TBD | Capstone rack nodes |
