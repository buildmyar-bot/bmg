# BMG on-demand model loading: plan + prototype (in progress, updated 8:30 PM CT)
Branch lazy-models, worktree /workspace/bmg-scratch/wt_lazy, based on main 7bb668b. NOT merged, NOT deployed.

## 1. Current state (live main 7bb668b, index.html 8,485,063 bytes, md5 e8291b3e...)
- GLB models: 86 files, 5,331,600 bytes raw; embedded as base64 = 7,108,916 bytes (84% of index.html).
- Biggest 10 (base64 bytes / raw): optics_razor 371,836/278,876; optics_venom 334,096/250,572; optics_se18 310,860/233,144; optics_se16 308,956/231,716; lasers_dbal 308,128/231,096; optics_pst 304,444/228,332; lasers_le420 295,248/221,436; lasers_le321 254,512/190,884; fgrips_afg 221,720/166,288; fgrips_mvg 216,860/162,644.
- Textures: no textures inside GLBs (0 images). Embedded images: home-rifle webp 84,072 base64 (+ tiny avif 408). Fonts: 7 woff2, 160,900 base64.
- JS libs: three-bundle.js 753,435 raw (three.js + GLTFLoader + MeshoptDecoder bundled).
- App code/markup/CSS: rest of page ~1.13 MB raw including models.js 129,689, template 218,797, view3d 27,686.
- data/prices.json 116,141 (gzip 11,959 live), data/history.json 73,091 (gzip 7,585 live): fetched separately, not in index.html.
- Gzip: GitHub Pages DOES gzip. Live index.html: 3,996,398 bytes transferred gzipped (raw 8,485,063). Pages also gzips .glb (assets/stocks_mod0.glb served gzipped, 35,579 bytes) and JSON. Cache-control max-age=600 (10 min).
- Live first load ~4,015,942 bytes gzipped (index + prices + history).

## 2. Prototype
- index.html = web shell, no embedded models; window.BMG_LAZY manifest maps key -> models/<key>.<hash8>.glb.
- models/ = 86 separate GLBs, byte-identical to the current assets/*.glb (already gltfpack meshopt + KHR_mesh_quantization). Decoder already bundled in three-bundle (no CDN, no runtime network beyond same-origin files).
- A model is fetched the first time glbPart() asks for it (when its part is shown, including compare views); until then the existing procedural model stands in (placeholder). Rebuilds are coalesced (30 ms).
- Hash in file name = safe long-term browser caching even with Pages' 10-minute max-age.
- index-offline.html = self-contained build with all models embedded (8,486,300 bytes), works from file:// (tested: Mod 0 renders, no extra requests).
- build.py now writes both outputs.
- Compression trials: recompressing with gltf-transform meshopt/draco or gltfpack changed geometry/normals (gltf-transform zeroed normals when node transforms were cleared; gltfpack re-encode slightly simplified meshes and flattened shading on Razor/Mod 0). Decision: keep current model bytes unchanged, so look is identical. Pages gzips .glb anyway.

## 3. Prototype measurements
- Shell index.html: 1,379,492 bytes raw, 494,181 gzip (live today 3,996,398 gzip).
- models/: 86 files, 5,331,600 raw, 3,006,924 gzip total; median file 31 KB raw / 15 KB gzip; largest optics_razor 278,876 raw / 182,075 gzip.
- First view, gzip bytes (shell + prices + history + models):
  - default empty builder: 0 models, 513,950 (live: 4,015,942) -> ~87% less
  - starter build: 9 models, 243,447 model bytes, total 757,397
  - full build (BCM lower, Razor, Mod 0): 8 models, 385,808 model bytes, total 899,758
  - full build + stock compare view: 16 models, total 1,010,544
  - full build + optic compare view: 17 models, total 1,610,233
- Visual: previews/lazy/compression_before_after.png (before live vs after prototype; Mod 0, Razor, PMAG). Razor and PMAG pixel-identical; Mod 0 differs on 0.3% of pixels by at most 25/255 (not visible).

## Test status (8:30 PM CT)
- test.js exit 0, test2.js exit 0 (copies pointed at this worktree). test-v5.js running. Remaining suites + prices + test-clip pending.

## Plan (draft)
1. Finish prototype review: Chad opens the branch preview locally (or a branch preview if he wants one; nothing goes live without his OK).
2. Before deploy: add a small loading hint only if the procedural stand-in is judged too visible; handle a failed model fetch (keep the stand-in, retry once).
3. Update tests that open index.html via file:// (models can't be fetched from file://; they would show procedural stand-ins). Serve over http, or point those tests at index-offline.html.
4. Deploy = merge lazy-models to main only after Chad OKs; verify live shell size and that models/ is published.
5. Later: optional service worker / preload of the parts in the current build; keep hashed names.
Risks: brief swap from stand-in to detailed model on slow connections; compare views fetch every option in that slot; file:// use needs index-offline.html; repo history grows with each model change (hashed files add blobs).
What changes for Chad: website loads ~0.5 MB instead of ~4 MB gzipped at first view; Drive use switches to index-offline.html.

## GitHub Pages limits (docs.github.com, checked via search)
Published site max 1 GB; source repo recommended < 1 GB; soft bandwidth 100 GB/month; soft 10 builds/hour; 10 min deploy timeout.
Site today ~17 MB published (index 8.5 MB + assets + previews). Models average ~62 KB raw (5.33 MB / 86); 1 GB allows roughly 15,000 models of that size, so size is not the constraint. Bandwidth: live first load ~4.0 MB, so 100 GB ~ 25,000 first loads/month; lazy empty first view ~0.5 MB -> ~190,000. Repo history: blobs ~148 MB on disk today.

## 8:48 PM CT: deploy approved by Chad after checks
- Step 1 done: failed fetch OR parse now keeps the procedural stand-in, retries once after 1.5 s, then gives up for that page (console warning). Rebuilt.
- Earlier run on 297b9b6 (before retry change): all 13 suites exit 0, prices 24 OK; test-clip was running. test.js (file://) logged "GLB ... Failed to fetch" because index.html no longer embeds models; exit 0 but needs pointing at index-offline.html.
- Retry tested in headless Chrome: model blocked once -> 2 requests, detailed Mod 0 appears; blocked always -> exactly 2 requests, stand-in stays, warning logged.
- Step 2: test.js and test2.js now open index-offline.html via file:// (paths relative to the test's own folder, screenshots to /tmp). Quick run: both exit 0, no "Failed to fetch", no GLB errors. models/ is committed on the branch; check live after deploy.
