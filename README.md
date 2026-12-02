# BMG

BMG is an interactive 3D AR-15 parts builder. Pick real parts, see MSRP and a running total, get compatibility warnings, follow a build guide, and view a 3D model of the build.

The live site is the self-contained `index.html`. It runs in the browser with no server and no network required.

## Build

After changing source files, rebuild with:

```bash
python3 build.py
```

This assembles `src/template.html`, `src/models.js`, `src/view3d.js`, and `three-bundle.js` into `index.html`.

Optional: `npm install` is only needed for local tooling (bundling Three.js or taking screenshots with Playwright).

## Disclaimer

Compatibility checks are guidance, not gunsmithing advice. NFA and state laws are the user's responsibility.
