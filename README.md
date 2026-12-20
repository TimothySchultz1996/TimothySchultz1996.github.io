# timothyschultz1996.github.io

Source for Sunny Horizon, my blog on the economic modelling of future energy, built with [Quarto](https://quarto.org) and published to GitHub Pages.

## Write a post

1. Create a folder `posts/YYYY-MM-DD-short-title/` with an `index.qmd` inside (copy an existing post as a template).
2. Preview locally: `quarto preview`
3. Commit and push to `main`. The GitHub Action renders the site and deploys it.

Posts with Python code are executed at render time. `freeze: auto` stores results in `_freeze/` when you render locally, so commit that folder to avoid re-running old posts on every build.

## Local setup

```bash
pip install -r requirements.txt
quarto preview
```

## Monitoring Monday

Weekly issues of Monitoring Monday (the regulatory watch) live in `watch/YYYY-MM-DD.qmd` (date = the Monday of publication) and are listed on `watch/index.qmd`. Issues are drafted by a scheduled task on Sunday evening and opened as a pull request; merging the PR publishes the issue.

## Data for the solar post

`scripts/fetch_entsoe.py` downloads Swiss and German day-ahead prices and solar generation from the ENTSO-E Transparency Platform into `data/prices_solar.csv`. It needs a personal ENTSO-E API token:

```powershell
pip install -r scripts/requirements-data.txt
$env:ENTSOE_API_KEY = "your-token-here"
python scripts/fetch_entsoe.py
```

Commit `data/prices_solar.csv` afterwards so the site can build the charts.
