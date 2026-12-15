# RADICAL Cybertools website

Source of the RADICAL Cybertools (RCT) website: <https://radical-cybertools.github.io/>

RCT is a suite of software systems for designing and running complex
scientific workflows on high-performance computing (HPC) platforms. The tools
form layered building blocks:

| Layer | Role                       | Tools                                  |
|-------|----------------------------|----------------------------------------|
| L5    | User applications          | Scientific workflows and campaigns     |
| L4    | Domain-oriented frameworks | ROSE, IMPRESS, DDSim, Workflow-MiniApp |
| L3    | Asynchronous workflows     | RADICAL-AsyncFlow                      |
| L2    | AI-HPC runtime             | RHAPSODY                               |
| L1    | HPC resources              | Flux, DragonHPC, Slurm                 |

## Tools

**Core tools**

* [RHAPSODY](https://github.com/radical-cybertools/rhapsody): Runtime for
  Heterogeneous APplications, Service Orchestration and DYnamism
* [RADICAL-AsyncFlow](https://github.com/radical-cybertools/radical.asyncflow):
  asynchronous workflow scripting

**Frameworks**

* [ROSE](https://github.com/radical-cybertools/ROSE): RADICAL Orchestrator for
  Surrogate Exploration
* [IMPRESS](https://github.com/radical-collaboration/IMPRESS): Integrated
  Machine-learning for PRotEin Structures at Scale
* [DDSim](https://github.com/radical-collaboration/DeepDriveSim): Deep
  Learning-Driven Adaptive Simulations
* [Workflow-MiniApp](https://github.com/radical-cybertools/workflow-mini-apps):
  portable, tunable representations of scientific workflows

**Legacy tools**

* [RADICAL-Pilot](https://github.com/radical-cybertools/radical.pilot): Pilot-Job
  system for HPC
* [RADICAL-EnTK](https://github.com/radical-cybertools/radical.entk): Ensemble
  Toolkit
* [RADICAL-SAGA](https://github.com/radical-cybertools/radical.saga):
  infrastructure access layer
* [DeepDriveMD](https://github.com/DeepDriveMD): Deep-Learning Driven Adaptive
  Molecular Simulations (superseded by DDSim)

## Repository layout

```
docs/index.html                      Landing page (standalone HTML, copied as-is by MkDocs)
docs/main.md                         Full overview of each tool, with citations
docs/css/extra.css                   Theme overrides for the MkDocs (Material) pages
docs/assets/                         Logos and images
scripts/fetch_publications.py        Fetches publications from OpenAlex into crossref_results.csv
scripts/generate_publications_md.py  Turns the CSV into docs/publications.md
mkdocs.yml                           MkDocs configuration
.github/workflows/deploy.yml         Build and deploy workflow
```

Landing-page tool cards show live GitHub stars, forks and watchers, fetched in
the browser from the GitHub API (cached for 6 hours). To track a repository
other than the one in a card's GitHub link, set the card's `data-repo`
attribute (`owner/name`).

## Building locally

```bash
python -m venv .venv && . .venv/bin/activate
pip install "mkdocs==1.5.3" "mkdocs-material==9.5.9" "mkdocstrings[python]>=0.26.1" \
            "mkdocs-gen-files==0.5.0" "mkdocs-literate-nav==0.6.1" \
            "mkdocs-section-index==0.3.8" mkdocs-glightbox \
            mkdocs-material-extensions mkdocs-minify-plugin requests tabulate

# Optional: regenerate the publications page
python scripts/fetch_publications.py --author "Shantenu Jha"
python scripts/generate_publications_md.py

mkdocs serve            # preview at http://127.0.0.1:8000
```

## Publications

The publications page is generated from [OpenAlex](https://openalex.org) using
the OpenAlex author IDs in `scripts/fetch_publications.py`. It includes journal
articles, conference papers, book chapters and preprints, drops a preprint when
its published version is also listed, and groups entries by year, newest first.
If the `OPENALEX_API_KEY` environment variable is set, the script uses it.
Otherwise it makes anonymous requests, which share a daily per-IP quota.

## Deployment

The GitHub Action in `.github/workflows/deploy.yml` fetches publications,
builds the site and publishes it to the `gh-pages` branch, which GitHub Pages
serves. It runs:

* on every push to `master`;
* monthly (1st of the month, 00:00 UTC) to refresh publications;
* manually, from the Actions tab ("Run workflow") or with
  `gh workflow run deploy.yml`.

To change the site, work on a branch, then merge into `master`.
