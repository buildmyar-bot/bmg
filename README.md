# BMG

BMG is an interactive 3D parts builder. Pick real parts, see MSRP and a running total, get compatibility warnings, follow a build guide, and view a 3D model of the build.

The live site is the self-contained `index.html`. It runs in the browser with no server and no network required.

## Build

After changing source files, rebuild with:

```bash
python3 build.py
```

This assembles `src/template.html`, `src/models.js`, `src/view3d.js`, and `three-bundle.js` into `index.html`.

Optional: `npm install` is only needed for local tooling (bundling Three.js or taking screenshots with Playwright).

## Live prices

`data/sources.json` lists each part's exact product page. `tools/check_prices.py` (stdlib Python, one request per second) reads the current price and stock and writes `data/prices.json` and `data/history.json`. The workflow `.github/workflows/prices.yml` runs it every day at about 6 AM Central and on demand (`gh workflow run prices.yml`), and commits the changed data. The site loads those files at runtime and shows MSRP only when they can't be loaded (offline, or opened as a file).

Run it by hand: `python3 tools/check_prices.py` (add `--no-write` to try it without saving, `--only id1,id2` to check a few parts). Check the page in a headless browser: serve the folder (`python3 -m http.server 8123`) and run `node test-live.js`.

First visit: the builder starts empty (an empty 3D stage, "Choose…" rows and a short next-step prompt). Saved builds still load from the same localStorage keys (`ar15.selection` etc.); shared `#b=` links load their build. New keys: `bmg.core` (every required part has been picked once) and `bmg.nudge` (prompts dismissed). More → Start over clears the build. `node test-empty.js` covers this; the other suites seed the Starter build through `test-seed.js`.

Multi-retailer prices: a part in `data/sources.json` may also list `links` (`[{retailer, url, opts?}]`, first entry = the baseline `url`). On top of that, `tools/check_prices.py` searches the stores enabled in `data/retailers.json` (only their own public search pages, only where robots.txt allows) and keeps up to 5 extra stores per part, accepting a result only when its MPN matches the part. Found pages are cached in `data/offers-candidates.json`; each day re-checks the cached pages and searches a rotating slice of 24 parts. `data/prices.json` keeps the old top-level fields (now the best offer: lowest in-stock price) and adds an `offers` array for parts with more than one store. The job waits at least 1 s between requests to the same store, stops starting new requests after `--max-minutes` (24 in the workflow, job timeout 30), and keeps the previous data for anything not checked. Tests: `python3 tools/test_check_prices.py` and `node test-multi.js`.

When you change a part's url in `src/template.html`, change it in `data/sources.json` too. `build.py` stops if they don't match.

## Disclaimer

Compatibility checks are guidance, not gunsmithing advice. NFA and state laws are the user's responsibility.

## Share a build

Share this build (in the ⋯ More menu at the top right, desktop and mobile) copies a link whose hash encodes the current parts and any included or swapped complete-lower parts, for example `#b=v1;lower=bcm-lower;...;inc=grip,stock;sp=trigger:bcm-pnt`. There is no server: opening the link loads that build in the 3D view with current prices. A visitor's in-progress build in this browser is left alone until they hit **Back to my build** or **Save to my builds**. Saved builds have their own Share button. On phones the native share sheet is used when the browser provides it.

