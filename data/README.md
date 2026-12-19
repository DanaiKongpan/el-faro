# Data — open, dated, citable measurements

Each CSV is an append-only log: one row per test, same columns every time. This is the
"lab log" discipline — it means the next paper's results table is already half-written.

When you run a new test, add a row. When you cut a release, these files are frozen at
that DOI, so a reader can cite the exact measurement.

| File | What it logs |
|---|---|
| `inference/inference_benchmarks.csv` | Latency (cold/warm), tok/s, peak RAM, by model and hardware |
| `mesh/mesh_tests.csv` | Hops, latency, packet loss, throughput between nodes |
| `thermal/thermal_tests.csv` | Idle/peak temperature, fan RPM, with/without enclosure, under load |

## How to add a test (the standard fiche)

Record every time:
1. **Exact hardware** — model, CPU, RAM, storage, battery state, ambient temperature.
2. **Software stack** — model + quantization, inference engine + version, key parameters.
3. **The metric measured** — tok/s, watts idle/load, temperature with/without enclosure, mesh range/latency/loss.
4. **What failed and why** — in frugal/resilience systems the real bottlenecks are the
   most valuable part for reviewers. Put failures in the `notes` column, don't drop them.
