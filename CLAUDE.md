# CLAUDE.md — working on El Faro

Instructions for Claude Code when working in this repository. The maintainer usually
writes in Spanish; reply in Spanish.

## What this repo is

The public, citable record of El Faro's empirical work, maintained *around* the fixed
ACM COMPASS '26 paper (DOI `10.1145/3811242.3819995`). Each GitHub Release is archived
by Zenodo and gets its own version DOI.

- `data/` — CSVs of measured results (`inference/`, `mesh/`, `thermal/`), one row per test.
- `CHANGELOG.md` — one section per release; the spine of the citable layer.
- `stack/` — node software and configs. Values like the Wi-Fi passphrase in
  `stack/hostapd-elfaro.conf` are placeholders, not real secrets.
- `docs/`, `hardware/`, `enclosure/` — deployment guide, BOM, enclosure notes.
- `CITATION.cff`, `.zenodo.json` — citation and Zenodo metadata.

## DOIs

| DOI | Use |
|---|---|
| `10.5281/zenodo.25414637` | **Concept DOI**: always resolves to the latest release. In README badge and `CITATION.cff`. Cite in CVs / general references. |
| `10.5281/zenodo.25414638` | v0.4.0 version DOI. |
| `10.1145/3811242.3819995` | COMPASS '26 paper: cite for the concept/framework. |

Add each new version DOI to the table above after its release.

## Release loop

1. Append new results as rows to the matching CSV in `data/` (keep the existing columns).
2. Add a new section at the top of `CHANGELOG.md`, below `[Unreleased]`, following the
   existing format: `## [vX.Y.Z] — YYYY-MM-DD — Title`, then `### Added` / `### Measured`
   / `### Findings`. Move items out of `[Unreleased]` when they are done.
   Version series: v0.1 single node, v0.2 mesh, v0.3 voice, v0.4 physical autonomy /
   enclosure, v1.0.0 first multi-node field pilot.
3. Commit and push to `main`.
4. The maintainer publishes a GitHub Release on the web with tag `vX.Y.Z` (matching the
   CHANGELOG) and pastes that CHANGELOG section as the description. Give them the
   section text, without its `##` heading line.
5. Zenodo mints the version DOI automatically. Add it to the DOI table here.

## Rules

- **Commits:** no `Co-Authored-By: Claude` trailer. The git author must be the
  maintainer; if `git config user.name` is empty on a new machine, ask them what name
  and email to use and set them repo-locally (not `--global`).
- **Pushing:** check `gh auth status` first; the active account must be
  `DanaiKongpan`. If another account is active, ask the maintainer to run
  `gh auth switch`.
- **Never put a `doi` field in `.zenodo.json`**: Zenodo would try to reuse it for the
  next release. The concept DOI lives in `README.md` and `CITATION.cff` only.
- **Never commit** keys, certificates or model files (`*.pem`, `*.key`, `*.gguf`,
  `*.bin`, `*.tar.zst`); `.gitignore` covers them. Large artifacts go to Zenodo, not git.
- Data is append-only: do not edit or delete past measurements. Corrections go in a new
  row or a CHANGELOG note.
