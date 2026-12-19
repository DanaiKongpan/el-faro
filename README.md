# El Faro

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25414637.svg)](https://doi.org/10.5281/zenodo.25414637)

**An offline-first frugal AI node built from e-waste hardware.**

El Faro runs quantized multimodal AI inference on recycled laptops, connects nodes
over a self-organizing mesh, and is designed for permanent-offline operation in
low-connectivity and crisis contexts. A phone with no internet connects to a Wi-Fi
network broadcast by a rescued 2011 laptop, opens the El Faro interface in a browser,
and receives AI responses locally — no cloud, no SIM, no terminal.

This repository is the **living, citable record** of the project's empirical work.
It is maintained *around* the fixed conference paper, not in place of it: every
hardware, mesh, voice and thermal test is dated here and versioned with a DOI, so it
can be cited directly in later papers, the thesis, and funding proposals.

---

## 📄 Base publication (cite this for the concept)

> Jose Daniel Ruiz. 2026. *El Faro: An Advanced Frugal AI Stack for Context-Driven
> Resilience — Bridging the Digital Divide through E-Waste Repurposing and Biomimetic
> Passive Cooling.* In Proceedings of ACM SIGCAS/SIGCHI Conference on Computing and
> Sustainable Societies (COMPASS '26).
> **DOI: [10.1145/3811242.3819995](https://dl.acm.org/doi/10.1145/3811242.3819995)**

The COMPASS paper is the **conceptual baseline**. This repository holds what came
after it: the empirical validation the paper flagged as future work.

- **Author / Research Lead:** Jose Daniel Ruiz (Danai)
- **ORCID:** [0009-0002-6206-3317](https://orcid.org/0009-0002-6206-3317)
- **Affiliations:** University of Europe for Applied Sciences (Berlin); Frugal AI Hub,
  Cambridge Judge Business School

---

## 🏛 Architecture (four integrated layers)

| Layer | What it is | Status |
|---|---|---|
| **Intelligence** | 4-bit quantized multimodal LLM (`elfaro3-mini`, Moondream 1.7B) on legacy CPUs via Ollama | ✅ Validated — ~9 s warm, 2.2 GB RAM |
| **Connectivity** | BATMAN-adv Layer-2 mesh over AR9271 adapters; `hostapd` AP for phone clients | ✅ 2-node link validated |
| **Thermal** | Biomimetic clay passive-cooling enclosure (rice-husk ceramic) | 🔬 Design + first thermal data (enclosure prototype pending) |
| **Data commons** | Local knowledge base; RAG planned (`nomic-embed-text` + ChromaDB) | ⬜ Planned |

Full end-to-end state: a phone offline → Wi-Fi `ElFaro` broadcast by a rescued Dell
Latitude E6420 (2011) → browser UI → local AI answer in ~9 s, no terminal.

---

## 📁 Repository layout

```
el-faro/
├── README.md              ← this file
├── CHANGELOG.md           ← dated milestones (each release = a Zenodo DOI)
├── CITATION.cff           ← how to cite this repository
├── .zenodo.json           ← metadata for automatic DOI minting
├── docs/                  ← deployment guide, field logbook, technical notes
├── stack/                 ← the running system (backend, frontend, models, scripts)
├── hardware/              ← bill of materials, node specs, adapter notes
├── enclosure/             ← clay cooling design files and notes
└── data/                  ← raw measurements (open artifacts, citable)
    ├── inference/         ← latency, tok/s, RAM by model and hardware
    ├── mesh/              ← link quality, latency, packet loss between nodes
    └── thermal/           ← temperature under load, with/without enclosure
```

---

## 🔖 How to cite

- **The concept / framework** → cite the COMPASS '26 paper (DOI above).
- **A specific validated result, dataset, or the system itself** → cite the matching
  release of this repository (its Zenodo DOI; see `CITATION.cff` and `CHANGELOG.md`).
- **The repository in general (CV, always the latest version)** → cite the Zenodo
  concept DOI [10.5281/zenodo.25414637](https://doi.org/10.5281/zenodo.25414637).

---

## 🧪 Reproducing a node

See [`docs/deployment-guide.md`](docs/deployment-guide.md) — a step-by-step guide from
a recycled laptop to a full El Faro node, with every known failure mode flagged.

---

## 📜 License

- **Code** (`stack/`, scripts): MIT — see [`LICENSE`](LICENSE).
- **Data, docs, designs** (`data/`, `docs/`, `enclosure/`): CC BY 4.0 — see
  [`LICENSE-docs`](LICENSE-docs).

This dual license lets others reuse the code freely and cite the data/designs with
attribution.
