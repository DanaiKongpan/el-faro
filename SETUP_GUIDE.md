# Setup guide — publishing El Faro's citable layer

This walks you through turning the files in this folder into a live GitHub repo where
**every release automatically gets a DOI** via Zenodo. Run the terminal parts in Claude
Code; do the web parts in your browser. ~30–40 min, mostly one-time.

> Before you start: have a GitHub account and an ORCID (you do:
> `0009-0002-6206-3317`). Zenodo you'll log into *with* GitHub — no separate signup.

---

## Step 1 — Initialize the repo locally (Claude Code)

Tell Claude Code, from inside this folder:

```bash
git init
git add .
git commit -m "Initial commit: El Faro citable layer (stack, data, docs, metadata)"
git branch -M main
```

Before the first commit, open `CITATION.cff` and replace `USERNAME` in the
`repository-code:` line with your real GitHub username.

---

## Step 2 — Create the GitHub repo and push (Claude Code + web)

**Web:** on github.com → **New repository** → name it `el-faro` → **Public** (public is
required for Zenodo to archive it and for the DOI to mean anything) → do **not** add a
README/license (you already have them) → Create.

**Claude Code:** GitHub shows you the two lines; they look like:

```bash
git remote add origin https://github.com/USERNAME/el-faro.git
git push -u origin main
```

> If Claude Code has the `gh` CLI, you can do the whole step in one line:
> `gh repo create el-faro --public --source=. --remote=origin --push`

---

## Step 3 — Connect Zenodo to GitHub (web, one-time)

1. Go to **zenodo.org** → **Log in** → **Log in with GitHub** → authorize.
2. Top-right menu → **GitHub**.
3. You'll see your repositories listed. Find **`el-faro`** and flip its toggle **ON**.
   - (If it's not listed, click **Sync** — Zenodo refreshes from GitHub.)

That's the whole hookup. From now on, Zenodo watches that repo for *releases*.

> How it works: Zenodo only archives when you publish a **GitHub Release** (not on every
> push). Each release → one archived snapshot → one version DOI. There's also a single
> "concept DOI" that always points to the latest version — cite the concept DOI in a CV,
> the version DOI in a paper.

---

## Step 4 — Cut the first release (web)

1. GitHub → your repo → **Releases** → **Create a new release**.
2. **Tag:** `v0.4.0` (matches the latest block in `CHANGELOG.md`).
3. **Title:** `v0.4.0 — Physical autonomy`.
4. **Description:** paste the `v0.4.0` section from `CHANGELOG.md`.
5. **Publish release.**

Within a minute or two, Zenodo archives it and mints the DOI. Back on
Zenodo → **GitHub** → click the repo → you'll see the new DOI and a **badge**.

> Tag naming must be consistent — Zenodo uses the tag as the version. Stick to the
> `vMAJOR.MINOR.PATCH` scheme already in `CHANGELOG.md`.

---

## Step 5 — Wire the DOI back in (Claude Code)

Once you have the concept DOI (looks like `10.5281/zenodo.XXXXXXX`):

1. Copy the Markdown **DOI badge** Zenodo gives you into the top of `README.md`.
2. Tell Claude Code:
   ```bash
   git add README.md
   git commit -m "Add Zenodo DOI badge"
   git push
   ```
3. (Optional, clean) add the concept DOI to `.zenodo.json` so it's embedded in metadata.

---

## Step 6 — Link it from ORCID (web, 2 min)

1. Log into **orcid.org**.
2. **Works** → **Add** → **Add DOI** → paste the concept DOI → **Search & link**.
3. It now shows on your public ORCID record, tied to your name.

---

## The ongoing loop (this is the whole point)

From now on, each time you close a block of results:

1. **Add the data** — append rows to the CSVs in `data/`, drop any raw files in.
2. **Update `CHANGELOG.md`** — new version section (e.g. `v0.5.0 — enclosure thermal`).
3. **Commit & push** (Claude Code).
4. **Cut a GitHub Release** with the matching tag (web).
5. Zenodo mints a fresh DOI automatically. Cite it in the thesis / next paper / proposal.

That's the "living citable layer": the COMPASS paper stays frozen, and everything after
it is dated, versioned, and citable without ever touching the original record.

---

## Quick reference — what cites what

| You're writing… | Cite… |
|---|---|
| The concept / framework | COMPASS '26 paper — `10.1145/3811242.3819995` |
| A specific measurement or the system | The matching repo release (Zenodo version DOI) |
| Your CV / a general reference | The Zenodo **concept** DOI (always latest) |
