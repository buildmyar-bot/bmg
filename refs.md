# AR-15 builder: per-part model reference notes

Each product has its own model function, `MODELS['<part id>']` in `src/models.js`, which is inlined into `index.html`.
Units are inches, with the bore axis on +x.

- **"Spec"** means a dimension published by the maker (or the maker's spec sheet), checked on 2026-10-28.
- **"Photo est."** means the shape or size was estimated from the product's well-known look and common AR-15 dimensions (mil-spec TDP). No reference photos were downloaded or measured this pass, so these are approximate silhouettes. No maker logos are drawn. v3 adds plain-text roll marks (brand name, model, caliber, city) as engraved-look decals.

Finishes come from the maker's listings where stated. Most AR parts are black, so they're told apart by shape.

## Lowers
| id | Modeled features | Basis |
|---|---|---|
| aero-m4e1-lower | Billet-look side panels, integrated flared trigger guard, flared magwell, anodized black | Photo est. (Aero M4E1 product photos). Aero sells it in several colors; black was chosen. |
| bcm-lower | Forged mil-spec silhouette, separate pinned trigger guard. This is a complete lower; the installed trigger, grip and stock are separate models. | Photo est. Forged lowers follow the same TDP outline, so the differences are only markings. |
| psa-lower | Forged mil-spec silhouette, pinned guard, slightly lighter black anodize | Photo est. Same TDP outline as above. |
| aero-m5-lower | Same layout scaled 1.12× for .308 (AR-10/SR-25 magwell), integrated guard | Photo est. |

## Uppers
| id | Modeled features | Basis |
|---|---|---|
| aero-m4e1-thr | Angular "billet look" cross-section, side relief cuts, angular forward-assist housing, standard threaded front | Photo est. aeroprecisionusa.com/m4e1-threaded-stripped-upper-receiver-anodized-black says it takes a standard barrel nut. |
| aero-m4e1-enh | Same as the threaded upper, plus the oversized integral threaded front collar that only Aero Enhanced handguards fit | Photo est. Collar diameter is estimated. |
| aero-ar15-upper | Forged M4 flat-top: round lower body, round forward assist, brass deflector, dust cover | Photo est. |
| bcm-upper | Forged M4 flat-top (same TDP shape as other forged uppers), slightly different anodize tone | Photo est. Forged uppers look nearly identical. |
| aero-m5-upper | Forged layout scaled 1.12× for .308 | Photo est. |

## Barrels
All barrels include a low-profile gas block and gas tube placed for their gas system (carbine/mid/rifle, about 6/8/12" ahead of the receiver face, which is approximate).

| id | Profile modeled | Basis |
|---|---|---|
| bcm-16-mid | Government-style: thin under the handguard, 0.750" journal, heavier ahead of the gas block. Manganese phosphate. | Spec: 16", mid gas (bravocompanyusa.com 16-barrels list). Profile is photo est. |
| bcm-16-mid-elw-bfh | ELW continuous taper (heavier at the chamber, thin at the muzzle), 0.625" journal | Spec: BCM page says "continuous taper ... barrel journal measures .625", about 1 lb 6 oz. |
| bcm-16-m4 | M4 profile with the M203 step cut ahead of the gas block, carbine gas | Photo est. |
| bcm-11-5 | Government-style, carbine gas, 11.5" | Photo est. |
| ba-18-rifle | Medium taper, rifle gas, black nitride | Photo est. |
| aero-m5-16 | Heavier .308 contour, 5/8x24 threads, nitride | Photo est. |

## Handguards
| id | Modeled features | Basis |
|---|---|---|
| geissele-mk16-13 | Tall, flat-sided octagonal section; full-length top Picatinny; M-LOK slots on the sides, bottom and lower 45° faces; anti-rotation tabs that reach back onto the upper rail; bottom clamp screws | Spec: 13.5" length, 2.39" height, 1.59" across the quadrants, 1.26" ID (geissele.com 13-5-super-modular-rail-mk16). |
| geissele-mk16-9 | Same section at 9.3" | Spec: Geissele lists 9.3"/10.5"/13.5"/15" lengths. |
| bcm-mcmr-13 | Slim round section with a flat top, full-length rail, flared rear lip, 12 o'clock index tab, M-LOK slots at 3/6/9 and the 45° faces | Spec: 1.3" ID, 1.5" wide, 13.4" overall ("13 in" is the rail length). Sources: BCM and Primary Arms listing. |
| bcm-raider-m13 | Squarer section with double-wall side ribs, front end cap, QD sockets, M-LOK slots at 3/6/9 | Photo est. The BCM page says "double wall extrusion", 11.7 oz. |
| aero-atlas-s1-15 | Round 1.5" section; top rail only at the front and rear (the center is removed) with 12 o'clock indexing grooves; QD sockets at 3/6/9; ATLAS taper-lock nuts and turnbuckle at the bottom rear | Spec: 1.3" ID, 1.5" OD, 15", "eliminated center of top rail", QD at 3/6/9 (aeroprecisionusa.com ar15-s-one-mlok-handguard). |
| aero-enh-15 | Larger octagonal section, full rail, mounts to the Enhanced upper's collar | Photo est. |

## Muzzle devices
| id | Modeled features | Basis |
|---|---|---|
| sf-warcomp-556 | Stepped body with wrench flats, a suppressor-mount shoulder, 3 open tines, top comp ports, DLC black | Spec: 2.7" long, 1/2-28, DLC (surefire.com/warcomp-flash-hider). The diameter isn't published; estimated at 0.92". |
| sf-warcomp-762 | Same design, larger, 5/8-24 | Spec: thread and DLC. Length and diameter are estimated. |
| bcm-comp-mod0 | Cylinder with side ports and three top slots, rounded front | Photo est. |
| aero-a2 | A2 birdcage: five slots with a closed bottom (6 o'clock), phosphate | Photo est., based on the standard A2 layout. |

## Stocks
All of these except the PRS sit on a mil-spec carbine buffer tube (1.148" OD) with its adjustment notches.

| id | Modeled features | Basis |
|---|---|---|
| magpul-moe-sl | Slim, sloping cheek weld, rollover-toe butt pad, QD socket, lock-lever housing | Spec: 7.3" long, 5.3" tall, 1.7" wide (magpul.com moe-sl-carbine-stock-mil-spec). |
| magpul-ctr | Open triangular frame, friction-lock housing and lever under the tube, flat butt | Photo est. |
| magpul-sl-k | Short body with an open frame | Photo est. |
| bcm-stock-mod0 | Slim body with a forward QD socket and rear toe sling slot | Photo est. |
| magpul-prs-g3 | Full-length body on a rifle tube, adjustable cheek riser with posts, aluminum LOP knobs, bottom monopod rail with M-LOK, tall butt plate and pad | Spec: 11.5–12.9" long, rifle tube (retailer copy of the Magpul spec, wingtactical.com). The knobs and riser are photo est. |

## Grips
Rake angles are photo estimates.

| id | Modeled features | Basis |
|---|---|---|
| bcm-grip-mod3 | Near-vertical (~15°), slim front with no finger groove, slight beavertail, textured side panel | Photo est. |
| bcm-grip-mod4 | Reduced A2-style angle (~18°), no beavertail, textured side panel, Mod 4 mark | Photo est. BCM describes a reduced A2-style angle; 18° is estimated. |
| bcm-grip-mod4 | $20.00 | yes (script, BCM page 2026-12-03) | https://bravocompanyusa.com/bcm-grip-mod-4-black/ |
| magpul-moe-grip | ~22° A2-like angle, finger relief, open storage-core bottom, textured panel | Photo est. |
| magpul-k2 | More vertical (~17°), pronounced beavertail at the top rear, storage core | Photo est. |
| dd-grip | ~20°, soft-touch overmold side panels | Photo est. |

## Triggers
These are internal parts, so selecting one fades the receivers to show it.

| id | Modeled features | Basis |
|---|---|---|
| geissele-ssae | Curved bow, black finish, hammer and disconnector, .154" pins | Spec: curved bow, .154" pins, black finish (Primary Arms copy). Externally it's nearly identical to the SSA. |
| geissele-ssa | Same layout, gray phosphate | Photo est. |
| geissele-ssae-lp | Same as the SSA-E with .170" pins | Spec: geissele.com lists a Large Pin version. |
| bcm-pnt | $70.00 | yes (script, BCM page 2026-12-03) | https://bravocompanyusa.com/bcm-pnt-trigger-assembly-ar15/ |
| bcm-pnt | Single stage, curved mil-spec style bow, nickel-Teflon (stainless/steel) | Photo est. Finish approximated as stainless. |
| alg-act | Single stage, curved mil-spec style bow, bright steel | Photo est. The finish is unverified. |

## Bolt carrier groups
| id | Modeled features | Basis |
|---|---|---|
| bcm-bcg | Carrier, bolt head with 7 lugs, staked gas key, cam pin, phosphate | Photo est. |
| aero-bcg | Same layout, black nitride | Photo est. |
| toolcraft-bcg | Same layout, black nitride including the key | Photo est. |
| aero-m5-bcg | Scaled 1.12× for .308 | Photo est. |

## Charging handles
| id | Modeled features | Basis |
|---|---|---|
| radian-raptor | Wide, swept, ambidextrous wings with serrations | Photo est. |
| radian-raptor-lt | Same outline, thinner, with lightening holes | Photo est. |
| bcm-ch-mod4 | Mil-spec T with an enlarged left latch only, serrated | Photo est. |
| geissele-ach | Compact ambidextrous wings with down-turned tips | Photo est. |

## Optics
The height is the optical axis above the rail top.

| id | Modeled features | Basis |
|---|---|---|
| aimpoint-pro-lrp | 4.7" tube with front hood, turret caps, rotary switch and battery cap, flip covers (front solid, rear transparent amber), LRP lever mount | Spec: sight 4.7×1.9×1.9 in, axis height 1.5" (Aimpoint PRO spec sheet). The LRP mount shape is photo est. |
| aimpoint-pro-fast | Same body on a tall twin-upright Unity FAST mount with a built-in rear aperture | Spec: 2.26" height ($599 listing). |
| holosun-510c | Open reflex: base with integrated QD lever, rear housing with a solar panel on top and a side battery tray, titanium hood arch, angled window | Spec: body 3.3×1.68×1.78 in, window 0.91×1.26 in, 1.41" dot height, titanium hood, solar, side tray (holosun.com/products/hs510c). |
| vortex-se16 | 30 mm tube with an objective bell, turret saddle, eyepiece, magnification ring with throw lever, and capped turrets (elevation, windage, illumination). It's drawn on a translucent blue "ghost" mount because the scope ships without one. | Spec: 10.5" long, eyepiece 3.9", mounting length 6.6", objective OD 1.2", eyepiece OD 1.7", magnification ring 1.8", 30 mm tube (Vortex manual). |
| vortex-spitfire3 | Prism box body, front objective and rear eyepiece tubes, rubber eyecup, turrets and illumination knob, integral Picatinny base | Spec: 5.5" long (vortexoptics.com). The rest is photo est. |

## Magazines
| id | Modeled features | Basis |
|---|---|---|
| pmag30-window | Curved 30-round body, translucent side windows, ridge band, dot texture at the bottom, flared floorplate | Photo est. (about 7.6" long). |
| pmag30 | Same without windows | Photo est. |
| lancer-l5awm | Translucent smoke body with visible brass rounds, steel feed lips, black floorplate | Spec: 1.02×2.84×7.32 in, translucent smoke, steel feed lips (Lancer cut sheet and product page). |
| pmag20-lr | Straight, wider .308 body (SR-25 pattern), ridge band | Photo est. |

## Price updates made during this pass
- **SureFire WARCOMP 5.56 and 7.62:** set to $169.00, verified on surefire.com.
- **Lancer L5AWM:** set to $19.99, verified from Lancer's $16.50–$19.99 range.
- **Magpul PRS Gen3:** set to $254.95. This is the MSRP shown on a retailer listing, so it's still marked approx.
- **BCM MCMR-13:** set to $224.95, still approx.
- **Aimpoint PRO:** height set to 1.5" from Aimpoint's spec.


## v3 model pass (2026-10-28)
This pass rebuilt the lower, upper, handguard, stock, grip and optic models, refreshed the materials and lightly touched the barrel, BCG and charging handles. Prices and parts data are unchanged. Everything is still procedural and offline: textures are drawn on small canvases at load time, and no image files are embedded.

### Shared standards used
| Feature | Dimensions used | Source |
|---|---|---|
| Picatinny rail | 0.835" top width, 0.617" base, 45° dovetail flanks, 0.367" tall, 0.206" wide x 0.118" deep recoil grooves on 0.394" centers. Uppers carry T-mark numbers on each lug. | MIL-STD-1913. Numbers confirmed via NRA Shooting Sports USA / Shooting Illustrated and danieldefense.com/wire/m-lok-vs-picatinny. |
| M-LOK slot | 32 mm x 7 mm (1.260" x 0.276"), 2.38 mm (0.094") corner radius, 8 mm web, so 40 mm (1.575") pitch. The slots are real through-cuts in the handguard wall, so the barrel shows through them. | Wikipedia M-LOK page (citing the Magpul spec), Magpul M-LOK FAQ, Daniel Defense article above. |
| Grip angles | MOE-K2 17° and 4.1" receiver-to-bottom, 1.2" max thickness (magpul.com product page). BCM Mod 3 about 20° (photo-measured on billofarms.com; BCM publishes no figure) with forward tang, high beavertail and trap door (bravocompanyusa.com). MOE about 25° and DD about 18° (community lists, approx). | as listed |

### Per-part changes
- **Lowers.** Separate fire-control body and a wider magwell (0.25" step, like forged lowers). The buffer tower is a solid ring with a threaded bore and a buffer-retainer hole. Pin heads sit in TDP positions, with takedown/pivot heads on the right. The bolt catch on the left is a two-pad paddle with serrations on a raised boss; the Aero version has a threaded pin. The serrated mag-release button on the right has a fence (raised ridges on forged lowers, a full fence on the M4E1), and the mag catch end shows on the left. The selector is a hub plus lever with SAFE/FIRE marks. The trigger slot is visible, there's a mag-well opening, and the forged lowers have a raised marking panel. Roll marks are on the left side of the magwell: AERO PRECISION M4E1/M5, BCM / BRAVO COMPANY MFG. / HARTLAND, WI, and PALMETTO STATE ARMORY PA-15. The mil-spec pinned guard is a bent bar with a roll pin and detent. Aero lowers get the integrated oversized guard and a flared magwell that widens at the mouth. *Compare view now shows lowers from the left side, where the marks are.*
- **Uppers.** Bevelled body, true 1913 rail with T-marks, an ejection port with a closed dust cover (rib, latch bump, hinge rod and lugs), and a triangular brass deflector. The forward assist is round on forged uppers, faceted on M4E1, and has a grooved button. Pivot and takedown lugs have through-holes. The front has 1-3/16-16 barrel-nut threads. The M4E1 Enhanced has a threaded collar with wrench notches. Its collar radius was cut to 0.77" so it no longer pokes through the Aero Enhanced handguard; that was a v2 clipping bug.
- **Handguards.** Built from flat wall plates that follow each cross-section, with through-cut M-LOK slots, a solid barrel-nut band at the rear, a front end cap, and a small maker mark on the rear band. MCMR and ATLAS are round tubes with machined flats at 3/4:30/6/7:30/9. MK16 is the 1.59" x 2.39" octagon with M-LOK on 5 faces and anti-rotation tabs. Raider has double-wall ribs and QD sockets. Aero Enhanced has a larger rear band. Rails follow MIL-STD-1913.
- **Stocks.** The carbine buffer tube has a key rib with 6 detent holes, rear threads, a notched castle nut and a receiver end plate with a sling hole. Stock silhouettes are redrawn with curves, and the width tapers toward the toe. MOE SL: rounded rear heel, concave underside sweep, QD sockets, long lock lever. CTR: friction-lock housing and lever, open frame. SL-K: shorter, open frame. BCM Mod 0: rising comb, rear sling slot, QD sockets, BCM GUNFIGHTER moulded mark. PRS Gen3: cheek riser on posts, knurled cheek and LOP wheels, adjustable butt plate, and a bottom monopod rail with M-LOK.
- **Grips.** The top is now level with the receiver tang and the body is sheared back by the grip angle. (v2 rotated the whole grip, which tilted the top.) The grips have rounded 0.13" bevels, a textured (TSP-like bump) side panel, storage-core openings on MOE and K2, a ridged backstrap and beavertail on K2, a forward tang, beavertail and trap door on BCM Mod 3, and soft-touch overmold on DD.
- **Optics.** Aimpoint PRO: hooded body, knurled turret caps on a saddle, serrated rotary knob (left), battery cap (right), flip caps on rubber bands, LRP ring/tower/clamp with throw lever; the FAST version has twin rings. Holosun 510C: base with recoil lug, rear housing with solar panel, hood side frames with the hood opening, angled window, side battery tray, +/− buttons, QD lever. Strike Eagle: serrated magnification ring and throw lever, rubber eyepiece, turret saddle, knurled caps. Spitfire 3x: rounded prism box, objective bell, rubber eyecup, cross-bolt base.
- **Barrel, BCG, charging handle (light).** Barrels get a thread profile at the muzzle, a crown, and a rounded gas block with set-screw holes. The BCG has carrier relief cuts, a bevelled gas key and staked key screws. Charging-handle bases are bevelled.

### Materials
Hard-coat anodize uses metalness 0.3 and roughness ~0.58 with a fine grain roughness map. Phosphate/parkerized is matte grey (roughness 0.72). Nitride and DLC are dark and slick. Polymer has a stipple bump map, grip panels have a coarser TSP bump, and knurled and serrated knobs get diamond and line bump maps. Bevels come from `RoundedBoxGeometry` (added to the bundle) and from the extrude bevels; `bevelOffset` keeps the outlines at the true dimensions.

### Performance (headless, default build)
v2 had 115 draw calls and 8k triangles. v3 has 181 draw calls and 37k triangles, uses 11 small textures, and rebuilds in about 27 ms. That's fine for phones.

## Product links and MSRPs (verified 2026-12-03)

Rule: `price` in the app is the maker's list/MSRP from the product page (or a major retailer's when the maker doesn't sell direct). It is never replaced by live prices; those live in `data/prices.json`.
"Script" means `tools/check_prices.py` read the page on 2026-12-03 (BCM: the page's MSRP field; Magpul/Aero/SureFire/Holosun/Vortex/BA: the listed price; Radian: the struck-through list price). "WebFetch" means a one-off read through a different network, because the site refuses scripts from this box.

| id | MSRP | verified | source |
|---|---|---|---|
| aero-m4e1-lower | $155.00 | yes (script) | https://www.aeroprecisionusa.com/m4e1-stripped-lower-receiver-anodized-black |
| bcm-lower | $525.00 | yes (Bauer Precision product page, 2026-12-03; BCM does not list this itself. Brownells and Primary Arms also list $525. Primary Arms showed a $479.99 sale price, out of stock.) | https://www.bauer-precision.com/bcm-complete-lower-receiver-group-gunfighter-stock-mod-0/ |
| psa-lower | $79.99 | yes (PSA page snapshot via search (PSA blocks scripts): $79.99, in stock online) | https://palmettostatearmory.com/psa-stealth-lower.html |
| aero-m5-lower | $170.00 | yes (script) | https://www.aeroprecisionusa.com/m5-308-stripped-lower-receiver-anodized-black |
| aero-m4e1-thr | $150.00 | yes (script) | https://www.aeroprecisionusa.com/m4e1-threaded-stripped-upper-receiver-anodized-black |
| aero-m4e1-enh | $194.99 | yes (script) | https://www.aeroprecisionusa.com/ar15-m4e1-enhanced-upper-receiver-stripped |
| aero-ar15-upper | $115.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-stripped-upper-receiver-anodized-black |
| bcm-upper | $149.00 | yes (script) | https://bravocompanyusa.com/bcm-m4-upper-receiver-assembly-w-laser-t-markings/ |
| aero-m5-upper | $155.00 | yes (script) | https://www.aeroprecisionusa.com/m5-stripped-upper-receiver-anodized |
| bcm-16-mid | $350.00 | yes (script) | https://bravocompanyusa.com/bcm-standard-16-mid-length-barrel-stripped/ |
| bcm-16-mid-elw-bfh | $463.50 | yes (script) | https://bravocompanyusa.com/bcm-bfh-16-mid-length-enhanced-light-weight-barrel-stripped-625/ |
| bcm-16-m4 | $350.00 | yes (script) | https://bravocompanyusa.com/bcm-standard-16-m4-barrel-stripped/ |
| bcm-11-5 | $350.00 | yes (script) | https://bravocompanyusa.com/bcm-standard-11-5-carbine-barrel-stripped-nfa/ |
| ba-18-rifle | $220.00 | yes (script) | https://www.ballisticadvantage.com/18-223-wylde-spr-stainless-steel-rifle-length-ar-15-barrel-w-ops-12-premium-series.html |
| aero-m5-16 | $240.00 | yes (script) | https://www.aeroprecisionusa.com/308-16-cmv-mid-barrel |
| geissele-mk16-13 | $350.00 | yes (WebFetch of page: "As low as $350.00" (black)) | https://geissele.com/13-5-super-modular-rail-mk16-m-lokr.html |
| geissele-mk16-9 | $300.00 | yes (WebFetch of page: "As low as $300.00" (black)) | https://geissele.com/9-3-super-modular-rail-mk16-m-lokr.html |
| bcm-raider-m13 | $265.00 | yes (script) | https://bravocompanyusa.com/bcm-raider-m13-rail-m-lok-compatible-mounting-slots/ |
| bcm-mcmr-13 | $240.00 | yes (script) | https://bravocompanyusa.com/bcm-mcmr-13-m-lok-compatible-modular-rail/ |
| aero-atlas-s1-15 | $225.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-s-one-mlok-handguard |
| aero-enh-15 | $180.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-enhanced-mlok-handguards |
| sf-warcomp-556 | $169.00 | yes (script) | https://www.surefire.com/warcomp-flash-hider/?sku=WARCOMP-556-1%2F2-28 |
| bcm-comp-mod0 | $100.00 | yes (script) | https://bravocompanyusa.com/bcm-compensator-mod-0-5-56/ |
| aero-a2 | $10.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-a2-flash-hider |
| sf-warcomp-762 | $169.00 | yes (script) | https://www.surefire.com/warcomp-flash-hider/?sku=WARCOMP-762-5%2F8-24 |
| magpul-moe-sl | $69.95 | yes (script) | https://magpul.com/moe-sl-carbine-stock-mil-spec.html |
| magpul-ctr | $69.95 | yes (script) | https://magpul.com/ctr-carbine-stock-mil-spec.html |
| magpul-sl-k | $49.95 | yes (script) | https://magpul.com/moe-sl-k-stock-mil-spec.html |
| bcm-stock-mod0 | $60.00 | yes (script) | https://bravocompanyusa.com/bcm-stock-mod-0-black/ |
| magpul-prs-g3 | $259.95 | yes (script) | https://magpul.com/prs-gen3-precision-adjustable-stock.html |
| bcm-grip-mod3 | $22.00 | yes (script) | https://bravocompanyusa.com/bcm-grip-mod-3-black/ |
| magpul-moe-grip | $21.95 | yes (script) | https://magpul.com/moe-grip-ar15-m4.html |
| magpul-k2 | $21.95 | yes (script) | https://magpul.com/moe-k2-grip-ar15-m4.html |
| dd-grip | $40.00 | yes (WebFetch of page: $40.00) | https://danieldefense.com/daniel-defense-pistol-grip-black.html |
| geissele-ssae | $250.00 | yes (WebFetch of page: $250.00) | https://geissele.com/super-semi-automatic-enhanced-ssa-e-trigger.html |
| geissele-ssa | $250.00 | yes (WebFetch of page: $250.00) | https://geissele.com/super-semi-automatic-ssar-trigger.html |
| geissele-ssae-lp | $310.00 | yes (WebFetch of page: $310.00 (out of stock)) | https://geissele.com/super-semi-automatic-enhanced-ssa-e-trigger-large-pin.html |
| bcm-pnt | $70.00 | yes (script, BCM page 2026-12-03) | https://bravocompanyusa.com/bcm-pnt-trigger-assembly-ar15/ |
| alg-act | $88.00 | yes (WebFetch of Geissele page: $88.00 (out of stock); algdefense.com itself refuses all requests) | https://geissele.com/alg-combat-trigger-act.html |
| bcm-bcg | $214.00 | yes (script) | https://bravocompanyusa.com/bcm-bolt-carrier-group-mpi-auto/ |
| aero-bcg | $165.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-556-bolt-carrier-group |
| toolcraft-bcg | $119.95 | **approx** (retailer list price only (Toolcraft sells OEM only); kept approx) | https://dirtybirdusa.com/products/toolcraft-223-5-56-300-blk-m16-profile-bolt-carrier-group-black-nitride/ |
| aero-m5-bcg | $260.00 | yes (script) | https://www.aeroprecisionusa.com/308-bcg-black-nitride |
| radian-raptor | $104.95 | yes (script) | https://radianweapons.com/product/raptor |
| radian-raptor-lt | $79.95 | yes (script) | https://radianweapons.com/product/raptor-lt |
| bcm-ch-mod4 | $80.00 | yes (script) | https://bravocompanyusa.com/bcm-asymmetric-mk2-charging-handle-medium-latch-5-56mm-223/ |
| geissele-ach | $110.00 | yes (Geissele charging-handle listing: ACH "As low as $110.00" (black); product page itself not opened) | https://geissele.com/airborne-charging-handle-ach.html |
| aimpoint-pro-lrp | $512.00 | yes (WebFetch of page: "Online Price $512.00") | https://aimpoint.us/patrol-rifle-optic-pro-red-dot-reflex-sight-lrp-mount/ |
| aimpoint-pro-fast | $599.00 | yes (Aimpoint page text via search: $599 (item 200977FSTPROB)) | https://aimpoint.us/patrol-rifle-optic-pro-red-dot-reflex-sight-unity-tactical-fast-pro-2-26-mount-with-built-in-rear-iron-sight/ |
| holosun-510c | $364.69 | yes (script) | https://www.holosun.com/products/hs510c |
| vortex-se16 | $499.99 | yes (script) | https://vortexoptics.com/vortex-strike-eagle-1-6x24-ar-bdc3.html |
| vortex-spitfire3 | $579.99 | yes (script) | https://vortexoptics.com/spitfire-hd-gen-ii-3x-prism-scope.html |
| pmag30-window | $18.95 | yes (script) | https://magpul.com/pmag-30-ar-m4-gen-m3-window.html |
| pmag30 | $15.95 | yes (script) | https://magpul.com/pmag-30-ar-m4-gen-m3.html |
| lancer-l5awm | $19.99 | yes (WebFetch of page: "$16.50 – $19.99" price range, marked Sale; $19.99 kept as list) | https://lancer-systems.com/product/l5awm-30-magazine/ |
| pmag20-lr | $23.95 | yes (script) | https://magpul.com/pmag-20-lr-sr-gen-m3.html |

### Not verified / still approx
- `toolcraft-bcg` ($119.95): Toolcraft sells to OEMs, so there is no maker MSRP. This is Dirty Bird's retail price.

### Complete lowers (bundled parts)
- `bcm-lower` is BCM part LRG-STK-MOD-0-BLK (UPC 812526020369), a complete lower, not a stripped receiver. Price $525 verified 2026-12-03 on Bauer Precision (JSON-LD / product:price). BCM.com does not list complete lowers. Brownells lists the same SKU at $525 (out of stock). Primary Arms listed $479.99 / $525, out of stock, but its page is not readable by the price script.
- Ships with: BCM PNT trigger, BCM Grip Mod 4, BCM Stock Mod 0, lower parts kit, enhanced trigger guard, mil-spec carbine buffer tube, USGI H buffer and spring, QD endplate, staked castle nut. Sources: Primary Arms product description (Mod 4 grip, PNT, Mod 0 stock, H buffer, QD endplate, staked nut) and Bauer / Brownells listings, all 2026-12-03.
- New catalog parts: `bcm-pnt` $70 MSRP (bravocompanyusa.com/bcm-pnt-trigger-assembly-ar15/, script 2026-12-03) and `bcm-grip-mod4` $20 MSRP (bravocompanyusa.com/bcm-grip-mod-4-black/, script 2026-12-03). The Mod 4 grip angle is photo-estimated at 18° (BCM describes a reduced A2-style angle).
- Selecting a part with `includes:[{slot, part}]` auto-fills those slots at $0. The same data shape is used by the complete uppers (see v4 below).

### Parts whose product changed to match what the maker really sells
- `bcm-upper`: BCM sells an upper receiver assembly (with laser T-markings), not a bare stripped upper.
- `ba-18-rifle`: Ballistic Advantage lists its 18" .223 Wylde rifle barrels as Premium Series, so the listing used is the 18" SPR stainless w/ OPS 12.
- `bcm-ch-mod4`: BCM's current page for this style is the Asymmetric MK2 charging handle (medium latch).
- `vortex-spitfire3`: current product is the Spitfire HD Gen II 3x (was listed as the older $449.99 Spitfire).
- `alg-act`: sold through Geissele's site now.
- Aero BCG, M5 BCG and the Aero handguards use one specific finish/length (named in the part name).

### Price tracking
`tools/check_prices.py` (stdlib Python) runs daily from `.github/workflows/prices.yml` and writes `data/prices.json` and `data/history.json`. It makes one request per second and one try per part, and never works around a block. Sites that refuse scripts (status `blocked`) keep showing MSRP only: palmettostatearmory.com, geissele.com, aimpoint.us, danieldefense.com (401), lancer-systems.com (JS challenge). Aero in-stock comes from the page's `is_salable` flag, because the visible stock label is filled in by JavaScript. BCM's "Your Price" runs below its MSRP on most parts, so BCM parts will often show a sale badge.

## v4: more parts and complete uppers (2026-12-03)

### New product links and MSRPs

| id | MSRP | verified | source |
|---|---|---|---|
| ba-lower | $130.00 | yes (script) | https://www.ballisticadvantage.com/ar15-lower-receiver.html |
| ba-enh-lower | $155.00 | yes (script) | https://www.ballisticadvantage.com/ba-ar-15-enhanced-lower-receiver.html |
| ba-enh-upper | $174.99 | yes (script) | https://www.ballisticadvantage.com/ba-ar-15-enhanced-upper-receiver.html |
| bcm-urg-16-mid-mcmr15 | $1,020.35 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-standard-16-mid-length-upper-receiver-group-w-bcm-mcmr-15-handguard/ |
| bcm-urg-bfh-16-mid-mcmr15 | $1,103.95 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-bfh-16-mid-length-upper-receiver-group-w-mcmr-15-handguard/ |
| bcm-urg-14-5-mid-mcmr13 | $1,009.35 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-standard-14-5-mid-length-upper-receiver-group-w-mcmr-13-handguard/ |
| bcm-urg-11-5-mcmr10 | $998.35 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-standard-11-5-carbine-upper-receiver-group-w-bcm-mcmr-10-handguard/ |
| aero-urg-m4e1-rone | $655.00 | yes (script) | https://www.aeroprecisionusa.com/m4e1-threaded-16in-556-mid-length-complete-upper-atlas-rone |
| dd-urg-ddm4v7 | $1,379.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/ddm4-v7-upper-receiver-group.html |
| bcm-14-5-mid | $350.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-standard-14-5-mid-length-barrel-stripped/ |
| bcm-bfh-16-mid | $463.50 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-bfh-16-mid-length-barrel-stripped/ |
| aero-16-mid-556 | $185.00 | yes (script) | https://www.aeroprecisionusa.com/556-16-mid-cmv-barrel |
| aero-11-5-gov | $165.00 | yes (script) | https://www.aeroprecisionusa.com/11-5-5-56-government-profile-cmv-barrel-carbine-length |
| ba-10-5-gov | $150.00 | yes (script) | https://www.ballisticadvantage.com/10-5-5-56-government-profile-carbine-length-ar-15-barrel-modern-series.html |
| dd-16-gov | $394.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/16-5-56mm-1-7-gov-profile.html |
| bcm-mcmr-15 | $250.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-mcmr-15-m-lok-compatible-modular-rail/ |
| bcm-mcmr-10 | $230.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-mcmr-10-m-lok-compatible-modular-rail/ |
| aero-r-one-15 | $225.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-r-one-mlok-handguard |
| aero-r-one-12-7 | $215.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-r-one-mlok-handguard |
| aero-r-one-10-3 | $205.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-10-3-atlas-r-one-m-lok-handguard-anodized-black |
| dd-mfr-15 | $407.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/mfrtm-15-0-m-lokr-rail.html |
| bcm-a2-fh | $8.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/flash-hider-a2/ |
| bcm-comp-mod2 | $100.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-compensator-mod-2-5-56/ |
| bcm-comp-mod4 | $100.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-compensator-mod-4-5-56/ |
| dd-fs | $61.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/daniel-defense-flash-suppressor-assembly.html |
| bcm-stock-mod3 | $55.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-stock-mod-3-black/ |
| magpul-str | $94.95 | yes (script) | https://magpul.com/str-carbine-stock-mil-spec.html |
| magpul-moe-sl-s | $94.95 | yes (script) | https://magpul.com/moe-sl-s-carbine-stock-mil-spec.html |
| aero-a2-stock | $65.00 | yes (script) | https://www.aeroprecisionusa.com/a2-fixed-buttstock-black |
| bcm-grip-mod2 | $35.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-grip-mod-2-modular-black/ |
| bcm-jc-mod4 | $22.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-jack-carr-mod-4-pistol-grip-black/ |
| magpul-moe-sl-grip | $21.95 | yes (script) | https://magpul.com/moeslgrip-ar15-m4.html |
| magpul-k2-plus | $24.95 | yes (script) | https://magpul.com/moe-k2-plus-grip-ar15-m4.html |
| geissele-g2s | $170.00 | yes (script, Aero listing; maker site blocked) | https://www.aeroprecisionusa.com/geissele-2-stage-trigger |
| geissele-s3g | $245.00 | yes (script, Aero listing; maker site blocked) | https://www.aeroprecisionusa.com/geissele-super-3-gun-s3g-trigger |
| alg-qms | $68.25 | yes (script, Aero listing; maker site blocked) | https://www.aeroprecisionusa.com/alg-defense-quality-mil-spec-trigger-qms |
| bcm-ast-bcg | $264.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-ast-bolt-carrier-group-mpi-auto/ |
| dd-bcg | $265.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/complete-bolt-carrier-group.html |
| aero-ch | $24.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-charging-handle |
| aero-ch-ambi | $105.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-ambi-charging-handle |
| aero-breach-ambi | $94.00 | yes (script) | https://www.aeroprecisionusa.com/ar15-breach-ambi-charging-handle-w-small-lever-black |
| bcm-ch-ambi-mk2 | $96.00 | yes (script: BCM MSRP field) | https://bravocompanyusa.com/bcm-ambidextrous-mk2-charging-handle-medium-latch-5-56mm-223/ |
| dd-grip-n-rip | $125.00 | yes (page price via search; DD blocks the script) | https://danieldefense.com/grip-n-rip-ar15-charging-handle.html |
| holosun-he510c-gr | $399.99 | yes (script) | https://www.holosun.com/products/he510c-gr |
| vortex-se18 | $559.99 | yes (script) | https://vortexoptics.com/vortex-strike-eagle-1-8x24-ar-bdc3.html |
| vortex-pst16 | $899.99 | yes (script) | https://vortexoptics.com/vortex-viper-pst-gen-2-1-6x24-riflescope.html |
| vortex-venom16 | $449.99 | yes (script) | https://vortexoptics.com/riflescopes-venom-1-6x24.html |
| vortex-razor-g3 | $3,999.99 | yes (script) | https://vortexoptics.com/vortex-razor-hd-gen-iii-1-10x24-riflescope.html |
| pmag40 | $23.95 | yes (script) | https://magpul.com/pmag-40-ar-m4-gen-m3.html |
| pmag20 | $15.95 | yes (script) | https://magpul.com/pmag-20-ar-m4-gen-m3.html |
| pmag10 | $15.95 | yes (script) | https://magpul.com/pmag-10-ar-m4-gen-m3.html |
| pmag-d60 | $139.95 | yes (script) | https://magpul.com/pmag-d-60-ar-m4-gen-m3.html |

Notes:
- Price convention is unchanged: `price` is the maker's list/MSRP. BCM's pages show a lower "Your Price"; that goes in `data/prices.json` as the live price.
- Daniel Defense (6 parts: `dd-urg-ddm4v7`, `dd-16-gov`, `dd-mfr-15`, `dd-fs`, `dd-bcg`, `dd-grip-n-rip`) blocks the checker (403/401), so those prices came from DD's page text via search (DD says "starting at" for the URG and the barrel). They are `track:false`: shown with a link, never price-checked.
- Geissele G2S/S3G and ALG QMS use Aero Precision's listing (Geissele's own site blocks scripts). Pin size (.154) and stage count come from the makers' published specs, not the Aero page.
- `ba-10-5-gov`: Ballistic Advantage has no 10.3" barrel page, so the 10.5" is the short one. `aero-r-one-10-3` covers the 10.3" handguard.
- `vortex-venom16`: the page shows $449.99 now.
- Stock status when checked: BCM 14.5/BFH barrels, BCM 11.5 URG, Aero R-ONE handguards, Aero URG, Geissele G2S/S3G, Aero charging handles, and BA enhanced lower/upper were out of stock.

### Complete uppers (`includes` on the upper slot)
| id | MSRP | includes (catalog parts) | not included |
|---|---|---|---|
| bcm-urg-16-mid-mcmr15 | $1,020.35 | bcm-16-mid, bcm-mcmr-15, bcm-a2-fh | BCG, charging handle |
| bcm-urg-bfh-16-mid-mcmr15 | $1,103.95 | bcm-bfh-16-mid, bcm-mcmr-15, bcm-a2-fh | BCG, charging handle |
| bcm-urg-14-5-mid-mcmr13 | $1,009.35 | bcm-14-5-mid, bcm-mcmr-13, bcm-a2-fh | BCG, charging handle |
| bcm-urg-11-5-mcmr10 | $998.35 | bcm-11-5, bcm-mcmr-10, bcm-a2-fh | BCG, charging handle |
| aero-urg-m4e1-rone | $655.00 | aero-16-mid-556, aero-r-one-15 | muzzle, BCG, charging handle |
| dd-urg-ddm4v7 | $1,379.00 | dd-16-gov, dd-mfr-15, dd-fs, dd-bcg, dd-grip-n-rip | nothing |
- BCM's page text does not list contents. The A2 flash hider is in the option list and Primary Arms' description of the same group says A2 included, no BCG/CH (BCM's free-BCG offer is a limited-time option defaulting to None). Gas block + tube is part of every complete upper but is not a slot, so the barrel's `gas` spec covers it.
- All six upper models use the receiver only; the included barrel, handguard and muzzle are the separate catalog parts, so swapping them works and shows the real price.
- Skipped: a PSA complete upper (its 13.5" LW M-LOK rail is not sold alone, so the bundled price cannot be verified, and their BCG/CH uppers do not name exact parts).
- Build guide skips the barrel, handguard, muzzle and BCG/charging steps for included parts and shows a "Complete upper already assembled" step. A swapped part gets its normal install step plus a spare note.
- Compatibility: SBR/NFA warning still fires for 14.5", 11.5" and 10.5" barrels; an info note appears when a complete upper has no BCG/charging handle; an info note appears when you swap an included part.

### v4 model basis
| id | Modeled features / basis |
|---|---|
| ba-lower | Same forged TDP outline as other forged lowers, BA roll marks |
| ba-enh-lower | Integrated flared guard and magwell; BA roll marks. Shape photo-estimated |
| ba-enh-upper | Angular billet-style upper (same model as the M4E1 look). Photo-estimated |
| bcm-urg-16-mid-mcmr15 | Complete upper: receiver model only; parts shown are the included catalog parts |
| bcm-urg-bfh-16-mid-mcmr15 | Complete upper: receiver model only; parts shown are the included catalog parts |
| bcm-urg-14-5-mid-mcmr13 | Complete upper: receiver model only; parts shown are the included catalog parts |
| bcm-urg-11-5-mcmr10 | Complete upper: receiver model only; parts shown are the included catalog parts |
| aero-urg-m4e1-rone | Complete upper: receiver model only; parts shown are the included catalog parts |
| dd-urg-ddm4v7 | Complete upper: receiver model only; parts shown are the included catalog parts |
| bcm-14-5-mid | Gov-profile body, mid-length gas, 14.5". Length is spec; profile photo-estimated |
| bcm-bfh-16-mid | Heavier profile than the Standard barrel. Profile photo-estimated |
| aero-16-mid-556 | Gov-profile body, mid gas, 16" (spec); finish photo-estimated |
| aero-11-5-gov | Gov profile, carbine gas, 11.5" (spec) |
| ba-10-5-gov | Gov profile, carbine gas, 10.5" (spec) |
| dd-16-gov | Gov profile, mid gas, 16" (spec) |
| bcm-mcmr-15 | Same MCMR design as the MCMR-13 model, 15" long |
| bcm-mcmr-10 | Same MCMR design, 10" long |
| aero-r-one-15 | ATLAS R-ONE: round-flat profile, full top rail, taper-lock nuts. Photo-estimated |
| aero-r-one-12-7 | Same R-ONE model, 12.7" long |
| aero-r-one-10-3 | Same R-ONE model, 10.3" long |
| dd-mfr-15 | Octagonal M-LOK rail, full top rail, 15" (spec). Profile photo-estimated |
| bcm-a2-fh | A2 birdcage (5 slots) |
| bcm-comp-mod2 | Cylinder with side and top ports. Photo-estimated |
| bcm-comp-mod4 | Cylinder with 3 open tines and top ports. Photo-estimated |
| dd-fs | Slotted flash suppressor, 1.875" (spec length) |
| bcm-stock-mod3 | Mod 0 silhouette with Mod 3 mark. Photo-estimated, so the real Mod 3 differs in small details |
| magpul-str | CTR silhouette with STR storage lid. Photo-estimated |
| magpul-moe-sl-s | SL-K silhouette with SL-S mark. Photo-estimated |
| aero-a2-stock | Fixed A2 outline on a rifle buffer tube. Photo-estimated |
| bcm-grip-mod2 | Mod 3 shape plus modular backstrap block. Photo-estimated |
| bcm-jc-mod4 | Mod 4 shape with Jack Carr mark |
| magpul-moe-sl-grip | Same shape as the MOE grip. Photo-estimated |
| magpul-k2-plus | K2 shape with extended beavertail. Photo-estimated |
| geissele-g2s | Flat shoe, two-stage hammer/sear layout. Photo-estimated |
| geissele-s3g | Curved shoe. Photo-estimated |
| alg-qms | Single-stage mil-spec layout. Photo-estimated |
| bcm-ast-bcg | Standard BCG model, dark finish |
| dd-bcg | Standard BCG model, phosphate carrier and nitride bolt |
| aero-ch | Single-latch charging handle |
| aero-ch-ambi | Ambidextrous latches |
| aero-breach-ambi | Ambi with small levers |
| bcm-ch-ambi-mk2 | Ambi MK2, medium latches |
| dd-grip-n-rip | Ambi latches with large finger wings |
| holosun-he510c-gr | Same model as the HS510C (the green-dot version looks the same from outside) |
| vortex-se18 | 30mm LPVO, length 10.6" is approx |
| vortex-pst16 | 30mm LPVO, length 10.9" is approx |
| vortex-venom16 | 30mm LPVO, length 10.4" is approx |
| vortex-razor-g3 | 34mm-class LPVO, length 10.8" is approx |
| pmag40 | 9.5" tall, more curve (approx) |
| pmag20 | 5.6" (approx) |
| pmag10 | 4.4" (approx) |
| pmag-d60 | Single drum, axis fore-aft (along the bore). Official specs: 7.4" overall height, 4.1" width. Short STANAG tower (~3.25") + 4.1" diameter × 4.5" long drum body, rear flush with the magwell, hangs clear of the grip. End caps with 4 bumper lugs, front loading lever, rear MagLevel window. Proportions from Magpul product photos and GIS (2026-12-04). The previous model was a single disc facing the camera (axis left-right); that is now fixed. |

## v5: section tabs, suppressors and accessories (2026-12-03)

Build pane now has section tabs: **Lower** (lower, trigger, grip, safety selector, stock, magazine), **Upper** with sub-tabs **Upper parts** (upper, barrel, handguard, muzzle device, suppressor, BCG, charging handle, optic, optic mount/riser, rear sight/BUIS set, front sight) and **Rail** (weapon light, light mount, pressure switch, laser/IR, foregrip/hand stop, sling mount, rail covers), **Accessories** (sling) and **All**. Share links are now `#b=v2;...` (same format plus the new slots); `v1` links still load.

### Price sources and caveats
- Prices read from the maker's page on 2026-12-03 unless noted. Sale prices were not used: Radian Talon ($64.95 list, $55.21 sale), Vortex Precision Extended Cantilever ($349.99 MSRP, $234.99 sale), BCM grips/QD ($21/$20 list, sale lower).
- Dealer prices (maker blocks checks or has no price): SilencerCo Saker 556 ASR and ASR Flash Hider (Silencer Shop, SKU AC141), Cloud Defensive REIN 2.0 (Bauer Precision, OD Green page), Unity Hot Button (Arisaka Defense).
- Not tracked live (`track:false`): SilencerCo Omega 300 ($699 from SilencerCo's listing via search; silencerco.com returns 403), Streamlight HL-X ($264.28 approx, MSRP from dealer listings; Streamlight loads prices by script), Modlite OKW-18650 package ($309 approx, search result; modlite.com 403), Saker 556 ASR and ASR flash hider (Silencer Shop pages are not parseable by the checker).
- HUXWRX FLOW 556 Ti: MSRP $1,624 is for the kit with one Flash Hider-QD 556 1/2x28 (so the builder marks that hider as included). Rugged Razor556 ships with the 5.56 M2 brake (1/2x28) per Rugged, also marked included.
- KAC MCQ-1 page: 4.43" OAL, adds 3.85", 13.9 oz. CGS Hyperion: 9.5", 15.1 oz, 1.75" dia, 5/8x24. HUX FLOW: 6.8", 1.8" dia, 11.4 oz. Omega 300: 6.98", 1.57" (search).
- Mount heights from maker pages: Unity FAST LPVO 2.05" (30 or 34mm rings), KAC 30mm and 34mm 1.5", Vortex PEC 1.574". Holosun 510C spacer: height not listed (3D uses a 0.25" estimate, and the builder says so).
- SureFire M600DF and M300C ship with the M75 thumbscrew Picatinny mount; M640DFT-PRO ships with a low-profile mount with Picatinny and M-LOK cleats (SureFire pages).
- Skipped: Wilcox RAID Xe (no public price), Steiner DBAL-D2 (left out as likely restricted), Daniel Defense and Geissele accessories (sites block checks), Troy BUIS (site did not respond), Scalarworks LEAP and Unity FAST Micro/risers (they fit micro red dots this catalog doesn't carry yet).

### Suppressor mounting rules used
SureFire SOCOM cans fit SOCOM devices (WARCOMP, SOCOM 3-Prong). Dead Air Sandman fits KeyMo. Rugged fits Rugged devices (M2, R3). HUXWRX fits HUX QD devices. Saker ASR fits SilencerCo ASR devices. KAC MCQ-1 fits KAC QDC devices. Omega 300 and Hyperion are direct thread (5/8x24 as shipped). 5.56-only cans are blocked on AR-10/.308.

### NFA status text (Dec 2026)
- One Big Beautiful Bill Act (signed July 4, 2025): $0 NFA tax for suppressors, SBRs, SBSs and AOWs from Jan 1, 2026.
- After a federal court ruling (N.D. Tex., Aug 2026), ATF said on Oct 9, 2026 it will not enforce NFA registration/tax-stamp requirements for those items. Enforcement policy, not repeal. Dealers still use a 4473 + NICS; state and local law still applies.
- Sources: hookandbarrel.com (Oct 19, 2026 article), help.silencershop.com tax-stamp article. The builder's SBR warning and the suppressor note share one string (`NFA_NOW` in template.html); update it if the law changes.

### 3D models (procedural)
Suppressors: lathe body at the listed length/diameter, mount collar, flats or flutes, brand + model printed on the right side; the can sits over the muzzle device (QD) or on the threads (direct thread). Muzzle mounts: 3- or 4-prong hiders or ported brakes with a mount collar. Lights: tail cap, knurled body, head at the listed diameter, lens; HL-X and REIN get an integral clamp. Mounts: Picatinny base with ring uprights at the mount's listed height; LPVO models drop their blue stand-in mount when a real mount is picked and sit at the mount height. BUIS: folding towers, front sight placed at the handguard's front; KAC offset set rotated 45°. Laser boxes with 2–3 apertures on the top rail front. Foregrips/hand stops from side profiles. QD sockets, rail cover panels, and a flat 1.25" sling strap draped from the front sling mount to the stock. Shapes are photo-estimated; dimensions are maker figures where listed above.

### v5 parts (82 new)
| Slot | id | Part | MSRP | Link |
|---|---|---|---|---|
| selector | radian-talon | Radian Weapons Talon 45/90 Ambidextrous Safety Selector – 2 Lever Kit | $64.95 | https://radianweapons.com/product/talon-4590-2-lever-kit |
| selector | bad-elite-ambi | Battle Arms Development BAD-ASS ELITE Ambidextrous Safety Selector Kit | $84.95 | https://battlearmsdevelopment.com/shop/bad-ass-elite-bad-ass-elite-ambidextrous-safety-selector-kit-lightweight-billet-aluminum-standard-and-short-levers-reversible-9060-degrees-with-fiber-optic-channel-299 |
| selector | fcd-sf50q | Forward Controls Design SF-50Q 50° Single-Sided Semi-Auto Safety (offset lever) | $67.50 | https://www.forwardcontrolsdesign.com/SF-50Q-50-degree-single-sided-semi-auto-safety-Q-offset-lever_p_659.html |
| selector | fcd-sf90 | Forward Controls Design SF-90 Single-Sided Semi-Auto Safety (non-offset lever) | $67.50 | https://www.forwardcontrolsdesign.com/SF-90-single-sided-semi-auto-safety-non-offset-lever_p_660.html |
| suppressor | sf-socom556-rc2 | SureFire SOCOM556-RC2 Suppressor | $1,329.00 | https://www.surefire.com/socom556-rc2/ |
| suppressor | sf-socom556-mini2 | SureFire SOCOM556-MINI2 Suppressor | $1,329.00 | https://www.surefire.com/socom556-mini2/ |
| suppressor | sf-socom556-sb2 | SureFire SOCOM556-SB2 Suppressor | $1,349.00 | https://www.surefire.com/socom556-sb2/ |
| suppressor | sf-socom556-rc4 | SureFire SOCOM556-RC4 Suppressor | $1,549.00 | https://www.surefire.com/socom556-rc4/ |
| suppressor | deadair-sandman-s | Dead Air Sandman-S Suppressor (7.62, KeyMo) | $999.00 | https://deadairsilencers.com/silencers/sandman-s/ |
| suppressor | deadair-sandman-l | Dead Air Sandman-L Suppressor (7.62, KeyMo) | $1,099.00 | https://deadairsilencers.com/silencers/sandman-l/ |
| suppressor | rugged-razor556 | Rugged Suppressors Razor556 Suppressor (includes M2 brake) | $836.00 | https://www.ruggedsuppressors.com/razor556tm |
| suppressor | hux-flow556ti | HUXWRX FLOW 556 Ti Suppressor Kit (includes Flash Hider-QD 1/2x28) | $1,624.00 | https://huxwrx.com/flow-556-ti |
| suppressor | sico-omega300 | SilencerCo Omega 300 Suppressor (direct thread) | $699.00 | https://silencerco.com/silencers/omega-300/ |
| suppressor | sico-saker556-asr | SilencerCo Saker 556 ASR Suppressor | $797.00 | https://www.silencershop.com/silencerco-saker-556-asr.html |
| suppressor | cgs-hyperion | CGS Group Hyperion Suppressor (titanium, 5/8x24 direct thread) | $1,999.00 | https://cgsgroup.com/product/hyperion/ |
| suppressor | kac-mcq1 | Knight's Armament 5.56mm MCQ-1 Suppressor | $1,275.00 | https://www.knightarmco.com/36001/shop/signature-reduction/rifle-suppressors/5-56mm/5-56mm-mcq1 |
| mount | unity-fast-lpvo | Unity Tactical FAST LPVO Scope Mount (30mm or 34mm rings) | $369.00 | https://unitytactical.com/product/fast-lpvo/ |
| mount | kac-30mm-mount | Knight's Armament 30mm 1-Piece Scope Mount | $408.99 | https://www.knightarmco.com/1949/shop/sighting/optic-mounts/30mm/30-mm-mount-2 |
| mount | kac-34mm-mount | Knight's Armament 34mm 1-Piece Scope Mount | $481.14 | https://www.knightarmco.com/1947/shop/sighting/optic-mounts/34mm/34mm-mount-k |
| mount | vortex-pec30 | Vortex Precision Extended Cantilever 30mm Mount | $349.99 | https://vortexoptics.com/precision-extended-cantilever-mount-30-mm-2022.html |
| mount | vortex-pec34 | Vortex Precision Extended Cantilever 34mm Mount | $349.99 | https://vortexoptics.com/precision-extended-cantilever-mount-34-mm-2022.html |
| mount | holosun-510c-spacer | Holosun 510C Spacer Riser Plate | $23.52 | https://www.holosun.com/products/510c-spacer |
| buis | magpul-mbus3-rear | Magpul MBUS 3 Sight – Rear | $59.95 | https://magpul.com/mbus-3-sight-rear.html |
| buis | magpul-mbuspro-rear | Magpul MBUS Pro Sight – Rear | $124.95 | https://magpul.com/mbus-pro-sight-rear.html |
| buis | scalarworks-peak01 | Scalarworks PEAK/01 Fixed Iron Sights (front + rear) | $129.00 | https://scalarworks.com/shop/iron-sights/peak-01/ |
| buis | scalarworks-peak02 | Scalarworks PEAK/02 Folding Iron Sights (front + rear) | $129.00 | https://scalarworks.com/shop/iron-sights/peak-02/ |
| buis | kac-45-offset | Knight's Armament 45° Offset Folding Micro Sights, 200-600 m (kit) | $350.83 | https://www.knightarmco.com/12642/shop/sighting/buis/offset/45-offset-folding-micro-sights |
| buisf | magpul-mbus3-front | Magpul MBUS 3 Sight – Front | $39.95 | https://magpul.com/mbus-3-sight-front.html |
| buisf | magpul-mbuspro-front | Magpul MBUS Pro Sight – Front | $104.95 | https://magpul.com/mbus-pro-sight-front.html |
| light | sf-m600df | SureFire M600DF Scout Light (M75 Picatinny mount) | $399.00 | https://www.surefire.com/m600df-scout-light-weaponlight/ |
| light | sf-m640dft-pro | SureFire M640DFT-PRO Turbo Scout Light Pro | $419.00 | https://www.surefire.com/m640dft-pro-turbo-scout-light-pro/ |
| light | sf-m300c | SureFire M300C Mini Scout Light (M75 Picatinny mount) | $499.00 | https://www.surefire.com/m300c/ |
| light | streamlight-hlx | Streamlight ProTac Rail Mount HL-X | $264.28 approx | https://www.streamlight.com/products/detail/protac-rail-mount-hl-x |
| light | cloud-rein2 | Cloud Defensive REIN 2.0 Complete Kit (Picatinny mount + switch) | $379.99 | https://www.bauer-precision.com/cloud-defensive-rein-gen-2-complete-kit-od-green/ |
| light | modlite-okw | Modlite OKW-18650 Light Package | $309.00 approx | https://modlite.com/products/modlite-okw-18650-rifle-light-packages |
| lightmount | arisaka-inline-mlok | Arisaka Defense Inline Scout Mount M-LOK | $45.00 | https://arisakadefense.com/inline-scout-mount-m-lok/ |
| lightmount | arisaka-offset-mlok | Arisaka Defense Offset Scout Mount M-LOK | $50.00 | https://arisakadefense.com/offset-scout-mount-m-lok/ |
| lightmount | arisaka-inline-pic | Arisaka Defense Inline Scout Mount Picatinny | $50.00 | https://arisakadefense.com/inline-scout-mount-picatinny/ |
| lightmount | sf-m-mlok-s | SureFire M-MLOK-S Scout Light Pro M-LOK Mount | $70.00 | https://www.surefire.com/m-mlok-s-scout-light-pro-m-lok-mount/ |
| lightmount | sf-m-1913-s | SureFire M-1913-S-BK Scout Light Pro Picatinny Mount | $70.00 | https://www.surefire.com/m-1913-s-bk-scout-light-pro-picatinny-mount/ |
| lightmount | kac-mlok-scout | Knight's Armament M-LOK Scout Light Mount | $68.61 | https://www.knightarmco.com/12402/shop/accessories/control-accessories-m-lok/m-lok-scout-light-mount |
| switch | unity-axon | Unity Tactical AXON Light Switch | $154.00 | https://unitytactical.com/product/axon/ |
| switch | unity-axon-sl | Unity Tactical AXON SL Light Switch | $114.00 | https://unitytactical.com/product/axon-sl/ |
| switch | unity-axon-xl | Unity Tactical AXON XL Light + Laser Switch | $349.00 | https://unitytactical.com/product/axon-xl/ |
| switch | unity-modbutton-lite | Unity Tactical MODBUTTON LITE | $86.00 | https://unitytactical.com/product/modbutton-lite/ |
| switch | unity-hot-button | Unity Tactical Hot Button Rail Mount (remote switch) | $108.00 | https://arisakadefense.com/products/unity-hot-button-rail-mount.html |
| switch | sf-st07 | SureFire ST07 Tape Switch | $74.00 | https://www.surefire.com/st07/ |
| switch | sf-xm07 | SureFire XM07 Remote Switch | $185.00 | https://www.surefire.com/xm07/ |
| switch | sf-ds-sr07 | SureFire DS-SR07 Dual Switch | $223.00 | https://www.surefire.com/ds-sr07/ |
| laser | holosun-le321-gr | Holosun LE321-GR Green + IR Laser & IR Illuminator | $1,235.28 | https://www.holosun.com/products/le321-gr |
| laser | holosun-le221-gr | Holosun LE221-GR Dual Laser Green + IR (titanium) | $858.81 | https://www.holosun.com/products/le221-gr |
| laser | holosun-le420-gr | Holosun LE420-GR Green/IR Laser, IR Illuminator + White Light | $1,411.75 | https://www.holosun.com/products/le420-gr |
| laser | steiner-dbal-i2 | Steiner DBAL-I2 Visible + IR Laser / IR Illuminator | $2,010.99 | https://www.steiner-optics.com/products/dbal-i2 |
| foregrip | magpul-afg-mlok | Magpul M-LOK AFG Angled Fore Grip | $26.95 | https://magpul.com/m-lok-afg-angled-fore-grip.html |
| foregrip | magpul-mvg-mlok | Magpul M-LOK MVG Vertical Grip | $22.95 | https://magpul.com/m-lok-mvg-vertical-grip.html |
| foregrip | magpul-handstop-mlok | Magpul M-LOK Hand Stop Kit | $24.95 | https://magpul.com/m-lok-handstop-kit.html |
| foregrip | bcm-vg-mod3-mlok | BCM BCMGUNFIGHTER Vertical Grip Mod 3 (M-LOK) | $21.00 | https://bravocompanyusa.com/bcm-vertical-grip-mod-3-m-lok-compatible-black/ |
| foregrip | bcm-kag-mlok | BCM BCMGUNFIGHTER KAG Kinesthetic Angled Grip (M-LOK) | $21.00 | https://bravocompanyusa.com/bcm-kag-black-m-lok-compatible/ |
| foregrip | arisaka-handstop-mlok | Arisaka Defense Hand Stop M-LOK | $35.00 | https://arisakadefense.com/hand-stop-m-lok/ |
| foregrip | arisaka-vg-mlok | Arisaka Defense Vertical Grip M-LOK | $35.00 | https://arisakadefense.com/vertical-grip-m-lok/ |
| foregrip | kac-fwd-grip | Knight's Armament Forward Pistol Grip (Picatinny) | $84.24 | https://www.knightarmco.com/2009/shop/accessories/mil-std-1913/forward-pistol-grip-k |
| qd | magpul-mlok-qd | Magpul M-LOK QD Sling Mount | $20.95 | https://magpul.com/m-lok-qd-sling-mount.html |
| qd | bcm-mcmr-sm | BCM MCMR-SM QD Sling Mount (M-LOK) | $20.00 | https://bravocompanyusa.com/bcm-mcmr-sm-quick-detachable-sling-mount-m-lok-compatible/ |
| qd | kac-mlok-qd | Knight's Armament M-LOK QD Sling Mount | $94.97 | https://www.knightarmco.com/12411/shop/accessories/control-accessories-m-lok/m-lok-sling-mount |
| qd | magpul-asap-qd | Magpul ASAP QD Ambidextrous Sling Attachment Point (receiver end plate) | $29.95 | https://magpul.com/asap-qd-ambidextrous-sling-attachment-point.html |
| railcover | magpul-mlok-cover-t1 | Magpul M-LOK Rail Covers, Type 1 | $16.95 | https://magpul.com/m-lok-rail-covers-type1.html |
| railcover | magpul-mlok-cover-t2 | Magpul M-LOK Rail Covers, Type 2 | $15.95 | https://magpul.com/m-lok-rail-covers-type2.html |
| railcover | kac-rail-panel-11 | Knight's Armament 11 Rib Rail Panel (Picatinny), Black | $28.15 | https://www.knightarmco.com/2114/shop/accessories/mil-std-1913/11-ribbed-rail-cover-panel |
| sling | magpul-ms1 | Magpul MS1 Sling | $42.95 | https://magpul.com/ms1-sling.html |
| sling | magpul-ms1-qdm | Magpul MS1 QDM Sling | $89.95 | https://magpul.com/ms1-qdm-sling.html |
| sling | magpul-ms3-gen2 | Magpul MS3 Sling GEN2 | $59.95 | https://magpul.com/ms3-sling-gen-2.html |
| sling | magpul-ms4-qd | Magpul MS4 Dual QD Sling GEN2 | $79.95 | https://magpul.com/ms4-dual-qd-sling-gen-2.html |
| sling | bfg-vickers | Blue Force Gear Vickers Sling | $49.95 | https://blueforcegear.com/vickers-sling |
| sling | bfg-vickers-padded | Blue Force Gear Padded Vickers Sling | $49.95 | https://blueforcegear.com/padded-vickers-sling |
| muzzle | sf-socom-3prong | SureFire SOCOM 3-Prong Flash Hider (SOCOM mount) | $169.00 | https://www.surefire.com/socom-3-prong-flash-hider/ |
| muzzle | deadair-keymo-gov | Dead Air KeyMo GOV Flash Hider (KeyMo mount) | $99.00 | https://deadairsilencers.com/keymo-gov-flash-hider/ |
| muzzle | rugged-m2 | Rugged Suppressors M2 Brake (Rugged mount) | $102.00 | https://www.ruggedsuppressors.com/m2-brake |
| muzzle | rugged-r3 | Rugged Suppressors R3 Flash Mitigation System – 1/2x28 (5.56) | $102.00 | https://www.ruggedsuppressors.com/5-56-r3-flash-mitigation-system |
| muzzle | hux-fhqd-556 | HUXWRX Flash Hider-QD 556 1/2x28 | $159.00 | https://huxwrx.com/flash-hider-qd-556-1-2x28/ |
| muzzle | hux-mbqd-556 | HUXWRX Muzzle Brake-QD 556 1/2x28 | $172.00 | https://huxwrx.com/muzzle-brake-qd-556-1-2x28/ |
| muzzle | sico-asr-fh-556 | SilencerCo ASR Flash Hider 5.56 (1/2x28) | $79.00 | https://www.silencershop.com/silencerco-asr-flash-hider.html |
| muzzle | kac-qdc-fe | Knight's Armament 5.56mm QDC 3-Prong Flash Eliminator Kit | $136.80 | https://www.knightarmco.com/12813/shop/signature-reduction/muzzle-devices/12-28/556mm-qdc-flash-eliminator-kit |

## v5.1: PMAG D-60 drum orientation (2026-12-04)

The first D-60 model was a single disc with its axis left-right, so the side view of the rifle showed the drum face-on like a wheel. The real MAG576 (Magpul product page and GIS, photos saved under /workspace/bmg-work/d60/) is a single cylindrical drum whose axis runs fore-aft along the bore: from the side it is a rounded rectangular body hanging under the magwell; from the front or rear you see one circular face with four bumper lugs. Official specs: Length, max 7.4 in (lips to bottom); Width, max 4.1 in. It is not a Beta C-Mag (two separate drums side by side). The model was rebuilt to those proportions and sits clear of the grip.

## v5.2: PMAG D-60 length and cant (2026-12-04)

Chad's follow-up on commit 5257069: the drum was slightly too long fore-aft and not angled; the tower was straight and the drum faces were vertical. The Operation Parts MAG576-BLK side photo ("Can seat fully loaded on a closed bolt") shows a short tower that follows the normal PMAG forward curve, a drum canted with that curve (faces tilted, bottom more forward), and a drum body about the same length as the magwell or slightly longer, with its back edge under the rear of the magwell.

Magpul's GIS still lists only Length, max 7.4 in (lips to bottom) and Width, max 4.1 in (left-right). It does not list a fore-aft depth, so that was measured from the Operation Parts side photo, scaled with the mil-spec 6.375 in takedown-to-pivot pin spacing (52.84 px/in). Mid-line length of the drum body including end caps and bumper lugs is 3.50 in along the axis (about 3.41–3.47 in horizontal in the photo). The loading lever adds roughly 0.3 in at the front. Cross-checked against the LC Action side view and Magpul catalog photos: the drum is slightly longer than the magwell and does not reach the trigger guard.

The short feed tower uses the same forward bezier as the PMAG 30 model (curve 0.75 over 7.25 in of body). The drum is rotated 8° about z — the PMAG 30 tangent at mid-drum height (y ≈ −5.2 in) — so the faces are not vertical and the back edge sits under the rear of the magwell. Overall height is the official 7.4 in. Screenshots: `shots-d60/d60-side.png`, `d60-side-close.png`, `d60-threequarter.png`, `d60-compare-photo.png`.

## v5.3: nothing clips through the lower (2026-12-04)

Cause of the D-60 clipping: the magwell was one solid block, and the D-60 tower (a full 2.5" PMAG-depth body) was placed 0.12" behind the 2.42" magwell opening. Its rear edge and the drum saddle broke through the rear wall and mag-catch area, and its tower sides sat on the wall surface, where the faces z-fought.

Fix:
- Magwell is now a hollow tube: two 0.08" side walls plus thin front and rear walls, open at the top and mouth. Outer shape and flare are unchanged.
- Mags are placed at x = 5.62", the center of the magwell opening (was 5.5"). Every mag uses the same pivot, so they all line up the way a PMAG 30 does.
- D-60 tower width is 1.0" (same as PMAG 30, was 0.95"), and the side ribs are pulled in to 0.005" off the wall.
- General rule (view3d.js `clipToLower`): mag, trigger, grip and stock meshes get a fragment-shader clip in world space. Any pixel of those parts that falls in the lower's wall band (magwell, fire-control pocket, grip tang, buffer tower) but outside its cavity is discarded. Parts outside the lower (mag below the mouth, grip, trigger guard, selector levers, stock) are untouched. It scales with the AR-10 lower (k = 1.12).

Screenshots: `shots-d60/d60-side.png`, `d60-side-close.png`, `d60-threequarter.png`, `d60-underside.png`, `d60-trigger-side.png`, `d60-buffer-side.png`, plus `mag-<id>-side-close.png`, `-threequarter.png`, `-underside.png` for pmag30, pmag30-window, pmag40, pmag20, pmag10 and lancer-l5awm.

## v5.4: Sort by on every part slot (2026-12-04)

Every slot list has a compact "Sort by" `<select>`. Common options: Price low to high, Price high to low, Biggest discount (percent off MSRP from the live/sale price, largest first; parts with no discount or no live price follow, price low to high), Brand A-Z, and Featured (catalog order). Default is Price low to high, using the live/sale price when one is available, otherwise MSRP (`unitPrice`, not the bundled $0). Slot-specific options: Length (barrel, handguard, suppressor, muzzle, stock, light, and complete uppers by included barrel length), Capacity (mags), Magnification (optics — max zoom parsed from the name, red dots/reflex as 1x), Height (optic mounts), Stages (triggers), Throw (selectors, first number), Points (slings). "None" is pinned at the top of optional slots. The chosen sort is stored per slot in `localStorage` key `ar15.sort` and is not part of share links.

## v5.5: fit-critical slots (2026-12-04)

New slots so the build lists everything it needs to fit together. Upper: Gas block, Gas tube, Barrel nut, Crush washer / shims. Lower: Lower parts kit, Buffer tube / kit, Buffer, Buffer spring, Castle nut, End plate. Prices checked on the maker/retailer product pages on 2026-12-04; "regular" is used as MSRP when the page shows a compare-at price (BCM shows a lower sale price on several items). The price checker has an entry for every part (data/sources.json); Aero's gas tube page is a configurable page, so each length uses `opts` (gas_tube_length = Carbine/Mid/Rifle: $19 / $20 / $21).

Parts per slot (real, pickable): gas block 10, gas tube 6, lower parts kit 4, buffer tube/kit 9, buffer 9, buffer spring 4, castle nut 3, end plate 4, barrel nut 3, washer/shims 5. Included-only parts (generated from the host, hidden from the pickers unless selected, $0): barrel nut x12, washer x7, gas block x6, gas tube x6, and the lower-kit pieces.

Gas blocks (Adjustable / Fixed is on every card and in the spec line): BCM LP steel set-screw .750 and .625 (fixed, $50), Aero .750 LP (fixed, $40), KAK steel .750 LP (fixed, $22.50), Aero Adjustable .625 LP ($80, adjustable; Aero lists .625 only for now), Superlative Arms clamp-on melonite adjustable .750 and .625 ($99.99), Seekins Select Adjustable 30-setting tool-free ($119; the .750 option), SLR JET Adjustable .750 ($122.56), SLR Sentry 7 clamp-on adjustable .750 ($157.58). Seekins Low Profile Adjustable ($69) was left out: backordered. Sentry 8 skipped (same price class as Sentry 7).

Gas tubes: BCM carbine/mid $15, rifle $16; Aero stainless carbine 9.8" $19, mid 11.75" $20, rifle 15.125" $21. KAK tubes were left out (carbine page only verified).

Lower parts kits: AT3 Pro-Builder, no grip or trigger ($29.99, STNGR USA page); Aero MOE LPK minus FCG ($65; includes a MOE grip + trigger guard, so it auto-fills the grip with the Magpul MOE grip); BCM Enhanced LPK ($130 MSRP; PNT trigger + Mod 3 grip, auto-filled); PSA Classic LPK ($49.99; PSA blocks automated price checks, so track:false; trigger group + A2 grip are inferred pieces and pin size is assumed mil-spec .154). Daniel Defense LPK skipped: contents not itemized.

Buffer tubes and kits: Aero Carbine Buffer Tube $44 (tube only); Aero Enhanced Carbine Buffer Kit $85 (tube + carbine buffer + carbine spring; page does not list castle nut/end plate); BCM Mil-Spec Stock Hardware Mounting Kit $69 MSRP (tube, end plate, castle nut, carbine spring, buffer option; the 3.0 oz buffer is assumed); KAK mil-spec carbine tube $22; KAK Milspec H2 Buffer Tube Kit $119.95 (tube, carbine spring, H2 buffer 4.6 oz, castle nut, end plate); KAK A5-style 9-position tube $39.95 (needs A5 buffers + rifle-length springs per KAK; tube diameter standard not stated, mil-spec assumed); KAK A2 rifle tube $34; VLTOR A5 Buffer Kit $182.90 (RE-A5, A5H2, A5 spring, lockplate, castle nut; out of stock); Luth-AR commercial carbine tube assembly $46.99 (PSA; commercial spec; contents beyond the tube not itemized; blocked, track:false). BCM MK2 tube skipped.

Buffers (weights from the page): Aero carbine 3.0 oz $15; BCM standard 3.0 oz $20; BCM H 3.8 oz $83 MSRP; KAK H1 3.8 oz $59.95; KAK H2 4.7 oz $64.95 (out of stock); KAK H3 5.6 oz $84.95 (out of stock); Aero rifle 5.0 oz $25; VLTOR A5H1 4.56 oz $64.95; VLTOR A5H2 5.3 oz $95.95. BCM H2 and H3 were left out: their pages do not list a weight. Springs: Aero carbine $6, BCM carbine $4.50, KAK carbine $5, Aero rifle $6 (the A5 spring comes only inside the VLTOR kit). Castle nuts: Aero $10, BCM $7, VLTOR $5.95. End plates: Aero $5 (out of stock), BCM $4, BCM QD $20 MSRP, VLTOR lockplate $5.95. Barrel nuts: Aero AR15 $10, Aero ATLAS/EPC $35, Aero BAR $40 (out of stock). Washers: BCM 5.56 crush $2.25, Aero crush $5, KAK 1/2" crush $5, KAK 1/2" shim kit $4.24, Precision Armament Accu-Washer kit $24.99 (out of stock). No peel-washer product was added: none had a page we could verify.

Inclusions (auto-fill as "Included with ..."):
- Complete lower (BCM): lower parts kit, carbine receiver extension, USGI H buffer (3.8 oz), staked M4 castle nut, QD end plate (all on the Bauer page); carbine spring is INFERRED (not itemized); trigger, grip and stock were already included.
- Complete uppers: Aero URG lists a low profile gas block and mid-length gas tube (verified). BCM URGs and the DD URG are sold assembled but do not itemize the gas block, tube or washer; those are INFERRED and marked "Inferred" in the part note.
- Handguards: Aero S-ONE/R-ONE ("All hardware mounting parts are included") and BCM MCMR (steel barrel nut) verified. Geissele and Daniel Defense sites block fetches, so the existing catalog statement "barrel nut (included)" is kept. The Aero Enhanced handguard's nut comes with the M4E1 Enhanced upper (product page option "No, I am attaching this to an enhanced upper"), so that upper includes the nut and the handguard does not.
- Muzzle: BCM Comp Mod 0 and Mod 4 include a crush washer (verified); BCM A2 flash hider does not (spec.washer:'none'); others unverified, so the build shows a warning until a washer is picked.
- Kits: Aero Enhanced kit (buffer, spring); BCM hardware kit (buffer, spring, castle nut, end plate); KAK H2 kit (buffer, spring, castle nut, end plate); VLTOR A5 kit (buffer, spring, castle nut, lockplate); Aero MOE LPK (grip); BCM Enhanced LPK (trigger, grip); PSA Classic LPK (trigger, grip, inferred).
- Includes are nested: complete upper -> handguard -> barrel nut. Swapping the handguard swaps its nut; swapping a bundled part leaves a "spare, not refunded" note.

Rules: errors for a missing LPK (stripped lower), missing buffer system parts, missing gas block/tube on a bare barrel and missing barrel nut; a warning for a muzzle device with no washer. Errors: gas tube length vs barrel gas system; gas block diameter vs barrel journal (.750/.625); buffer and spring system vs tube kind (carbine/A5/rifle; A5 tubes take A5 buffers and A5 or rifle springs); tube kind and mil-spec vs commercial vs the stock; washer thread size. Info notes: suppressor + FIXED gas block (suggest an adjustable block or a heavier buffer; an adjustable block gets no note), short carbine-gas barrels with a light buffer, LPK that already includes a trigger/grip, AR-10 sizing, shims vs crush washer on a suppressor mount. Stocks got `tubeKinds` and `tubeStd` (mil-spec for the Magpul/BCM carbine stocks; A2 fixed stock needs a rifle tube; PRS Gen3 takes rifle or A5). Not verified: the PRS Gen3 A5 fit (inferred from its rifle-length tube requirement).

Old share links and saved builds: `#b=v1/v2` links made before this version have none of the new slots. On load they get only the new slots filled from selected complete lowers/uppers/handguards/muzzles, with a one-line notice; anything still missing shows as a normal error.

3D: simple procedural shapes. Gas block and gas tube replace the built-in ones on the barrel (hidden under the handguard; they show when the slot is selected and the handguard fades). Buffer tube, buffer, spring, castle nut, end plate, barrel nut and the lower parts kit overlay are only drawn while their slot is selected (stock/lower/handguard fade). Washer sits between the barrel shoulder and the muzzle device. Buffer, tube and spring lengths are illustrative; gas tube length follows the gas system in the spec.


## v5.6: grip seating + systematic overlap audit (2026-12-04)
Why grips clipped: clipToLower only discards the part of a magazine/trigger/stock/grip that sits inside the lower's walls. A grip sits outside the lower, so its own geometry was never clipped. Two real fit errors: (1) the front top of every grip ran forward to local x 0.6-0.9 (world x 2.1-2.4), into the trigger-guard rear ears (x 1.92-2.32) and the guard bow (x >= 1.98); (2) the grip top sat at y -1.90, 0.05" inside the lower's tang pad (y -1.95). Measured depth before the fix: 0.275" (BCM Mod 3, Mod 2, PSA Classic), ~0.12" (Mod 4, JC Mod 4), ~0.10" (MOE, MOE SL, K2, K2 Plus, DD).
Common grip mount frame (src/models.js grip(), src/view3d.js frame()): origin = grip screw boss at (1.5k, -1.95k) on the lower's tang pad (k = 1.12 on AR-10 lowers). The top face is level at y 0 (bears on the pad), the front edge is clamped to local x 0.40 at the top (follows the grip angle) so it stays behind the guard, and the top slice is 1.0" wide (the tang pad width plus the guard ears) tapering to the grip's full width over the first 0.45". Rear backstrap tang wraps the lower's rear contour without touching it.
Audit (test-clip.js): for every catalog part in every slot, on AR-15 and AR-10 (1.12x) lowers, plus every rail accessory x every handguard, every lower accessory x every lower, every upper accessory x every upper, every suppressor x every muzzle, plus one all-accessories build: sample the mesh surface (vertices + triangle centroids, world space), replay the clipToLower discard, and ray-parity test (3 axes) against every other part. Anything deeper than 0.03" (at least 2 points) outside the NEST list (barrel in upper, mag in magwell, etc.) fails the test. Also asserts every grip top is within 0.02" of the tang pad on every lower.
Fixed by the audit: charging handle latch sat inside the lower's buffer tower (0.26-0.33") -> handle raised to y 0.84 (latch above the tower, channel hole in the upper moved to match); stock vs lower tower on AR-10 (F.rear -0.62k); ASAP QD plate behind the tower; rear BUIS moved forward 0.25" off the charging-handle latch; light clamp post ran through the handguard into the barrel/gas block (clamp now bridges to the handguard face only); lights with a head wider than the 0.62" mount height are lifted with their mount; light and pressure switch overlapped on short handguards (light may overhang, switch sits 3.2" back); muzzle device/suppressor/washer pushed ahead of a handguard that runs past the thread shoulder (DD MFR 15, Aero Enhanced 15 on 16" barrels); laser moved back of the front sight; side rail-cover panels stay clear of the light and switch; DD grip rear tang no longer pokes above the pad.
Intended nesting not flagged: see NEST in test-clip.js (inside the receiver: bolt/carrier/trigger/mag; rail clamps wrapping a Picatinny rail up to 0.11"; charging shaft in the rail slab). Known leftover: rear BUIS + red dot in the all-accessories build share the same rail stretch (listed in KNOWN with the reason).

## v6 (branch redesign, 2026-12-05): layout, rendering, factory colors, PMAG GEN M3
Factory colors (FINISHES in src/template.html): only colors the maker lists for that exact product.
- Magpul (checked 2026-12-05 on each catalog URL's color selector): a color is listed only when its selector price equals the catalog MSRP, which drops related-product swatches on the same page. Stocks MOE SL / SL-K / STR / MOE SL-S / PRS GEN3: Black, FDE, ODG, Stealth Gray (CTR also MCB). Grips MOE / MOE-K2: Black, FDE, MCB, ODG, Stealth Gray, Plum; MOE SL grip and K2+: Black, FDE, ODG, Stealth Gray. AFG / MVG: Black, FDE, MCB, ODG, Stealth Gray. Rail covers T1: Black, FDE, ODG, Stealth Gray; T2 also MCB. PMAG 30 GEN M3 and 30 Window: Black, MCT, MCB, ODG. PMAG 20 LR/SR: Black, MCT, ODG. PMAG 20 / 10: Black, ODG. PMAG 40 and D-60: Black only at the catalog price.
- BCM: FDE is a separate product page (verified 200): grip Mod 3, Mod 4, Mod 2, Jack Carr Mod 4, stock Mod 3 (…-flat-dark-earth/). FDE price not checked, so the UI says the price shown is for the listed SKU and links the FDE page. Stock Mod 0: Black only found.
- Color is a 3D preview + saved locally (ar15.finish); it is not in share links yet and does not change price or MSRP.
- Swatch colors are approximations of Magpul/BCM color names (FDE 8e7a5a, ODG 4c5139, Stealth Gray 5a5e62, MCB 6a5642, MCT 9b8763, Plum 5b2c47).
PMAG GEN M3 model (pmagM3 in src/models.js; 10/20/30/40 and 30 Window): features from Magpul's PMAG 30 GEN M3 page: over-insertion stop on the spine, paint-pen dot matrix panels, aggressive side texturing, slimline flared floorplate, reinforced feed lips. Feature heights estimated from Magpul product photos; body length/curve unchanged from v3.
Rendering: PBR (MeshPhysical clearcoat on anodize/nitride/phosphate), studio three-point light + RoomEnvironment IBL, soft PCF shadows on a shadow-catcher floor, render-on-demand loop.

## v7 — accuracy pass (branch accuracy-v7)

### Aero Precision M4E1 stripped lower (aero-m4e1-lower) — done, awaiting Chad's review
- Product page: https://www.aeroprecisionusa.com/m4e1-stripped-lower-receiver-anodized-black
- Ref photos: .../media/catalog/product/a/p/apar600001c-m4e1-stripped-lower-receiver-black-1.jpg (right), -2.jpg (left); features callout .../media/wysiwyg/Product_Pages/Features/M4E1-Black-2x.png; specs .../catalog/product/p/p/pp_specs_m4e1.png. Copies in previews/ref-aero-m4e1-lower-*.
- Specs: 7075-T6 forged, hardcoat Type III anodized black; integrated V-bottom trigger guard; threaded rear takedown detent; threaded bolt-catch roll pin; mag-catch fence; flared magwell.
- Traced from the left photo (grid scale ~121 px/in): buffer tower top ≈0.79" above bore, flat-sided block with rounded crown; concave relief sweep under tower to grip tang; mag-catch pillar ≈0.6" wide on both sides; left horizontal relief slot ≈1.2" x 0.15"; guard opening pentagon with apex ≈2.25" below bore; magwell mouth angled (front higher than rear).
- Model: m4e1Lower() in src/models.js. No logos/roll-mark text; safety pictograms only.
- Compromises: real pivot lug sits ~0.4" ahead of magwell front (model keeps magwell flush because mag/upper anchors are fixed); sloped grip-mating block behind the guard omitted (would collide with level-top grip models). Small clip overlaps: tower vs charging handle 0.09", rear relief vs grip 0.06".

### v8 — Aero M4E1 lower rebuilt in Blender (replaces the code-built v7 receiver)
- Same references as v7 (Aero product photos -1/-2/-3/-4, feature callout, specs image). Scale: 121.3 px/in from the 6.20" takedown->pivot spacing.
- Silhouette + trigger-guard opening traced automatically from the left photo (`blender/trace_profile.py`, OpenCV threshold + contour, 1.2 px simplify) into `blender/m4e1_lower_profile.json` (model inches).
- Measured from the trace (model frame): deck -0.50 below bore; tower top +0.80 traced (flattened to +0.67 so it clears the charging-handle latch), tower x -0.56..-0.02; magwell front x 6.49, rear 3.97 (inner 2.44" -> magazine centre x 5.19, not the app's generic 5.62); mouth angled -2.55 (front) to -2.99 (rear); pivot lug reaches x 6.96; guard opening x 2.03..3.83, apex -2.97; grip tang bottom face slopes 33 deg from (1.53,-2.66) to (0.46,-1.97); through holes: trigger/hammer (3.25,-1.08)/(2.41,-1.40) r .08, selector (1.35,-1.18) r .19, mag-catch (3.74,-1.28).
- Widths (bottom/3/4 photos + mil-spec): body 0.86, magwell 1.06 flaring to 1.17 at the mouth, guard 0.58, grip tang 0.86 with 0.16 rounded edges and a flat pad, buffer ring 1.52 wide (r 0.80 round top with flats). Walls 0.10; FCG pocket 0.66 wide; upper-lug slots 0.51 (front) / 0.456 (rear).
- Modelled: front pivot ears with the upper-lug slot, rear takedown ears, open FCG pocket + trigger slot, through magwell with flared/chamfered angled mouth, integrated V guard with traced pentagon opening, sloped grip tang with grip-screw + tension-screw holes, ring with 1-3/16-16 thread sleeve (16 TPI) and entrance chamfer, left bolt-catch recess + slot, left raised pillar + mag-catch relief slot (left magwell block flush with the body behind the pillar), right recessed mag-button pocket + counterbore, chamfers along the magwell block top/rear edges, forging draft on the magwell (1.2 deg) and guard (1.0 deg) sides so each face catches light differently, rounded guard opening/outline (replaces the jagged trace), right recessed side panel (no logo), all pin holes; 0.03" 2-segment angle-limited bevel on every hard edge with hardened normals (all faces smooth; replaced Weighted Normal, which streaked the drafted faces). 13,674 tris, assets/m4e1_lower.glb 73 KB (meshopt).
- Finish: own `anoForged` finish (0x2f3135, metal 0.30, rough 0.46, grain) so the GLB lower reads charcoal with highlights like Aero's photo; other parts keep `anoBlack`. In the rifle it reads a little lighter than a darker upper.
- Not modelled: roll marks / logos (by rule), the threaded takedown-detent set-screw hole, the two lightening slots seen in the bottom photo, exact internal FCG pocket contours.
- App changes: magazine sits at x 5.19 for this lower (MODELS.frames: mag/magFoot/sel overrides; clip shader + test-clip read them), selector at the real hole (1.35,-1.18). Grips keep their level top at y -1.95; the real sloped tang hangs inside the grip's top (as a real grip wraps the tang).

### Blender pipeline (for other parts)
1. Blender 4.2 LTS, headless (`/workspace/tools-blender/blender-4.2.23-linux-x64/blender`, symlinked to ~/.local/bin/blender). gltfpack 0.24 via npm in `/workspace/tools-blender/npm`.
2. Trace a side photo: `python3 blender/trace_profile.py <photo> blender/<part>_profile.json --ppi <px/in> --origin PX PY X Y [--flip]` (pick the scale from a known spec dimension).
3. Write `blender/<part>.py` using `blender/bmg.py` helpers (model frame inches, +x muzzle, +y up, +z right; V() maps to Blender). Build from region-limited extrusions of the silhouette, union, then booleans (exact solver, one cutter at a time), then set all faces smooth and one angle-limited bevel with harden_normals (Weighted Normal streaks on drafted faces). Keep neighbouring pieces either clearly overlapping or meeting on one shared plane: near-coincident faces make the exact solver leave internal faces (check with `BMG_DEBUG=1`, prints non-manifold counts per step). Threads etc. go in as separate joined meshes, not booleans.
4. `GLTFPACK="npx --prefix /workspace/tools-blender/npm gltfpack" blender/build_part.sh <part>` -> `assets/<part>.glb` (meshopt, 14-bit positions, 10-bit normals). Quick look: `blender -b --python blender/render_views.py -- <glb> /tmp/prefix left,right,3q`.
5. `python3 build.py` embeds every `assets/*.glb` as base64 (`window.BMG_GLB`); `glbPart(key, fin)` in models.js returns the decoded part with the app's finish (async decode; the procedural model shows until it is ready, then the scene rebuilds).

### v9 — Aero M4E1 Threaded + Enhanced stripped uppers rebuilt in Blender
- References (Aero product pages, Dec 2026): Threaded APAR700201C right `apar700201c-m4e1-threaded-stripped-upper-receiver-black-1.jpg`, left `...-black-2.jpg`; Enhanced stripped right `s/t/stripped_enhanced_black.jpg`, Enhanced assembled left `apar600201ac-m4e1-enhanced-assembled-upper-receiver-black-4_2.jpg`. No top or 3/4 photo is published for either stripped upper. Saved as previews/ref-aero-m4e1-{thr-1,thr-2,enh-1,enh-asm-4}.jpg.
- Aero's text: Threaded "DOES NOT include port door or forward assist", "Includes threaded forward assist roll pin", barrel nut torque 50 ft-lb; Enhanced "will NOT ship with a barrel nut", fits Enhanced/Quantum and most BAR-system handguards, 55 ft-lb. Both have the forward-assist housing and port-door provisions; the app shows a closed door and the FA plunger (group `upkParts`, hidden by STRIPPED=1 in shots-one.js).
- Scale: 122.3 px/in from the 6.20" takedown->pivot spacing (Enhanced photo 103.7 px/in). Check: the traced thread OD is 1.178" (1-3/16-16 = 1.1875").
- Measured (real, bore-relative): rail top +1.15..1.18, body bottom -0.58, pin holes -0.87, front face x ~7.02, ejection port x 3.42..6.45 and y -0.08..+0.49, deflector x 2.41..3.39, port-door hinge tabs x 2.96..3.46 / 6.48..6.67, threads x 7.02..7.40, Enhanced collar x 7.06..8.36. Rail: flat rear section x 0..1.60 (with the charging-handle notch under it, to x 0.62), then 14 slots / 14 lugs on 0.394" pitch to the front face.
- **Frame mismatch (needs a global decision):** the app puts the bore 0.72" above the pins and the rail top at 0.967". The real receiver is ~0.87" and ~1.17". The GLB keeps the app frame so the uppers mate with every lower, handguard, optic and charging handle: x positions and the Picatinny section are real, but heights between the bore and the rail are squeezed about 0.78x (0.86x below the bore). Fixing this properly means moving every part (lowers, handguards, stocks, optics) to the real frame at the same time.
- Modelled: angular body section (upper chamfer band, flat side, lower chamfer); MIL-STD-1913 rail section (0.835" top, 45 deg dovetail, 0.206" slots 0.118" deep); rear rail overhang and charging-handle notch; carrier tunnel, gas-key channel and open bottom; forward-assist housing with its bore and plunger; brass deflector; recessed port panel with a chamfered port and hinge tabs; closed port door with a rib and latch bump, plus the hinge rod; raised left tab; left lower pocket; left rear oval relief; takedown and pivot lugs with 0.25" holes; Threaded: a 16 TPI thread sleeve to x 7.48. Enhanced: an octagonal collar to x 8.35 with 7 indexing ribs, 4 screw holes per side, side relief flats and a 1-3/16 bore. The collar is kept inside the app's Enhanced handguard (top <= 0.50), so it is smaller than the real one.
- Not modelled: roll marks (by rule), the left-side lower pocket's exact outline, the front-face gas tube hole (the app's gas tube sits at y 0.6, where the thread is), the Enhanced collar's front face screws and the real collar height.
- Sizes: thr 12,508 tris / 63,184 B GLB, enh 13,628 tris / 62,452 B (meshopt). Build: `blender/build_part.sh m4e1_upper thr|enh`.
- Comparisons (photo left, model right): previews/v9-compare-m4e1-thr-{right,left}.png, v9-compare-m4e1-enh-right.png, and v9-compare-m4e1-enh-left.png (assembled 3/4 photo vs a front-left model view; Aero has no stripped left or 3/4 shot). Full-rifle: previews/v9-hero-{thr,enh}-{side,close,front,left}.png.

### v10 — real-world vertical scale (inches) + full-size Enhanced collar
- Frame now matches the real receiver: bore y 0, takedown/pivot pins y -0.87, flat-top rail top +1.17 (rail base +0.803), charging-handle centre 1.04, body bottom about -0.64. Scale is 1 unit = 1 inch.
- Method: the lower group (lower, lower parts kit, grip, trigger, mag, selector) stays modelled with pins at -0.72 and is placed 0.15 lower (`LOWER_DY` in view3d.js `frame()`), so pins land at -0.87. Older procedural uppers and handguard profiles are remapped by vertex (`remapY`, `HGY` in models.js): 0..0.6 stretches to 0..0.803, above 0.6 moves up 0.203. Optics, BUIS, mounts and the charging handle follow `F.railTop`/`F.chY`. Stocks, buffer tubes, barrels, gas parts and BCGs were already bore-centred and did not move.
- Clip shader and test-clip.js offset by the same 0.15 (grip seating measured against -2.10).
- Lower GLB rebuilt: buffer-tube ring centred at bore +0.15 in the lower's frame (r 0.66), tower top at +0.80. Upper GLBs rewritten at real heights (rail top 1.17, port y -0.08..0.49, hinge tabs, charging notch y 0.68..1.0).
- Enhanced collar (x 7.05..8.36): octagon, sides +-0.78, top 0.73 with 7 indexing teeth to 0.86, bottom -0.89, 0.30 chamfers, 12 front-rim scallops, side relief flats, 4 clamp-screw holes, 1.24" bore. `aero-enh-15` handguard is now a real-frame profile (octagon 1.84 wide, top 1.0, bottom -1.05, octagonal hole fitting the collar, 4 screw heads per side). The collar is hidden inside the handguard when built together, as on the real part.
- Not done: the scallop pattern is approximate (counted from a 3/4 photo), no screw-head details on the collar itself, other Enhanced handguard sizes not checked, lower's logo area and lightening slots still unmodelled.
- Images: previews/v10-compare-m4e1-{lower-right,thr-right,enh-left}.png, v10-{thr,enh}-hero-*.png, v10-before-after-{thr,enh}-side.png (v9 left, v10 right).

### v11 — BCM MCMR 10 / 13 / 15 handguards rebuilt in Blender (real inch frame)
- References (bravocompanyusa.com product pages, Dec 2026): `bcm-mcmr-{10,13,15}-m-lok-compatible-modular-rail`; photos saved as previews/ref-bcm-mcmr-{10,13,15}-{2,3}.jpg (+ `-side` crops). Specs from the pages: 1.3" ID, 1.5" wide, 6061-T6, Type III hard-coat, **length to the flare 10.5 / 13.4 / 15.0** (the app had 10.4 / 13.4 / 15.4 guesses), weight 6.6 / 8.2 / 9.2 oz, patented clamp nut + 12 o'clock mechanical index. BCM's KMR-clamp drawing gave the cross-section (octagon 1.5 wide, neck about 0.6 wide under the rail).
- Calibration: Picatinny lug pitch 0.394 measured by FFT on the side photos (30.4 px) -> 77 px/in for the 13. Measured: M-LOK slot pitch 1.575 (= 4 lugs) in all three lengths, slot window about 1.15 long x 0.28 wide, **upper row 7 / 7 / 8 slots (15 -> 8, 13 -> 7, 10 -> 5)**, first slot starts 2.3 from the rear flare. Lower row has the same count shifted 0.37 toward the muzzle. Both rows straddle the octagon's two side corners (y +0.28 and -0.30), so they are cut along the corner bisector (22.5 deg). 6 o'clock row in the same phase as the upper row. Teardrop / round lightening holes on the upper 45 deg faces, one per lug pitch, alternating shapes.
- Rear (x 0..2.295): flat label panel (no text), 12 o'clock index slot through the neck (the anti-rotation key for the clamp nut), two clamp-screw holes on each upper face at x 1.24 / 1.44, sloped rear end of the rail, chamfered end ring. Front: chamfered end ring; the rail stops at the last slot cycle.
- Frame: bore y 0, rail top 1.17 (flange 0.8350 wide, 45 deg dovetail, 0.206 slots 0.118 deep), octagon +-0.75 wide, top join 0.73, bottom -0.76, bore r 0.65 (walls 0.10).
- Lean GLB: one file `assets/bcm_mcmr.glb` (about 47 KB, 8.6k tris) holds four pieces: rear, mid (one 1.575 slot cycle), fill (plain 1" sleeve, scaled in x) and front. models.js `mcmr(n)` clones `mid` 5 / 7 / 8 times (shared geometry), adds the fill only for the 10 (10.5 is longer than five cycles), and identifies the pieces by length because gltfpack drops node names. Pieces overlap by 1.5 mil and their end caps are removed so no seam shows. Built with `blender/build_part.sh bcm_mcmr`.
- Not modelled / differences: no logos or marks (by rule; the real parts have a laser-etched logo, patent text and rail numbers), no integral QD sockets (the real MCMR has none; sling mounts go in the M-LOK slots), no barrel nut here (the app's separate nut part), no M-LOK slot undercut recess, lower slot row sits about 0.06" lower than the photo, rear lip is a plain chamfer, rear rail end is simplified.
- Comparisons (photo above / left, model below / right): previews/v11-compare-mcmr{10,13,15}-side.png, v11-compare-mcmr{13,15}-3q.png (rear-left 3/4). Heroes: previews/v11-mcmr{10,13,15}-hero-{side,close,front,left}.png.

### v12 — Magpul MOE SL stock + MOE / MOE SL grips rebuilt in Blender (real inch frame)
- References (magpul.com product pages, Dec 2026): MOE SL Carbine Stock, Mil-Spec (`moe-sl-carbine-stock-mil-spec.html`) 7.3 L × 5.3 H × 1.7 W in, 9.3 oz; MOE Grip (`moe-grip-ar15-m4.html`) 25°, 4.0 in, 1.2 in thick, 2.8 oz; MOE SL Grip (`moeslgrip-ar15-m4.html`) 17°, 4.0 in, 1.1 in thick, 2.8 oz. Official photos saved as previews/ref-magpul-sl-stock-01..05.jpg, ref-magpul-moe-grip-01..05.jpg, ref-magpul-sl-grip-01..05.jpg. No logos or trademark text on the models.
- Stock calibration: side photo bbox matches the published 7.3 × 5.3 at 122 px/in both ways (blender/magpul_stock_trace.py → magpul_sl_profile.json). Stock-group frame: front about x -2.55, tube axis y 0, top y +0.714, bottom -4.59, back x -9.85. The procedural buffer tube, castle nut and end plate stay in models.js (`bufferTube(g,false)`); stock positions are unchanged.
- Stock modelled (`assets/magpul_sl_stock.glb`, ~42 KB / 6,649 tris after meshopt): polymer shroud + open-web frame (traced silhouette and pocket), through sling slots, QD sockets both sides (steel rings, mapped to nitride), left-side lock lever with serrated thumb tab, ribbed rubber butt pad. Materials recolor with the app's factory colors (Black/FDE/ODG etc.) via RECOLOR on polymer.
- Grips modelled in the grip-mount frame (origin = grip screw boss, level top on the tang, front of the top ≤ 0.40, top slice ≤ 1.0" wide — same seat rules as `grip()`): `assets/magpul_grip_moe.glb` (~21 KB / 3,060 tris) 25° / 1.18" thick, textured side panels, rear-strap grooves, tang pocket, toe storage door + latch; `assets/magpul_grip_sl.glb` (~18 KB / 2,485 tris) 17° / 1.10" thick, pebble side panels, open storage core, tang pocket. `magpul-moe-sl-grip` was previously an alias of the 25° MOE and is now its own 17° model.
- App: `glbPart` for `magpul-moe-sl` / `magpul-moe-grip` / `magpul-moe-sl-grip`. Single-part studio shots clone the material so the lower-interior clip shader (which keys off world position) does not punch holes in a part parked at the origin. shots-hero.js gained `full` / `fullL` / `rear34` / `grip34` cameras for full-rifle and 3/4 heroes.
- Not modelled / remaining gaps: no logos or marks (by rule; the real stock has MAGPUL + CAGE/patent text, the real grips have MOE / MOE SL). Stock: cheek-weld and shroud section are a simplified chamfered prism (the real shroud is more rounded in rear view); lever geometry is approximate; web pockets and QD boss are traced but not filleted to the photo's exact radii; pad ribs are a triangle wave, not the molded rubber profile; no ambidextrous lever (the real SL lever is left-side only, which is what we built). Grips: no official side product photo (only 3/4), so the side profile is from published angle/height/thickness plus the prior procedural outline — the beaver-tail / palm shelf and toe flare are present but still blockier than the photo; SL pebble texture and MOE rubberized panel are bump-mapped flats, not molded 3D texture; beaver-tail wrap under the trigger guard is only a short horn, not the full hooked shelf; storage-core walls and the MOE door latch are simplified. A few leftover non-manifold edges in the SL grip strap-panel booleans (visual only).
- Comparisons (photo left, model right): previews/v12/v12-compare-stock-side.png (ref-03, left side), v12-compare-stock-3q.png (ref-02, rear-left 3/4), v12-compare-slgrip-side.png and v12-compare-slgrip-3q.png (official 3/4 photo vs model left / rear-left; Magpul has no isolated side shot), also v12-compare-moegrip-3q-b.png. Heroes: previews/v12-hero-{moe,sl}-hero-{full,fullL,rear34,grip34,side,close,left}.png (PICK stock=magpul-moe-sl, grip=magpul-moe-grip or magpul-moe-sl-grip, handguard=bcm-mcmr-13).

### v13 — MOE / MOE SL grips: side profile traced from real side views
- New references (saved in previews/): `ref-magpul-moe-grip-side-lineart-fde.jpg` / `-blk.jpg` — the maker's SIDE drawing of the MOE grip on a lower (from the Desert Tactical Solutions / Magpul product gallery, 400×250; the FDE one has the grip filled tan, which makes a clean mask); `ref-magpul-sl-grip-side-01.jpg` / `-02.jpg` — SL grip near-side product photo (slightly from above, not used for the trace); `ref-magpul-sl-grip-02.jpg` (existing) is a true level side view of the SL grip on a rifle and is the SL trace source; `ref-magpul-moe-grip-hires-3q.jpg` (1200 px official 3/4); `ref-magpul-sl-grip-gis.pdf` (Magpul spec sheet, 3/4 only). Brownells blocks fetches (403); OpticsPlanet / Primary Arms galleries are script-loaded and gave no image URLs.
- Calibration: MOE drawing 193 px/in at 4× upscale, SL photo 140 px/in; both put the 4.0" height (pad level to toe) and the 1.2 / 1.1" parts of the tang pad in the same place, and independent checks agree: the buffer tube OD in the SL photo (1.146") gives the same 140 px/in, and the two traces overlay each other within ~0.05" (horn tip at x -1.9..-2.0, y +0.65..+0.68 in both). Frame: origin = grip screw boss, y 0 = tang pad level at the top-front corner (x 0.40 = the seat rule).
- Pipeline: `blender/trace_profile.py` (MOE `--flip --ppi 193 --origin 548 186 0.40 0`, SL `--ppi 140 --origin 768 552 0.40 0`) → `magpul_moe_profile.json`, `magpul_sl_grip_profile.json` → `blender/magpul_grip_profile.py` smooths (Gaussian σ 0.045") and writes `magpul_moe_side.json` / `magpul_sl_side.json`. The SL photo hides the horn behind the lower, so SL = SL trace below y -0.35 plus the MOE horn/pad above it, shifted 0.17" to meet the SL rear edge (the two horns look the same in the 3/4 photos).
- `blender/magpul_grip.py` now builds the body from that traced polygon (no shear/Bezier chains): beavertail horn rising 0.68" above the pad and hooking back (the palm shelf), flat front shelf (x ≤ 0.40 down to y -1.2), front strap curve into the toe lip, rear strap, bottom face perpendicular to the handle axis (fit from the outline, ~22-25°), and the MOE bottom door recess (taken from the outline; the matte door plate + latch sit in it). Width: horn ≤ 0.88" and top slice ≤ 1.0", full 1.18 / 1.10" from y -0.45, 18% taper at the toe. The blank is beveled 0.26" ×4 BEFORE the tang pocket, core cavity and ribs are cut (crowned straps, soft horn); ribs: MOE 20 per side on the front strap + 15 per side on the rear strap (the maker's drawing and the 3/4 photo show ridges on both). Texture panels: rounded rectangle with a top edge that rises toward the rear (checked against the drawing's panel lines); SL pebble panel + two fine-rib strips. SL open storage core is now cut square to the tilted bottom face.
- Fit change vs the drawing: the app's M4E1 tang ends at grip-frame x -1.04, the drawing's lower ends at about -0.84, so the horn's front wall is clamped to x <= -1.06 above the pad (pad is flat to there). Without it the SL horn overlapped the tang (3 unexpected test-clip findings).
- Kept: narrow tang pocket (rrect -0.48..0.22 × z ±0.20) so the bearing rims at |z| 0.3 stay at y 0 (test-clip seating = 0); no logos. Horn sits under the M4E1's web curve (0 unexpected overlaps in test-clip).
- Comparison sheets: previews/v13/v13-compare-moegrip-side.png (drawing | model | model outline over drawing), v13-compare-slgrip-side.png (rifle photo | model | outline over photo), v13-compare-moegrip-3q.png / v13-compare-slgrip-3q.png (official 3/4 vs model). Heroes: previews/v13-{moe,sl}-hero-*.png.
- Remaining gaps: SL horn comes from the MOE drawing (the SL photo hides it); texture is bump-mapped flats, not molded TSP/stipple; no embossed MOE / MOE SL text (rule); rear-strap ribs on the SL and the exact rib pitch are approximate; cross-section crown is a constant-radius bevel, not measured from a rear/top photo (no true rear or top view exists); the MOE door latch and SL core walls are simplified; M4E1's sloped 33° tang still sits in the grip pocket (known rule in test-clip), the app grips keep a level top pad.

### v14 — Detail priority (popularity ranking of the visible catalog)
Ranked by how often a builder picks/sees the slot, then the most common parts in it. Full = Blender model traced from maker photos + real dims; Light = correct real dims/silhouette, simple procedural or low-poly Blender, no fine texture.

**Full detail (in order):**
1. Lower — aero-m4e1-lower, bcm-lower, psa-lower, aero-m5-lower, ba-lower/ba-enh-lower
2. Upper / complete uppers — aero-m4e1-thr/enh, bcm-upper, aero-ar15-upper, bcm-urg-*, dd-urg-ddm4v7, aero-urg-m4e1-rone
3. Handguard — geissele-mk16-13/9, bcm-mcmr-13/15/10, aero-atlas-s1-15, bcm-raider-m13, aero-r-one-*, dd-mfr-15, aero-enh-15
4. Optic — holosun-510c/he510c-gr, vortex-se16/se18, aimpoint-pro-lrp/fast, vortex-spitfire3, venom16, pst16, razor-g3
5. Stock — magpul-moe-sl, magpul-ctr, bcm-stock-mod0, magpul-sl-k, magpul-str, magpul-prs-g3, bcm-stock-mod3, moe-sl-s, aero-a2-stock
6. Grip — magpul-moe-grip, bcm-grip-mod3, magpul-k2, magpul-moe-sl-grip, bcm-grip-mod4/mod2, k2-plus, dd-grip, bcm-jc-mod4
7. Magazine — pmag30-window, pmag30, lancer-l5awm, pmag20/40/10, pmag20-lr, pmag-d60
8. Barrel (exposed profile only) — bcm-16-mid, aero-16-mid-556, bcm-14-5-mid, bcm-11-5, dd-16-gov, ba-18-rifle, others
9. Charging handle — radian-raptor/raptor-lt, bcm-ch-mod4, geissele-ach, aero-ch/ch-ambi/breach-ambi, bcm-ch-ambi-mk2, dd-grip-n-rip
10. Trigger (visible bow/shoe) — geissele-ssae/ssa/ssae-lp/g2s/s3g, bcm-pnt, alg-act/qms
11. BCG (seen in ejection port) — bcm-bcg, aero-bcg, toolcraft-bcg, bcm-ast-bcg, dd-bcg, aero-m5-bcg
12. Weapon light — sf-m600df, modlite-okw, sf-m640dft-pro, cloud-rein2, sf-m300c, streamlight-hlx
13. Suppressor — sf-socom556-rc2, hux-flow556ti, deadair-sandman-s/l, rugged-razor556, sico-*, cgs-hyperion, kac-mcq1, sf mini2/sb2/rc4
14. Optic mount — unity-fast-lpvo, vortex-pec30/34, kac-30/34mm, holosun-510c-spacer
15. BUIS rear — magpul-mbus3-rear, mbuspro-rear, scalarworks-peak01/02, kac-45-offset
16. Foregrip / handstop — magpul-afg/mvg/handstop, bcm-vg-mod3/kag, arisaka-handstop/vg, kac-fwd-grip
17. Laser — holosun-le321-gr/le221-gr/le420-gr, steiner-dbal-i2
18. Selector — radian-talon, bad-elite-ambi, fcd-sf50q/sf90

**Light detail (real dims, simple shape):**
muzzle devices (16), gas blocks (10), gas tubes (6), buffer tubes/kits (9), buffers (9), buffer springs (4), castle nuts (3), end plates (4), barrel nuts (3), crush washers/shims (5), LPKs (4), front BUIS (2), light mounts (6), pressure switches (8), QD mounts (4), rail covers (3), slings (6).

### v14 — Optics rebuilt in Blender (real inch frame, one shared script)
- Script: `blender/optics.py <variant>` → `assets/optics_<variant>.glb`; wired in models.js through `glbOptic(v, y)` (procedural models stay as fallback). Materials are named after app finishes (OPT_FIN). No logos or text.
- Shared geometry: one `lpvo()` builder drives Strike Eagle 1-6 / 1-8, Venom, Viper PST Gen II and Razor HD Gen III (same parts, only Vortex's L/H dimensions change); one Aimpoint PRO body GLB (`optics_aimpro`) is reused by both the LRP and FAST items, with the mount as its own GLB (`optics_lrp`, `optics_fast`); HE510C-GR reuses the HS510C model.
- Vortex dimension tables (inches; L1 overall, L2 front tube, L3 rear tube, L4 mounting length, L6 eyepiece, H1 objective, H2 eyepiece), from vortexoptics.com product pages / manuals:
  - Strike Eagle 1-6x24: 10.5 / 2.9 / 2.1 / 6.6 / 3.9, H1 1.2, H2 1.7, 30 mm, 18.5 oz
  - Strike Eagle 1-8x24: 10.0 / 2.9 / 1.9 / 6.4 / 3.5, H1 1.2, H2 1.7, 30 mm, 17.4 oz
  - Venom 1-6x24: 10.3 / 2.8 / 2.3 / 6.7 / (3.5 derived), H1 1.2, H2 1.8, 30 mm, 19.5 oz
  - Viper PST Gen II 1-6x24: 10.83 / 3.0 / 2.19 / 6.85 / 3.44, L5 0.5, H1 1.29, H2 1.81, 30 mm, 22.7 oz
  - Razor HD Gen III 1-10x24: 10.1, mounting length 6.3 (front 2.0, rear 2.5), eyepiece 3.4, objective 0.4, H 1.3 / 1.8, 34 mm, 21.5 oz (manual M-00274)
  - Turret cap heights are not published: estimated from the maker 3/4 photos (approx).
- Spitfire HD Gen II 3x: 3.0" long, 9.3 oz, 21 mm objective (Vortex). Width 1.92", top 1.46" above the axis, 1.42" clamp: measured from the maker front photo (scale from the rail, approx). Axis kept at catalog 1.6".
- Holosun HS510C: 3.3 x 1.68 x 1.78 in, 4.94 oz, window 0.91 x 1.26, 1.41" dot height (holosun.com). Side outline traced by hand from the maker right-side photo at 198.5 px/in (3.3" length).
- Aimpoint PRO: optic 115 x 55 x 55 mm (w/o covers); LRP + standard spacer = 39 mm (1.535") axis → catalog height changed 1.5 → 1.535. Unity FAST PRO: 2.26" axis, under 1.9 W x 1.4 L x 3.1 H in, two cross-bolts, built-in adjustable rear BUIS (unitytactical.com). LRP mount shape is approx (no published drawing).
- Refs: previews/ref-vtx-*.jpg (Vortex 3/4 product shots), ref-holosun-510c-side-{r,l}.jpg, ref-holosun-510c-3q.jpg, ref-aimpoint-pro-{side-l,side-r,3q,side-caps}.jpg. Compare sheets: previews/v14/v14-compare-*.png.
- Gaps: turret saddles are simple cylinders (real Vortex saddles are blended castings); no knurl/serration geometry (finish only); Spitfire body is a rounded extrusion, not the real faceted shell; HS510C lacks the side screw/rail details and the QD lever is a plain bar; Aimpoint photos show the QRP2 mount, not LRP/FAST, so mount shapes are from specs only; Razor is modelled black (maker photos are burnt bronze).

## v15: Aimpoint PRO + LRP, FAST, Vortex Spitfire HD Gen II 3x (branch accuracy-v7)
- **PRO + LRP** (photos: Aimpoint official left view, Streichers x4; previews/ref-aimpoint-pro-lrp-*). Calibrated from the 131 mm system length: 195 px/in, optical axis 1.536 in (39 mm) above the rail top. Old model had the body about 1.1 in off along the rail, controls on the wrong sides, closed flip caps and a generic mount.
  Now: tube + front hood, rounded-rect housing, elevation knob, windage cap with slots on the right, battery/rotary cylinder on top-right with knurled rings, front/rear hinge ears, flip caps shown open like the maker photo, LRP block with 8 lightening holes, FDE lever + ribs + hex nut.
  Gaps: lever is a plain bar (real one is curved with a pocket); no logos (intentional); mount side slots simplified; rear housing slightly boxy; covers open makes the optic taller than the closed one.
- **FAST**: Unity photos show one ring + angled post + top plate with two holes, not two rings + BUIS leaf. Rebuilt that way (spec height 2.26 unchanged). Body carries the same PRO fixes.
- **Vortex Spitfire HD Gen II 3x** (ref-vortex-spitfire-fl/fr/bl.jpg, ref-spitfire-gen2-3x-retail-fl.jpg; manual M-00289): length 3.0, width ~2.0 at the objective ring, axis 1.575 in above rail top. Built as a faceted shell (mirrored half-section, extruded X -1.18..1.22), separate objective/ocular rings, elevation turret on top, windage dial left-rear on the right side, battery cap on the right, +/- buttons on the left, integrated 2-leg QD mount with two bolts on the right jaw.
  Gaps: shell facets are simpler than the real one; mount legs are blocky (real is arched, open window); amber lens reads tan, the real one is orange-red; no logos or engraving; X positions of controls estimated from 3/4 photos (no clean side photo).

### v16 second pass (previews/v16/)
- **Spitfire**: v15 was scaled ~1.2x too wide. Re-measured the Vortex front photo (590 px = 2.0" overall incl. the right-hand dial => 295 px/in): body 1.56" wide, objective collar dia ~1.4", dome top 1.40" over the axis, dial dia 1.1" centred 0.25" above the axis, riser 1.12" wide x 0.82" tall below the body neck. Body section is a plateau + elliptical dome with flat side panels. Right: big knurled dial + slotted cap, small windage cap. Left: raised +/- pad. Riser: top plate, two A-frame legs with open window, clamp with jaws and 4 cross-bolt heads. Lens uses new `ember` app material (orange-red).
- **PRO**: housing top is 0.93" over the axis (v15 had 1.20); housing section is a superellipse (round tube feel); the "top-right cylinder" of v15 was wrong: the photo shows short knurled hinge barrels (dia 0.38) at the top front/rear edges, so 4 barrels replace it. Turret cap is taller (top 1.11" over the axis) with tether loop. LRP: ring block has rounded top section, plate flush with the jaws (+-1.44), lever rear end rounded.
- Compare sheets use the new `pfl/pfr/prl/prr` camera presets in shots-one.js (40 deg off the optic axis, 17 deg up) to match the maker photo angle; 3/4 sheets use the default wide lens, the side sheets use TELE=1.
- Gaps: PRO lever still a plain bar (real is curved with a pocket), no logos/text, mount side slots simplified; FAST post is a straight slab (real one is curved with big cutouts); Spitfire has no side photo so control X positions are estimates, button pad is simpler than the real recessed pad.

### v18 Spitfire rebuild (previews/v18/)
- Source: true left side view in Vortex's manual M-00289 (the 'Power/Illumination Buttons' image), saved as previews/ref-vortex-spitfire-side-manual.png and traced with blender/trace_profile.py -> blender/spitfire_side.json. Scale: 910 px = published 3.0" length (manual + vortexoptics.com) => 303 px/in; axis at the ring centres = 40 mm over the base (manual, lower-1/3 mount).
- Side view: body tube 1.32" tall (+0.70 / -0.62 about the axis), ~2.25x as long as tall; riser 0.96" tall with an open window. Manual: buttons on the left, battery compartment on the right.
- v15-v17 were wrong: the front/rear maker photos are shot from above, so the body top surface looked like a tall dome; the "2.0 in overall width" scale on those photos was also off (corrected ~340 px/in => riser 1.0" wide).
- Build: superellipse tube (n 2.5) intersected with the traced side silhouette; objective ring r 0.57, ribbed rubber eyepiece ring r 0.58; top elevation cap; right windage cap; right battery cap = 1.0" knurled disc (40 ribs) + slotted cap; left raised button pad + 2 buttons; riser = traced shape below the body, 1.0" wide, traced side window, fore-aft tunnel, 2 cross-bolt heads per side, lug.
- Gaps: top groove / rear step on the body not modelled; riser legs are straight extrusions (real ones have chamfers); no logos/text. Side overlay: render L/H 1.27 vs trace 1.30.

## v19: Blender magazines, charging handles, BCGs and triggers (2026-12-09)

Same pipeline as the v18 Spitfire: true side (or top) views traced with `blender/trace_profile.py`, scaled to a published or measured number, checked with an outline overlay. Sheets are in `previews/v19/`. Anything not published is marked approx.

**Magazines** (`blender/mags.py`, `blender/pmag30_side.json`, assets `mags_*.glb`)
- Base: Magpul MAG557-BLK gallery image 02 (left side). Rotated -7.4° so the magwell section is vertical, then scaled to Magpul's "Length, max 7.5 in" (141.7 px/in). The photo has a little yaw, so a 15 px rear-face strip was removed and x was divided by 0.98 (approx).
- Magwell section depth is 2.45 in (approx, photo). Lower body depth is about 2.6 in (approx).
- The lower body's front and rear edges are fitted quadratics. PMAG 20/40/10 are the same body cut or extended along that curve to Magpul's Length, max of 5.6 / 9.7 / 3.6 in, with the floorplate kept square to the body. This assumes the same curve on every length (approx).
- Width is 0.98 in (approx; Magpul does not publish it).
- Features, with positions from Magpul photos (approx): front grip grooves, left mag-catch slot, over-insertion ledge (traced), recessed panels in 3 columns × 1/3/5 rows (20/30/40), dot-matrix panel, flared floorplate. The window mag adds a clear slot with round-count ticks between the centre and rear columns.
- The procedural fallbacks are corrected to the published lengths: pmag30 7.6 → 7.5, pmag40 9.5 → 9.7, pmag10 4.4 → 3.6.
- Lancer L5AWM: the same PMAG-traced body at Lancer's 7.32 in length and 1.02 in width. Smoke body, black upper band, steel lips and visible rounds, per Lancer's product photo. Lancer's 2.84 in depth spec is not matched: the model's fore-aft extent is about 3.2 in with the PMAG curve (approx).
- Not rebuilt: pmag20-lr and pmag-d60 stay procedural.

**Charging handles** (`blender/chandles.py`, `blender/ch/t_*.json`, assets `chandles_*.glb`)
- Top-view planforms are traced from Aero product photos (mil-spec APRH100000C, BREACH large APRA700101C, BREACH small APRA700100C), a SpiceTac retailer photo of the Radian Raptor R0001, and BCM's Asymmetric MK2 medium photo.
- Scale anchors:
  - The SpiceTac measured photo gives a standard AR-15 handle of 2.050 in overall and a Raptor of 2.567 in. Radian says the Raptor is +0.517 in over mil-spec.
  - The Aero mil-spec trace at 2.050 in gives a 0.40 in shaft. All other photos are scaled from that shaft width, and the overall lengths come out at 6.9–7.2 in.
  - The Raptor's right lever is the traced left lever ×1.037, which matches the 2.567 in width ("right lever slightly longer").
- Approx: shaft height 0.22 in and head height 0.30 in. The BCM head traces only 1.45 in wide, possibly because of the photo's angle. The Raptor LT is the Raptor planform with polymer levers. BCM Ambi MK2 is the BCM left latch mirrored.
- Gaps: Geissele ACH and DD Grip-n-Rip have no usable top view (geissele.com 403, danieldefense.com 401, and the retailer photos found show the SCH, not the ACH). They use the earlier approx lever shapes on the shared Aero body.

**BCG** (`blender/bcg.py`, `blender/bcg/aero_bcg_side.json`, asset `bcg_m16.glb`)
- Traced from Aero's no-logo phosphate BCG (APRH100399C, right side). Scaled 117.4 px/in from the visible bolt shoulder (0.528 in, a buyer's measurement of a mil-spec bolt).
- Result: 6.98 in carrier and 0.95 in OD (approx; the same buyer measured a 6.675 in carrier, a 4.6 % disagreement).
- The carrier is a round bar intersected with the traced outline. It has the key and its screws, the right-side vent flat with 2 vent holes, forward-assist notches, and a bolt with 7 lugs and an extractor.
- One mesh is used for every brand. Carrier, bolt and key materials map to each brand's finishes (BCM/DD phosphate, Aero/Toolcraft/BCM AST nitride, steel keys). The Aero M5 keeps the 1.12 scale (approx).

**Triggers** (`blender/fcg.py`, `blender/fcg/*.json`, assets `fcg_g2s.glb`, `fcg_qms.glb`)
- Side views from Aero's G2S and ALG QMS product photos. Each is rotated and scaled so the two pin centres sit on the lower's trigger and hammer pin holes (0.899 in apart, from `blender/m4e1_lower.py`).
- G2S is the base for every Geissele (SSA, SSA-E, SSA-E LP, G2S, S3G). QMS is the base for ALG QMS/ACT and BCM PNT.
- Approx: 0.30 in part width. The traced spring legs are solid.
- Gap: the Geissele shoe differences (S3G flat/curved bow, SSA-E LP large pins) are not modelled separately.

**Barrels:** not rebuilt.
- Makers publish only the gas-block journal (0.750 in on the BCM/BA pages checked). No maker contour drawings were found for the catalog barrels, so the existing lathe profiles stay.

**Barrel weight check (not a rebuild).** BCM's 16" mid-length government barrel is published at 1.75 lb (28 oz, with extension). The existing lathe profile (`govBody`: .750 journal, 0.3125 under the handguard, 0.36 forward) works out to about 31 oz of steel with a 0.22 in bore, roughly 11 % heavy (approx; same check run by hand, bore radius 0.11 in). Likely cause: the forward taper and the extension are too fat. Fixing it needs a published contour drawing, and none was found (BCM, Aero, Ballistic Advantage and DD pages only list journal diameter, length, thread and weight). The ELW (.625 journal) is published at 1 lb 6 oz.

## v20: Blender weapon lights, suppressors and optic mounts (2026-12-09)

**Lights** (`blender/lights.py`, assets `lights_*.glb`; traces in `blender/lights/`). Lathe bodies with real diamond knurl geometry (0.03–0.035 in deep), ring grooves, wrench flats, bezel scallops, recessed lens + reflector. Catalog len/head updated to published values.
- SureFire M640DFT-PRO: traced from SureFire's left profile photo (217 px/in from the 5.9 in length; bezel 1.258 in). Side overlay matches.
- SureFire M600DF (5.56 in, 1.125 in bezel) and M300C (4.1 in, 1.125 in): same tail/body as the M640 trace with the Dual-Fuel head. Head/body split from SureFire 3/4 photos (approx; no side view published).
- Streamlight HL-X: traced from Streamlight's kit photo (81 px/in from the published 5.43 in length; 1.72 in height checks). Head is 1.42 in over the fins (traced; Streamlight lists no bezel diameter). The integral clamp is drawn in models.js.
- Cloud REIN 2.0: 5.96 in, 1.2 in bezel (Cloud Defensive). Tail and body traced from Cloud's gen-1 side photo (203.6 px/in), with the gen-2 head scaled to 1.2 in (approx split). Kit Picatinny mount is drawn in models.js.
- Modlite OKW-18650: traced from a dealer side photo (OKWFDE-2), 159 px/in from the published 30 mm head. That gives 5.62 in for the Scout-lug rifle body (approx; Modlite lists 5 3/8 in for the handheld package).

**Suppressors** (`blender/cans.py`, assets `cans_*.glb`; traces in `blender/cans/`). Each has a rear mount socket (0.55 in deep) and a recessed front face.
- SureFire SOCOM556: traced from SureFire's SB2 profile.
  - Published lengths: RC2 6.4 in (was 6.6), SB2 6.4 in (was 5.9), Mini2 5.0 in, RC4 6.3 in; all 1.5 in diameter.
  - RC2 and SB2 share one GLB.
  - Detail: Fast-Attach ratchet ring (30 teeth, 0.06 in deep), collar flats, latch pocket.
- Dead Air Sandman-S (6.8 in, was 6.9) and Sandman-L (8.9 in, was 9.0): traced from Dead Air side renders. Castellated KeyMo nut, ten flutes (0.075 in deep), plain front.
- Rugged Razor556: traced from Rugged's render. Rugged's page says 6.4 in (catalog had 5.4), 1.5 in diameter; the photo's aspect suggests ~7 in, so x is scaled to 6.4 and r to 1.5. Detail: oval scallops, ring grooves, front-cap tines.
- KAC MCQ-1: traced from KAC's side photo (110.6 px/in from 4.43 in; the body reads 1.48 in). Detail: flatted QDC collar, neck, 98 dimples (0.06 in deep), toothed cone.
- These are not traced (approx shapes):
  - HUXWRX Flow 556 Ti: from published dims (6.8 in, 1.8 in) with 18 front ports and 8 panels.
  - SilencerCo Omega 300 (6.98 in / 1.57 in, kept from catalog) and Saker 556 ASR (6.8 in; SilencerShop lists 6.4–7.3 in): silencerco.com fetch got a 403.
  - CGS Hyperion: 9.5 in, 1.75 in, per CGS.

**Mounts** (`blender/mounts.py`, assets `mounts_*.glb`). The base sits on the rail top (y = 0), with clamp jaws beside the rail. Ring stations are the same as `ringMount()` (x = −0.6 / 3.1). Tube axis is at the published height:
- Unity FAST LPVO: 2.05 in.
- Vortex PEC 30/34: 1.574 in (40 mm).
- KAC 30/34: 1.5 in.

No side drawings are published, so shapes are from maker 3/4 photos (approx). Details:
- Ring split lines (0.04 gap).
- Counterbored cap screws with hex sockets.
- Cross bolts.
- Unity skeleton windows and riser lightening holes.
- PEC chamfered blocks and side pockets.
- KAC round rings and knurled thumb nuts.

Unity's page lists "< 2.0 W x 5.5 L x 2.1 H in", which can't hold a 30 mm ring at a 2.05 in axis; the model follows the axis height.

**Gaps:**
- Holosun 510C spacer is still the procedural plate (Holosun lists no added height).
- Unity 34 mm ring not built (the catalog uses 30).
- Light mounts (Scout/M75) unchanged.
- REIN head split, M600DF/M300C head split, OKW length, and Razor length/diameter conflict are approx.
- Hyperion's milled pattern is simplified.

## v21: optic mounts reworked; Blender BUIS, foregrips, lasers, selectors (2026-12-09)
- Mounts (blender/mounts.py): axis heights unchanged (Unity FAST LPVO 2.05", Vortex PEC 1.574", KAC 1.5"), ring stations x -0.6 / 3.1.
  - Unity: side-profile web with tapered towers (front view flares from a 0.68" web to the ring), filleted beam, 5 through-windows, side-facet cap screws, clamp bar with 3 cross screws. Outline from Unity 3/4 photos: approx.
  - PEC: chamfered octagon rings with a 0.42" bottom chamfer, stepped cantilever arm with angled front end, side pockets. Approx.
  - KAC: round rings with split ears, narrow web and base, 2 knurled thumb nuts on the left. Approx.
- Lasers (blender/lasers.py), published L x W x H: Holosun LE321-GR 3.7 x 2.24 x 1.46", LE221-GR 3.43 x 1.77 x 1.34", LE420-GR 3.66 x 3.07 x 1.46" (holosun.com); Steiner DBAL-I2 3.82 x 2.76 x 1.71" (steiner-optics.com table, 504xx models; the page lists several models, so treat as approx). Emitter/cap layout from 3/4 photos: approx. Laser placement now uses real lengths (s 3.45, l 3.85).
- Rear BUIS (blender/buis.py): Magpul MBUS 3 rear aperture centre 1.42" over the rail, ~0.55" stowed; MBUS Pro rear aperture 1.42", 2.1" long stowed, ~0.38" stowed height (magpul.com). Scalarworks PEAK/01 and PEAK/02 sets: no published drawing; A-frame / folding-leaf outlines from photos, 1.42" height to match (approx).
- Foregrips (blender/fgrips.py): Magpul MVG length 3.0" (magpul.com); Arisaka Hand Stop 1.4 L x 1.3 H x 0.625 W"; Arisaka VG 2.5 H x 1.3 W" (arisakadefense.com). AFG, Magpul hand stop, BCM VG Mod 3 and KAG sizes approx (no published dimensions).
- Selectors (blender/selectors.py): lever reach kept from the catalog figures (approx); outlines from maker photos. Drum is not modelled (hidden in the lower).
- Gaps: no true side drawings for any of these, so outlines are traced from 3/4 photos; Radian page image was a small thumbnail; DBAL-I2 dimension row is ambiguous; KAC 45-degree offset BUIS and the front-only sights (MBUS fronts) are still JS.
- Sheets: previews/v21/v21-compare-mounts.png, -lasers.png, -buis.png, -foregrips.png, -selectors.png.

## v22: lasers and foregrips rebuilt (2026-12-09)
- New shared helper organic() in blender/bmg.py: voxel remesh + volume-preserving Laplacian smooth + decimate, so joined primitives fuse into one moulded skin with filleted junctions; crisp cuts and hardware are added afterward.
- Lasers (blender/lasers.py), same published L x W x H as v21 (DBAL row approx).
  - Holosun LE321/LE221/LE420: moulded housing with a raised rear hump, top ridge and emitter shrouds; raised side battery cap with a coin slot; open flip cover with a thumb tab and hinge knuckle on the laser aperture; illuminator/light heads with a deep ribbed bezel and reflector; coin-slot top cap, fluted top knob and button; knurled rear port; QD clamp with a flat tension lever. In the Holosun 3/4 photos the battery cap is on the same side as the emitter that has the flip cover, which puts it on the right (+z) in our frame. Layout approx.
  - DBAL-I2: squared housing with an angled top and a stepped lower front; two knurled aperture rings; small laser windows; battery tube with a knurled cap on the left; rotary selector with a fin, two guarded toggles and adjusters; QD clamp. Layout approx.
- Foregrips (blender/fgrips.py): outlines traced from maker photos, deep end forward. Published sizes as in v21; AFG, Magpul hand stop, VG Mod 3 and KAG remain approx.
  - AFG: hooked front with 3 lattice slots, 3 side flutes, edge ribs and 2 thumb holes.
  - KAG: through scoop window and 16 underside serrations.
  - Magpul hand stop: ribbed ramp and lip pockets.
  - MVG: curved front, waisted taper, and a 0.045" dimple field ray-cast onto the surface.
  - VG Mod 3: crosshatch side panels and edge serrations.
  - Arisaka HS: constant-thickness hook, 7-hole flower, slot through the hook.
  - Arisaka VG: raised rounded ring ribs.
- blender/selectors.py renamed to blender/safeties.py (assets safeties_*.glb): the old name shadowed Python's stdlib `selectors` module and broke Blender's glTF exporter for every later script.
- Sheets: previews/v22/v22-compare-lasers.png, previews/v22/v22-compare-foregrips.png (3/4 from below + left side per grip).

## v22b: AFG, KAG, Magpul hand stop re-proportioned (2026-12-09)
- Magpul M-LOK AFG: 3.93 x 1.72 x 1.04 in (dealer listing, Black Rifle Depot) and ~3.9 L x ~1.8 H in (International Shooting Supplies); modelled 3.9 L x 1.75 H. Steep wedge, raised rear lip, two large through-holes on the sloped face, 3 lattice slots in the front end.
- BCM KAG: no published dimensions; traced from BCM's side photo, L/H about 1.35 (2.3 L x 1.7 H, approx). Deep front leg with a large teardrop window through the side, serrated ramp.
- Magpul M-LOK hand stop: no published dimensions; traced from Magpul's on-gun photo, short base with a curved forward-curling hook, about 1.45 L x 1.27 H (approx).
- Note: rounded_poly with corner radii larger than the adjacent edges makes a self-intersecting outline, and booleans then empty the body. Keep fillet radii small on tight corners.
- Sheet: previews/v22/v22b-compare-foregrips.png

## v23 laser mockups (body silhouette + proportions only; blender/lasers_mock.py, not wired into the app)
- Holosun LE221: side traced from Holosun gallery image holosun-le221-rd&ir-5.webp (cdn.prod.website-files.com, LE221 product page), scaled to L 3.43 in (Holosun spec 3.43 x 1.77 x 1.34). Front tube layout approx from gallery 3/4 shots.
- Holosun LE420: side traced from holosun-le420-gr-low-3.webp (near tube only; the photo is slightly elevated), scaled to L 3.66 in (spec 3.66 x 3.07 x 1.46). Twin-tube front section approx.
- Holosun LE321: no straight-on side photo found on holosun.com (gallery 1-4 + main are all 3/4s) or in the manual (component sketch only). Side hand-drawn from the 3/4 shots, sized to spec 3.7 x 2.24 x 1.46 (holosun.ca): approx.
- Steiner DBAL-I2: no side photo found (steiner-optics.com has two 3/4s; dealer pages returned 403/429). Sized to 3.5 x 2.75 x 1.59 in incl. mount from the DBAL-I2 Technical Manual Table 2.2 (opticsplanet-hosted PDF; also Steiner spec sheet for 50433). The 3.82 x 2.76 x 1.71 row on steiner-optics.com is for discontinued 504xx models. Side/top shape approx.
- Unclear whether Holosun "H" includes the QD mount; the LE221 trace gives about 1.34 body + 0.44 mount, LE420 about 1.16 + 0.38 (approx).

## v24 Holosun LE321 primitive mockup (blender/lasers_le321.py, dims in blender/lasers/le321_fit.json; not wired into the app)
Method: separate primitives fitted by silhouette (blender/lasers/le321_fit.py, IoU 0.89-0.94) against four Holosun gallery photos (holosun-le321-rd-low-1/3/4 and the 1300x1200 main image, cdn.prod.website-files.com, LE321 page), ortho cameras fitted per photo, total extents forced to the published 3.7 x 2.24 x 1.46 in (holosun.ca; 1.46 taken as housing + top bosses, mount excluded: approx). No straight-on side/front photo exists, so every dimension below is approx (about +-0.1 in). Frame: x +muzzle, y 0 = housing bottom, +z right (cap/flip-cover side); the logo side is -z.
| primitive | size (in) | position |
|---|---|---|
| rear housing, box, bevel 0.07 | 1.97 L x 1.92 W x 1.21 H | x -1.52..0.45, z -1.01..0.91 |
| front lobe over the white-light tube, box | 1.16 L x 0.79 W x 0.97 H | x 0.35..1.51, z -1.01..-0.22 |
| bridge between tubes, box | 1.2 L x 1.13 W x 0.75 H | x 0.15..1.35, y 0.2..0.95 |
| laser / IR tube A (+z), cylinder along x | dia 1.04, length to x 1.85 (sticks out 1.40 past the housing) + bezel ring dia 1.18 x 0.25 | axis y 0.59, z 0.59 |
| white-light tube B (-z), cylinder along x | dia 0.90, to x 1.85 (out 0.34 past its lobe) + bezel ring dia 1.04 x 0.25 | axis y 0.63, z -0.54 |
| coin-cap turret, cylinder along y | dia 0.60, top y 1.46 | x -0.57, z 0.35 |
| button turret, cylinder along y | dia 0.60, top y 1.42 | x 0.0, z -0.5 (set by hand from the photos) |
| side battery-cap boss, cylinder along z | dia 0.56, out 0.12 beyond +z face | x -0.2, y 0.62 |
| rear focus knob, cylinder along x | dia 0.68, from x -1.85 to -1.42 | y 0.64, z 0.64 |
| QD mount block | 1.36 L x 1.18 W x 0.41 H | x -0.51..0.85, y -0.39..0.02 |
| QD lever block | 1.85 L x 0.20 W x 0.44 H | x -1.59..0.26, z -1.12..-0.92, y -0.27..0.17 |
Gaps: flip cover, rear selector lever, bezel/lens detail, logo recess and top grooves are not modelled. In the app the housing bottom must sit about 0.39 in above the rail top (mount block height).

### v24b: LE321 top knobs moved side by side
Measured knob-top centres in three Holosun photos (le321_4, main, le321_3) using the fitted cameras from le321_fit.json, approx ±0.1 in:
- coin-cap turret (+z): x about -0.35..-0.42, z about +0.51..+0.65
- button turret (-z): x about -0.35..-0.55, z about -0.50..-0.66
So the two knobs are side by side across the width, one over each front tube (tube axes z +0.59 / -0.54). v24 had coin (x -0.57, z +0.35) and button (x 0.0, z -0.50), i.e. staggered along the length (the button x had been set by hand).
v24b: coin (x -0.42, z +0.56), button (x -0.47, z -0.56); both dia 0.60 unchanged (photo diameters about 0.55-0.7, approx). Nothing else changed.

## v25 laser mockups: LE221, LE420, DBAL-I2 (blender/lasers_def.py + lasers_fit.py + lasers_prim.py; fits in blender/lasers/*_fit.json; not wired into the app)
Method as v24b: separate primitives, per-photo orthographic cameras fitted by silhouette overlap (hull of each primitive vs photo mask, IoU 0.81-0.94), overall extents pulled to the published size. Holosun top turrets are tied side by side (same x) with z on the two tube axes (checked on LE321 photos); their x and the DBAL turret x/z were then fitted to turret-top centres picked by eye from the photos (about +-15 px, so +-0.1 in or worse: approx). Frame: x +muzzle, y 0 = housing bottom (mount below), +z right. No fine detail.
Photos (all maker images): LE221 holosun-le221-rd&ir-1/3/4/5/6.webp + holosun-le-221-gr-main-1300x1200.webp; LE420 holosun-le420-gr-low-1/3/4.webp + holosun-le-420-gr-main-1300x1200.webp (cdn.prod.website-files.com, Holosun product pages); DBAL-I2 the two desert-sand 3/4 PNGs on steiner-optics.com/products/dbal-i2 (photos are desert sand; the mockup is tan, as asked). Sizes: LE221 3.43 x 1.77 x 1.34 and LE420 3.66 x 3.07 x 1.46 (Holosun spec tables; height taken as housing + top turrets, mount excluded: approx); DBAL-I2 3.5 x 2.75 x 1.59 in incl. mount (Steiner DBAL-I2 Technical Manual Table 2.2). Port naming for the DBAL from manual Fig 2-1. Only 2 photos of the DBAL, so its layout is the least certain.

### le221
| primitive | size (in) | position |
|---|---|---|
| house box | 3.07 L x 1.59 W x 0.95 H | x -1.49..1.58, y 0.00..0.95, z -0.82..0.77 |
| bridge box | 0.30 L x 0.81 W x 0.84 H | x 1.28..1.58, y 0.15..0.99, z -0.44..0.37 |
| tubeA cyl (x) | dia 0.89 x length 0.12 | axis y 0.54, z 0.37; x 1.28..1.40 |
| bezA cyl (x) | dia 1.03 x length 0.25 | axis y 0.54, z 0.37; x 1.37..1.62 |
| lensA cyl (x) | dia 0.69 x length 0.02 | axis y 0.54, z 0.37; x 1.62..1.64 |
| tubeB cyl (x) | dia 0.74 x length 0.22 | axis y 0.61, z -0.44; x 1.28..1.50 |
| bezB cyl (x) | dia 0.88 x length 0.25 | axis y 0.61, z -0.44; x 1.47..1.72 |
| lensB cyl (x) | dia 0.54 x length 0.02 | axis y 0.61, z -0.44; x 1.72..1.74 |
| coin cyl (y) | dia 0.35 x length 0.49 | axis x -0.51, z 0.37; y 0.85..1.34 |
| btn cyl (y) | dia 0.35 x length 0.45 | axis x -0.51, z -0.44; y 0.85..1.30 |
| cap cyl (z) | dia 0.80 x length 0.22 | axis x -0.59, y 0.74; z 0.67..0.89 |
| knob cyl (x) | dia 0.68 x length 0.30 | axis y 0.57, z 0.36; x -1.69..-1.39 |
| mnt box | 1.43 L x 1.84 W x 0.32 H | x -0.97..0.45, y -0.30..0.02, z -0.92..0.92 |
| mntlever box | 1.63 L x 0.41 W x 0.42 H | x -1.38..0.24, y -0.07..0.35, z -1.10..-0.69 |

### le420
| primitive | size (in) | position |
|---|---|---|
| house box | 3.13 L x 2.92 W x 1.16 H | x -1.68..1.46, y 0.00..1.16, z -1.39..1.52 |
| bridge box | 0.30 L x 1.67 W x 0.65 H | x 1.16..1.46, y 0.15..0.80, z -0.80..0.87 |
| tubeA cyl (x) | dia 1.25 x length 0.44 | axis y 0.70, z 0.87; x 1.16..1.59 |
| bezA cyl (x) | dia 1.39 x length 0.25 | axis y 0.70, z 0.87; x 1.56..1.81 |
| lensA cyl (x) | dia 1.05 x length 0.02 | axis y 0.70, z 0.87; x 1.81..1.83 |
| tubeB cyl (x) | dia 1.11 x length 0.45 | axis y 0.74, z -0.80; x 1.16..1.61 |
| bezB cyl (x) | dia 1.25 x length 0.25 | axis y 0.74, z -0.80; x 1.58..1.83 |
| lensB cyl (x) | dia 0.91 x length 0.02 | axis y 0.74, z -0.80; x 1.83..1.85 |
| coin cyl (y) | dia 0.52 x length 0.40 | axis x -0.48, z 0.87; y 1.06..1.46 |
| btn cyl (y) | dia 0.52 x length 0.36 | axis x -0.48, z -0.80; y 1.06..1.42 |
| cap cyl (z) | dia 0.50 x length 0.22 | axis x -0.20, y 0.55; z 1.42..1.64 |
| knob cyl (x) | dia 0.92 x length 0.24 | axis y 0.46, z 0.99; x -1.81..-1.58 |
| mnt box | 0.92 L x 2.05 W x 0.37 H | x -0.39..0.53, y -0.35..0.02, z -1.03..1.03 |
| mntlever box | 1.43 L x 0.65 W x 0.37 H | x -1.26..0.17, y -0.22..0.15, z -1.62..-0.96 |

### dbal
| primitive | size (in) | position |
|---|---|---|
| rear box | 1.28 L x 2.46 W x 1.10 H | x -1.77..-0.50, y 0.00..1.10, z -1.23..1.23 |
| front box | 1.50 L x 2.46 W x 0.95 H | x -0.50..1.00, y 0.00..0.95, z -1.23..1.23 |
| portL cyl (x) | dia 0.82 x length 0.38 | axis y 0.50, z 0.74; x 0.90..1.28 |
| portC cyl (x) | dia 0.79 x length 0.71 | axis y 0.35, z -0.20; x 0.90..1.61 |
| portR cyl (x) | dia 0.93 x length 0.82 | axis y 0.44, z -0.87; x 0.90..1.73 |
| adjAR cyl (z) | dia 0.71 x length 0.24 | axis x 0.56, y 0.61; z 1.13..1.37 |
| adjBR cyl (z) | dia 0.36 x length 0.22 | axis x 0.20, y 0.40; z 1.13..1.35 |
| adjAL cyl (z) | dia 0.71 x length 0.24 | axis x 0.56, y 0.61; z -1.37..-1.13 |
| adjBL cyl (z) | dia 0.36 x length 0.22 | axis x 0.20, y 0.40; z -1.35..-1.13 |
| turA cyl (y) | dia 0.70 x length 0.22 | axis x 0.78, z -0.63; y 0.85..1.07 |
| turB cyl (y) | dia 0.71 x length 0.20 | axis x -0.30, z -0.70; y 0.85..1.05 |
| turC cyl (y) | dia 0.65 x length 0.22 | axis x 0.46, z 0.77; y 0.85..1.07 |
| mnt box | 1.33 L x 1.38 W x 0.46 H | x -0.59..0.74, y -0.44..0.02, z -0.69..0.69 |
| mntlever box | 1.50 L x 0.21 W x 0.59 H | x -1.23..0.27, y -0.49..0.10, z -1.12..-0.92 |

## v26 lasers: detail pass (Holosun LE321-GR, LE221-GR, LE420-GR, Steiner DBAL-I2)
Detail pass on the layouts Chad approved ("close enough") in v24b/v25. Main primitives, fitted positions and sizes are unchanged (blender/lasers/*_fit.json, specs in blender/lasers_def.py; sources and published sizes are in the v23-v25 sections above). `blender/lasers.py` (replaces the v22 builder, kept as lasers_v22.py) builds `assets/lasers_<le321|le221|le420|dbal>.glb`: `sh blender/build_part.sh lasers <variant>`.
- Method: body, lobes, tubes, bezels and turret bosses are fused and softened (voxel remesh + smoothing, about 0.08 in fillets, same silhouette), then recesses, slots and grooves are cut, then small parts added.
- Holosun: lens recess + lens + front glass in each tube; LE321/LE420 white-light tube has a reflector cone; LE221 second tube is a knurled cap (24 grooves). Flip cover (open, on the +z flank of tube A) with hinge pin. Top turrets: slotted brass coin in a recess, button with 7 dimples. Side cap: slotted brass coin. Rear: grooved knob, selector disc + fin, window (amber on LE221, clear on LE321/LE420). Clamp: base plate with a 0.86 in rail slot, pivot pins, slim lever (max 1.0 in long, 0.11 in thick) on the -z side.
- DBAL-I2: tan body (FDE finish), black turrets (A grooved, C cap with slotted insert, B tan pad), black left/centre port tubes with bezels and lenses, tan right port with bezel and lens, knurled disc on the front face, grooved side adjusters, black tether loop on the right port.
- Not modelled: logos, text, engraved markings, small screws, battery-door seams, exact hole patterns on the top plate. Turret and port positions are only about 0.1 in accurate (fit by silhouette, not measured).
- Seating (app frame): y = 0 is the rail top; the clamp jaws sit 0.14 in below it and the slot is cut 0.14 in deep, so the unit sits on the rail (checked in the app at 4.5 in zoom: no gap on the LE321; the fit's mount bottom, -0.39 in the fit frame, is shifted to -0.14). Model is centred on x, and view3d.js places it by its real length (3.70 / 3.41 / 3.64 / 3.50 in for LE321 / LE221 / LE420 / DBAL).
- Finishes: Holosuns all anoBlack (LE221 was titanium in v22), DBAL ddc (FDE), brass coins, knurlBlack grooved parts.

## v27 foregrip mockups (rough; silhouette + proportions only; blender/grips_def.py + blender/grips_mock.py; not wired into the app)
Side/face outline traced from a maker photo, extruded across the depth with a taper and soft bevels. No details, no logos. Sheets: previews/v27/v27-mockup-afg.png, -vertical-grips.png, -kag-handstop.png (traced photo with red outline | mock side | two mock 3/4 views | other real photos).
| grip | L x H x W (in) | source of outline | what is approx |
|---|---|---|---|
| Magpul M-LOK AFG | 3.93 x 1.72 x 1.04 | Magpul on-hand photo 05 (near true side view, 1:1 traced; photo ratio 2.30 vs published 2.28) | bottom width taper (0.8 in at the bottom is a guess); sizes per Black Rifle Depot listing |
| Magpul M-LOK MVG | 1.55 x 3.0 x 1.1 | auto-traced product photo 02; height 3.0 in published (magpul.com) | face width 1.55 from photo ratio 0.517; depth 1.1 guessed |
| BCM VG Mod 3 | 1.45 x 2.2 x 0.95 | auto-traced BCM photo -2 | all approx (no published size; 2.2 H is the app's current value) |
| BCM KAG | 2.3 x 1.69 x 0.95 | auto-traced BCM photo -2 (slightly elevated; contour includes a little floor shadow) | all approx |
| Magpul M-LOK hand stop | 1.45 x 1.27 x 0.9 | hand-drawn in inches (no true side photo found) | all approx |
Findings: the AFG's published L/H ratio matches the photo, so the right grip is about 3.9 long and 1.7 tall with an arched underside, a tall slanted front leg with a toe and a short rear leg; it is not a long flat wedge.

## v27 mockups: PMAG 30 Gen M3 panel detail and BCG vents (rough; not wired into the app)
- PMAG 30 Gen M3 (and Window): sheet previews/v27/v27-mockup-pmag.png compares Magpul photos (p30_02 left side, p30_01 3/4, window_2 left side; saved from magpul.com in v19) with the current blender/mags.py model rendered in grey. No new geometry: the sheet is a review of the existing panel layout.
  - Layout matches: ridge band, 3 rows x 3 columns of recessed panels (narrow front column, wide middle, narrow rear), dot-matrix panel above the floorplate.
  - Off: the dot panel has 4 rows of large square dots where the real one is a dense grid of small round dots; the front/rear grip ribs on the real body edges are missing; the raised ridge band and side lugs are weak; the top section lacks the small moulded details around the catch (logos omitted on purpose); the window slot on the Window variant is straight-sided, the real one has rounded ends and shows round count holes.
- BCG (M16 profile): sheet previews/v27/v27-mockup-bcg.png compares Aero's right-side photo with the current blender/bcg.py and a mockup blender/bcg_mock.py (copy of bcg.py, app asset unchanged).
  - Current model: the two gas vent holes on the right-side flat are diagonal (one upper-rear, one lower-front); on the photo they are stacked vertically near the front end of the flat. Serrations are straight slots; the real ones are angled teeth.
  - Mockup: holes stacked vertically near the front of the flat (positions from the photo, approx), serrations angled. Still off: the flat is a rounded rectangle where the real pad is oval; serrations are shallow and slant the opposite way to the photo; small pin/hole on the serration row is missing.

## v28 detail pass on the approved v27 mockups (grips, PMAG, BCG)
Assets rebuilt: assets/fgrips_{afg,mvg,vg3,kag,hs}.glb, mags_{p30,p30w,p20,p40,p10}.glb, bcg_m16.glb. Sheets: previews/v28/v28-compare-detail.png (reference | before | after, side and 3/4, in the app's look), v28-compare-closeups.png (PMAG and BCG vs photos).
- Foregrips (blender/fgrips.py, outlines from blender/grips_def.py, unchanged from v27): moulded body (bevel + voxel smooth, bottom taper), black M-LOK plate with oblong T-nut slots at 1 in pitch and a screw head per slot on each side, shallow transverse grip grooves where the hand rests (AFG/KAG underside, hand-stop rear face, MVG/VG3 lower front and back). The v22 through-holes, lattice slots and KAG window were dropped (they belonged to the old outlines). Hand stop hook width unchanged (no better reference found); it is hand-drawn, 1.65 in long including the rear tail. Sizes and widths as in the v27 section (mostly approx).
- PMAG M3 (blender/mags.py, all variants): dot panel is now a dense grid of round dots (0.07 in pitch, 0.022 in radius, offset rows); small raised ribs along the front and rear edges of the lower body; stronger ridge band at the magwell/body step with a tab at each end; Window variant has a slot with rounded ends and 6 round count holes on each side. No logos or text.
- BCG (blender/bcg.py): oval vent pad; 30 ratchet teeth (vertical wall on the muzzle side) from the shoulder to the pad; the two vent holes stacked vertically at x -2.15 (v27 mockup had them too far forward); small pin hole above and larger hole in the tooth row (positions read from the Aero photo, approx). Mockup copy kept as blender/bcg_mock.py.
- Note: gltfpack was missing on the box; installed with `npm i gltfpack` in /workspace/bmg-scratch/gp and used via GLTFPACK=<path>/node_modules/.bin/gltfpack.

## v29: LPVO turret-casting mockups (branch accuracy-v9, NOT wired into the app)
Scope: Vortex Razor HD Gen III, Strike Eagle 1-6/1-8, Venom 1-6, Viper PST Gen II. Script `blender/lpvo_mock.py` (+ `lpvo_def.py` params, `lpvo_fit.py` overlay check); sheets in `previews/v29/` (untracked): `v29-mockup-lpvo-{razor,venom,se16,pst}.png`, `v29-razor-bronze.png`.
- Rebuilds the saddle as one fused casting (rounded hub + three necks), knurled-rim elevation / windage caps, illumination cap with a coin slot, knurled eyepiece end ring and magnification ring, throw lever (post + ball on SE/Venom; clip ring + tab on Razor; none on PST), objective bell on the PST. No logos or text.
- References (reference-only, never textures; Vortex declined image use): the maker manuals' "Understanding the controls" / dimension drawings (Razor M-00274 p.2-3 at 62 px/in, Venom M-00345 p.2 at 41 px/in, Strike Eagle M-00280 p.2 two cropped halves at 41 px/in, PST: only the product-page dimension picture at 31 px/in) plus the 3/4 product photos. These drawings are NOT true side views: they are taken ~15 deg from above, so heights/standoffs were solved by rendering the mock at that pose and matching the silhouette (IoU 0.95-0.96). Cylinder radii are unaffected by the tilt and match the published tube/eyepiece sizes.
- Fitted, not published (approx): elevation top height above the axis (Razor 1.37, Venom 1.40, SE 1.17, PST 1.30 in), windage face distance (Razor 1.37, Venom 1.30, SE 1.08, PST 1.25), illumination face distance (guessed ~0.07 less), cap radii, hub size. Total width across the caps comes out ~2.7 in (Razor). Top-view hub shape is a guess (no true top view found).
- Razor color: maker photos are burnt bronze. Sampled (lit) tube median RGB 92,73,74 in the manual drawing and 125,100,93 in the 3/4 photo. Proposed app finish (not applied): `burntBronze:[0x6a5148, 0.3, 0.55]` plus a darker knurl variant; tune in the app when wired.
- Known weak spots: PST (31 px/in reference, no lever info), SE stitch overlap (~15 px guess), generic knurl pitch/depth, no dial marks/screws, squarer hub than the real casting, 1-8x24 not re-traced (shares the 1-6 mock).

### v29b: throw-lever check (Chad: the little lever "doesn't look right"; many reference photos don't have one)
- Checked the maker product photos, manual drawings and parts sheets. Lever installed in the primary images: Strike Eagle 1-6 and 1-8 only (SE 1-6 fr/br/fl, SE 1-8 fr/fl/bl/br, manual drawing, manual text "screw-in throw lever"). Razor, Venom and PST: no lever in any product photo or drawing; Razor and Venom parts sheets list the throw lever only as a loose in-box accessory. Default is no lever.
- Removed the v29 Razor clip+tab lever and the Venom post lever. PST already had none.
- Strike Eagle lever rebuilt: one revolved pin traced from the manual drawing (x 3.15-3.41 from the eyepiece, top 1.48 in above the axis, width ~0.22-0.27): flared foot on a low rounded boss hugging the ring, waisted stem, rounded cap, ~6 deg lean toward the objective (approx), same finish as the scope, fused with the boss (voxel remesh) so no seam.
- Magnification ring on all four: knurl band plus smooth raised grip ridges (0.09 in wide) at both ends, as seen on the maker photos. Sheets: previews/v29/v29b-mockup-lpvo-{razor,venom,se16,pst}.png (untracked), each with a mag-ring close-up row next to the reference.

### v29c: Strike Eagle lever fixes + Razor bronze strip
- Strike Eagle lever moved from x 3.28 to x 3.455 in from the eyepiece, onto the smooth lip at the objective end of the magnification ring (ring 2.65-3.50, lip 3.41-3.50), where the maker 3/4 photos show it. Correction: the v29b report/notes called that lip the "rear" lip; it is the forward (objective-side) lip. Consequence: the lever now sits ~0.17 in toward the objective from where the manual side drawing puts it (the drawing shows it mid-ring), so the traced-outline overlay shows that offset.
- Round boss replaced by a shallow rounded saddle pad (~0.44 x 0.32 in, ~0.03 in proud of the lip); stem slimmed ~25% (narrow waist, gently flared foot, rounded cap).
- Razor bronze strip: the "mock bronze, same pose" panel was dark grey because the v29b sheet builder read `rb2/razor_pose.png`, which the lever-check re-render (no bronze flag) had overwritten with the black version. Fixed by rendering the bronze pose into its own folder (`rbc`) and pointing the strip there. Tube median RGB 97,79,77 (drawing reference 92,73,74).
- Sheets: previews/v29/v29c-mockup-lpvo-se16.png, previews/v29/v29c-razor-bronze.png (untracked).

## v30: LPVO detail pass, wired into the app (branch accuracy-v9)
Assets rebuilt: assets/optics_{se16,se18,venom,pst,razor}.glb. `blender/optics.py` now hands these five variants to `blender/lpvo_mock.py` (params in `blender/lpvo_def.py`; export mode writes finish-named materials); the old v14 `lpvo()` builder stays in optics.py for reference only. Sheets: previews/v30/v30-{se16,se18,venom,pst,razor}.png (maker photo | before = live v28 | after, whole scope, turret close-up, mag-ring close-up; untracked).
- Knurl: chamfered trapezoid teeth (run out at both ends), per-turret tooth counts; Razor = two rows of blocks staggered by half a tooth (maker photos). Counts are eyeballed from photos (approx).
- Turret caps: smooth skirt with raised graduation ticks (dashes only, no digits; SE/Venom/PST el + wd), dark o-ring where the cap meets the casting, flat face; plain round recess on the faces that show one (Venom/PST el+wd, SE wd; the maker's badge area is left blank); Razor illumination coin slot now actually lies in the cap-face plane (v29 had it rotated about the wrong axis).
- Mag ring: scale dashes (no digits) on the objective-side lip; Razor has the slotted screw head the maker photo shows in the ring (lever mount point, no lever). No other exposed screws are visible in any maker photo, so none were added.
- Strike Eagle saddle is now an ellipsoid swelling (0.40 x 0.23 x 0.60 in, approx) blended into the lip; pin lever unchanged from v29c. Lever only on SE 1-6 / 1-8 (photo evidence); Venom, PST and Razor have none, so the old v14 levers are gone from the live look.
- SE 1-8 (se18): 1-6 casting with its own published lengths; saddle centre 6.15 in and ring 2.45-3.33 in from the eyepiece are approx (read off the 1-8 manual drawing).
- Razor color: app finishes `burntBronze` [0x5c4a45, metal 0.3, rough 0.5, grain] and `bronzeKnurl` [0x483a36]; under the app lights the lit tube reads RGB ~131,110,106 vs the maker photo's 114-144 / 93-117 / 88-107. `dialMark` [0xd6d6d0] = white scale/tick marks. All three added to FIN / OPT_FIN in models.js.
- Still off: knurl is straight (real caps have angled/stepped blocks), dial ticks are raised not printed, no digits/logos by design, hub is still a little squarer than the casting, GLBs grew from ~44 KB to ~230-275 KB each (~1.2 MB total for the five).

## v31: stock mockups (branch accuracy-v10, NOT wired into the app; index.html unchanged at 8,203,747 bytes)
Scripts: `blender/stocks_trace.py` (photo -> side outline JSON, `blender/stocks_profile.json`) and `blender/stocks_mock.py` (`blender -b --python blender/stocks_mock.py -- <ctr|str|slk|mod0|prs|a2> <dir-with-stocks_profile.json>`): wide shroud over a narrow open frame, butt pad, traced through-holes, tube bore, on the app's buffer tube, collapsed and extended. Sheets in `previews/v31/stock_<id>_compare.png` (untracked). Photos are tracing reference only (no textures, no logos or text).
Catalog stocks (popularity rank is my judgment, not sales data) and state:
1. Magpul MOE SL (rebuilt in v12, GLB, traced) - fine. 2. Magpul CTR - procedural, plain extrusion. 3. BCM Mod 0 - procedural, wrong silhouette. 4. BCM Mod 3 = Mod 0 + decal. 5. MOE SL-K - procedural, wrong type (open triangle; real is a closed wedge). 6. STR = CTR + decal + lid. 7. MOE SL-S = SL-K + decal. 8. PRS Gen3 - procedural blocks. 9. Aero A2 - procedural slab.
Published dims used (in; scale checked by measured height): CTR L 7.0 H 5.2 W 1.7, 8.9 oz, LOP 10.3-13.6 (magpul.com; measured H 5.21). STR L 7.3 H 5.2 W 1.7 (2.6 max), 12.6 oz, LOP 10.7-14.0 (measured 5.16). SL-K L 6.6 H 4.3 W 1.7, 7.8 oz, LOP 10.4-13.7 (measured 4.34). SL-S L 7.4 H 5.3 W 1.6 (2.4 max), 13.3 oz, LOP 11.0-14.3 (not traced). PRS Gen3 L 11.1-12.5 H 5.2-6.0 W 1.7, 27.8 oz, LOP 14.4-15.8, cheek 0.8.
Estimated / retailer only (approx): BCM Mod 0 L 6.75 H 4.9 W 1.67, 8.4 oz from Wing Tactical copy (BCM publishes none; measured H 5.01 and the 1.148 in tube agree with the 75.7 ppi); the 3.3 in LOP travel is assumed. Aero A2 10.6 x 1.9 x 5.0, 24.5 oz from a retailer (measured H 5.22). PRS photo is cropped at the front, scale from H 5.6 (mid-range), front 4.45 in extrapolated to L 12.5; pad gap 0.5 in in the photo, collapsed/extended pad positions are approx.
Traced sources (reference-only): magpul.com gallery side photos ctr/8, str/10, slk/11, prs/10; Aero A2 maker side photo; BCM Mod 0 from a retailer photo on a rifle (rolled -18.5 deg to level the tube, front cut along the stock face).
Fit findings for the app (not changed): app stock length vs published CTR 7.5/7.0, STR 7.5/7.3, SL-K 5.9/6.6, Mod 0 7.1/6.75, PRS 10.5/11.1-12.5, A2 10.3/10.6; the app places every stock at one fixed notch (front at x -2.6, SL-K -3.4), no LOP positions. Collapsed fit on the 7.1 in tube: CTR/STR front at -0.3, Mod 0 -0.5, SL-K -0.65 (shorter shells would leave the tube end poking out the butt otherwise). SL-S/Mod 3 follow SL-K/Mod 0.

## v32: stock detail pass, wired into the app (branch accuracy-v10; not on main)
Scripts: `blender/stocks_trace.py` (photo -> outline + holes JSON `blender/stocks_profile.json`; new `mod3` and `sls` configs, `crop`/`cutline` options, grid crops for reading feature positions) and `blender/stocks.py` (builds all eight GLBs: `sh blender/build_part.sh stocks <ctr|str|slk|mod0|mod3|sls|prs|a2>`). GLBs `assets/stocks_<id>.glb` (13-29 KB each, ~175 KB total); `index.html` 8,203,747 -> 8,436,877 bytes. Sheets in `previews/v32/stock_<id>_compare.png` (untracked): reference photo, before, after, trace overlay, before/after 3/4. No logos or text on any model; the old decal-based procedural stock models stay in models.js only as a fallback while a GLB is missing.
Built from the real references: CTR (frame, QD cups, sling slots, adjust lever with serrations, rubber pad ribs), STR (adds the storage-tube lid and its two tubes), SL-K (closed wedge, sling slot, pad ribs, lever), Mod 0 (retailer photo rolled -18.5 deg; smooth pad, QD cup, cheek step), PRS Gen3 (cheek riser on two posts, lock knobs, two pad rods, ribbed pad at mid-travel), A2 (fixed slab, trapdoor line, swivel stud).
Mod 3 and SL-S are NOT Mod 0 / SL-K plus a decal: Mod 3 is traced from a retailer true-side photo (L 7.05 retailer copy, approx; H measured 5.3), SL-S from the maker's photo of it on a rifle (~34 ppi so the outline is coarse; L 7.4 / H 5.3 published, cut 0.815 so the tube-length extras are excluded).
Fixed positions (no collapse/extend feature): carbine stocks front at x -2.55 in the stock frame (about 3rd of 6 notches, same place the MOE SL sits), so even the shortest shell (SL-K 6.6 in, rear -9.15) keeps the 7.1 in tube inside; PRS and A2 front at -0.66, just behind the castle nut (old A2 0.0 and PRS -0.4 overlapped the nut). PRS pad gap 0.7 in = mid-travel (approx).
Still approx / off: Mod 0, Mod 3 and A2 sizes are retailer numbers; PRS front 3.5 in is extrapolated (photo cropped), total ~11.8 in vs published 11.1-12.5; SL-S outline is coarse; SL-S/STR storage tubes read as plain tubes; PRS knobs are discs; A2 swivel is crude; `spec.len` in template.html is unchanged (7.3/7.4/6.0/7.0/10/7.0/7.4/7.0/10).

## v32 live release (branch stocks-v32-live, merged to main)
Live: CTR, STR, SL-K, SL-S, Mod 3, PRS Gen3, A2 as the v32 GLBs. BCM Mod 0 is NOT live as the v32 model (Chad rejected it: boxy shell, sawtooth underside from traced pad/strut texture, small far-away source photo); it is back on the procedural Mod 0 and the "BCM" / "GUNFIGHTER" decal text on that model (and the "MOD 3" decal on the Mod 3 fallback) is removed. `assets/stocks_mod0.glb` dropped from this branch (kept on accuracy-v10). Other BCM text still in the app (grip decals, Raider handguard mark, receiver roll-mark texture) is untouched.
## v33: Mod 0 rework mockup (branch stocks-mod0-v33, NOT merged, NOT deployed)
Chad rejected the v32 Mod 0 (boxy, sawtooth underside, small far-away Wing Tactical rifle shot as the source). Sawtooth cause: the traced rear/strut edge picked up the pad herringbone and strut ribs; boxy cause: shroud top was capped flat and chamfered.
New sources (tracing reference only, no textures): Gun Place product photo `GFSMOD0BLK.jpg` (400 px clean studio side view, butt left; upscaled 4x for tracing), BCM's own gallery images (bravocompanyusa.com, BCM-GFS-MOD-0-BLK-2/-3/-4) and Battlehawk Armory main image for 3/4 views. Dimensions: BCM publishes none; L 6.75 / H 4.9 in are retailer-copy estimates (approx); the new photo's measured length/height ratio (1.38) agrees. Retailer shipping dims (2.5 x 7.05 x 10.25, 6.3 x 9.9 x 3.3) are box sizes, not the stock. Weight listings disagree (5.8 oz rifleconfigurator, 7.5 oz Heart of Texas, 8.4 oz Wing), so no weight is used.
Build: `blender/stocks_trace.py mod0` (new `up` option) then `sh blender/build_part.sh stocks mod0`: simplify eps 0.05 on the Mod 0 outline (drops the texture teeth), shroud section with real round top corners and a rising top line (0.042 in/in toward the butt, read off the photo), narrower lower latch housing (half-width 0.74), QD boss at (-5.15,-1.14), through sling slot, latch tab, pin hole. No ribs or serrations: the maker photo does show fine ribs on the strut's diagonal edge and a herringbone on the pad, left off for the mockup. Sheet: `previews/v33/stock_mod0_compare.png`. GLB 14 KB.
Still off: shell side shows shading creases from the sheared top; pad is a plain slab (no herringbone); strut edge ribs and the raised shoulder plate not modelled; lower housing step and front chamfer are traced coarsely (400 px source); scale is approx.

## v34: Mod 0 mockup, Chad's mark-up applied (branch stocks-mod0-v33, NOT merged, NOT deployed)
Chad marked the reference: RED = deep recesses with sharp walls (QD/sling pocket above the strut; triangle between strut and butt pad), strut and frame stay at full surface; BLUE = gradual convex bulge of the upper body side, apex on a horizontal line about mid-height (GREEN), easing back above and below.
Model (`blender/stocks.py` mod0): frame half-width 0.68 (strut, rim, lower housing 0.74 at full surface), pocket floors at 0.28 (0.40 deep, approx), pocket 1 x -6.0..-4.2, y -1.0..-1.55, pocket 2 triangle (-5.98,-1.95) (-4.85,-1.97) (-5.98,-3.27) read off the traced grid; the through sling slot sits between them; QD boss rises from the pocket floor. Shell section `sec_bulge`: half-width 0.835 at y -0.2 easing to 0.69 at the bottom edge and under the round top corners (the 0.15 in bulge is an estimate, approx). L 6.75 / H 4.9 in approx unchanged. No ribs, herringbone or serrations, no logos/text. Sheet `previews/v34/stock_mod0_compare.png` (lit Blender renders; untracked).

## v35: Mod 0 clean rebuild (branch stocks-mod0-v33, NOT merged, NOT deployed)
Chad on v34: right idea, looks terrible (faceted shell, streaky shading, jagged/boxy pockets, wobbly silhouette). Rebuilt as `blender/stocks_mod0.py` (`sh blender/build_part.sh stocks_mod0` -> `assets/stocks_mod0.glb`, 43.7 KB, ~8.3k tris, was 16 KB): hand-picked smooth silhouette (key points read off the traced grid of the Gun Place photo, Catmull-Rom top line, filleted corners; no traced texture teeth), upper side = outline prism INTERSECT a smooth bulge section (hw 0.69 at the ledge, 0.835 at y -0.2, easing back under the rounded top; ~0.15 in bulge, approx), 0.14 in outer edge round, then pockets cut with sharp walls (0.42 in deep, approx): QD pocket as a filleted rounded rectangle with a blind QD boss and thin steel ring, clean triangle behind an even-width (0.30 in) strut, through sling slit, latch tab, pin dimple; rear pad is a separate rubber piece (slightly wider than the shell, 0.09 round). Normals: smooth, sharp only above 38 deg (pocket walls, slit, pad edge). index.html 8,469,389 bytes (live 8,410,917). L 6.75 / H 4.9 in approx. No ribs, herringbone, serrations, logos or text. Sheet `previews/v35/stock_mod0_compare.png` (Cycles, the app's polymer 0x151516 r0.7 / rubber 0x101010 r0.95 / nitride; untracked).
Still off vs the photos: no raised shoulder plate / panel step on the upper rear side, lower housing is not a separate bevelled piece, pad is a thick slab (real pad is a thinner rolled rubber edge), pocket 1 slightly smaller than the real one, front end is a plain bore with no chamfer detail, ribs/herringbone/strut serrations still to do.

## v36: Mod 0 roof ridge + rear step (branch stocks-mod0-v33, NOT merged, NOT deployed)
Chad on v35: recess is fine; the protruding part needs to be more aggressive, come to a soft point on the green line, and cut off abruptly before the butt pad.
Model (`blender/stocks_mod0.py`): upper side is now a roof section: two near-straight faces angling out from the ledge (half-width 0.60 at y -0.98) and from under the top (0.62 at y 1.25) to a ridge at y 0.02 (green line), half-width 0.87, ridge rounded by radius 0.05 (soft point, not a crease). That is about a 0.27 in rise from ledge to ridge vs ~0.15 in on v35 (all approx, judged from the 3/4 photos; no published width). The roof runs to the front end. At the rear, 0.47 in in front of the pad front edge (approx), the shell is cut back to a rounded shoulder section (max half-width 0.795) so the roof ends on a distinct step face. Pockets unchanged. ~7.8k tris, GLB 42.1 KB, index.html 8,467,265 bytes. No ribs, herringbone, logos or text. Sheet `previews/v36/stock_mod0_compare.png` (Cycles, app materials; untracked): reference, v35, v36 in side, rear 3/4, front 3/4 and a front end-on section (model cut behind the front end, pad hidden). No end-on reference photo exists.
Still off: ridge is a soft point but reads fairly gentle in the side view; rear step is clear in rear 3/4 but its outline is a curve, not the reference's straighter shoulder line; pad still a thick slab; front bore plain.

## v37: Mod 0 detail pass on the approved v36 shape (branch stocks-mod0-v33, NOT merged, NOT deployed)
Chad approved v36 ("close enough"); silhouette, pockets, ridge and rear step kept (same outline, pocket polygons, roof section, step position).
Added in `blender/stocks_mod0.py` (all sizes approx, read off the maker/retailer photos, not published): fine cross ribs on the strut's diagonal outer edge (~0.085 in pitch, 0.035 in deep grooves across the full edge, ~20 ribs; they notch the silhouette like the photo); herringbone on the pad's rear face (separate rubber mesh `padribs`, ~0.075 in pitch chevrons, 0.02 in high, ~0.5 slope, smooth rolled border left around it); thinner rubber pad (front-edge band 0.24-0.52 in instead of 0.36-0.75, edge roll 0.11 in; the body now runs back to the pad so the pockets and step keep their positions); lower housing as its own bevelled mesh `lower` (0.03 in proud of the shell, 0.035 bevel, same outline) with a 0.04 in panel line above it; 45 deg 0.06 in chamfer on the front bore; steel latch tab now has a pivot pin. Also fixed a v36 leftover: the rear-shoulder cutter left a 0.1 in see-through slit across the stock at y -1.3..-1.4 behind the QD pocket (showed as a white notch in side views).
Size: 6.7k tris, GLB 55.6 KB (v36 42.1 KB); index.html 8,485,261 bytes (v36 8,467,265; +17,996). No logos, text or brand marks. Sheet `previews/v37/stock_mod0_compare.png` (Cycles with the app's polymer/rubber/nitride values + one in-app screenshot on the rifle; untracked).
Still off: lower housing front is not the reference's separate bevelled nose (silhouette kept), the pad herringbone is a bit coarse and uniform vs the maker's wrapped texture, strut ribs run the full edge width (the real ones end before the edge radius), front bore has chamfer only (no latch cavity inside), pad is still a single wrapped piece with no seam line.

## v39 rough mockups: weapon lights and lasers (blender/lights_mock_v39.py, blender/lasers_mock_v39.py; GLBs in blender/mockups_v39/; not wired into the app)
Rough silhouette pass only, for Chad's shape review. Reuses the v20 light traces and the v24b/v25 laser primitive fits (sources and photos listed in the sections above). Maker photos are tracing references only, never textures. No logos or text.
- Lights, published: SureFire M640DFT-PRO L 5.9 in, bezel 1.258 in; M600DF L 5.56 in, bezel 1.125 in; M300C L 4.1 in, bezel 1.125 in; Streamlight HL-X L 5.43 in (head over fins 1.42 in traced: approx); Cloud REIN 2.0 L 5.96 in, bezel 1.2 in; Modlite OKW head 30 mm, body L 5.62 in (scaled from photo: approx).
- Lights, approx: M600DF/M300C head-body split, REIN gen-2 head split, mount block sizes (Scout Pro saddle + clamp, M75 rings, HL-X integral clamp + thumb wheel, REIN kit clamp, OKW Scout lugs). Grip bands are smooth stand-ins for knurl.
- Lasers, published L x W x H: Holosun LE321-GR 3.7 x 2.24 x 1.46 in; LE221-GR 3.43 x 1.77 x 1.34 in; LE420-GR 3.66 x 3.07 x 1.46 in; Steiner DBAL-I2 3.5 x 2.75 x 1.59 in incl. mount (manual Table 2.2).
- Lasers, approx: emitter, turret, battery-cap and mount layout/sizes (fitted from 3/4 photos, about +-0.1 in). DBAL-I2 built as an exact boolean union of the fitted primitives with small edge bevels (machined, crisp steps); Holosuns use the smoothed moulded body.

### v39b: Steiner DBAL-I2 front-face fix
Catalog entry steiner-dbal-i2 "DBAL-I2 Visible + IR Laser / IR Illuminator" (steiner-optics.com/products/dbal-i2). Front layout checked against Steiner's desert-sand front 3/4 photo (v25/ref/d1.png) and the DBAL-I2 Technical Manual Fig 2-1 (opticsplanet-hosted PDF): item 2 IR ILLUM exit port (large protruding tube), item 3 3V CR123A battery cap and compartment (knurled disc between the two ports, with tether), item 4 IR POINT laser exit port (smaller tube). So the front has 2 emitter apertures + 1 solid battery cap, not 3 lenses. v39 had put a recessed lens in all three ports. Fix (blender/lasers_mock_v39.py, DBAL only): battery cap (portC) is now a solid body-colour face with a shallow rim groove and a coin slot; lenses only in portL (IR POINT) and portR (IR ILLUM). Silhouette, turrets and mount unchanged. Photos are tracing references only.

### v39c: DBAL-I2 battery cap pulled back and separated (Chad: cap too far forward, clipping into the illuminator)
In blender/lasers_mock_v39.py (DBAL only; fit json unchanged). Front protrusion past the housing front: left laser tube 0.278 in, battery cap 0.606 -> 0.13 in, IR illuminator 0.722 in (mesh check: cap front 0.15 in behind the left tube front, 0.59 in behind the illuminator front). Lateral: the fitted cap overlapped the illuminator (centre distance 0.682 < radii 0.396 + 0.464, gap -0.178). Now cap radius 0.396 -> 0.33, cap moved 0.05 in toward the left laser tube, illuminator moved 0.10 in outward. Resulting gaps: cap to left tube 0.157 in, cap to illuminator 0.035 in (both positive, no overlap). Side effect: overall width 2.74 -> 2.81 in (published 2.75 in incl. mount), approx.

## v39 detail pass: weapon lights and lasers (blender/lights_detail_v39.py, blender/lasers_detail_v39.py; wired into assets/ on branch lights-lasers-v39, not merged)
Built on the approved v39c geometry (DBAL-I2 recessed solid battery cap, clean gaps on both sides). Published lengths/bezels unchanged (see v39 list above). No logos or text on any model; photos are tracing reference only.
- SureFire M640DFT-PRO / M600DF / M300C: 3 lanyard holes through the Z68 tailcap shroud flange, recessed rubber tail button with a raised rim ring. Hole size/positions approx.
- Streamlight ProTac HL-X: knurled tailcap push-button shroud with 6 straight grip grooves and a rubber push button at the rear. Groove count/depth approx.
- Cloud Defensive REIN 2.0: recessed oval pocket around each rubber side button on the tail body (pocket size approx). Bezel scallops, knurl bands and tail slots already on the live model.
- Modlite OKW-18650: 6 shallow scallops on the front bezel rim (count/depth approx). Head flutes, ring-finned tail neck and Scout lugs already on the live model.
- Holosun LE321-GR / LE221-GR / LE420-GR: top windage/elevation turrets (slotted coin screw, dimpled button), side battery cap with slotted coin, open flip-up lens cover with hinge pin, rear grooved mode knob, selector dial with pointer, indicator window, ring groove on each emitter bezel. Sizes approx (fitted from photos).
- Holosun LE221-GR right tube: now a knurled end cap (24 grooves, chamfered rim, dark recessed centre face), not an emitter lens, matching the reference photo.
- Steiner DBAL-I2: 45 deg chamfers on the two top front corners (size approx), black bezel rings with recessed lenses on IR POINT and IR ILLUM, knurled battery-cap rim (straight grooves), side windage/elevation adjusters, top knurled mode selector, tan turret pad with knurled coin, slotted adjuster, rubber lens-cap tether loop on the illuminator. Laser rail mounts: rail slot under the base, pivot pins.

## v40 rough mockups: suppressors (branch suppressors-v40, blender/cans_mock_v40.py; GLBs in blender/mockups_v40/; NOT wired into the app)
Rough silhouette pass only, for Chad's shape review. Same frame as the v20 cans (blender/cans.py): x = 0 at the rear (mount) face, x = L at the front cap, y = 0 on the bore axis. Each mockup keeps the rear mount socket (0.55 in deep) and a front bore. Maker/dealer photos are tracing references only, never textures. No logos or text. Fine knurl, flutes, dimples, waffle texture, small ports and star slots are left for the detail pass; coarse stand-ins are used only where a feature defines the silhouette (KeyMo nut castellations, Razor front-cap teeth, Hyperion crown, Saker ASR ratchet ring).
Catalog: 12 suppressors (src/template.html `suppressor` slot). The live SB2 uses the RC2 GLB (`cans_rc2`); v40 gives SB2 its own mockup GLB (same outer shape as RC2). Muzzle devices (flash hiders/brakes incl. "Flash Suppressor Assembly") are a separate slot and are not part of this pass.

| Part | Published L x dia | Mockup silhouette | Finish in mockup |
|---|---|---|---|
| SureFire SOCOM556-RC2 | 6.4 x 1.5 in (SureFire) | SB2 side trace: Fast-Attach collar (rounded octagon, approx) with latch lever on top, groove, straight tube, slightly domed front rim with recessed face | black |
| SureFire SOCOM556-SB2 | 6.4 x 1.5 in (SureFire) | same outer shape as RC2 (SB2 differs internally: larger bore) | black |
| SureFire SOCOM556-MINI2 | 5.0 x 1.5 in (SureFire) | RC2 rear/collar, shorter tube, faceted front rim | black |
| SureFire SOCOM556-RC4 | 6.3 x 1.5 in (SureFire) | RC2 rear/collar, tube tapering over the last ~0.8 in to a smaller front face (nose length/front dia approx from SureFire 3/4 photo) | dark grey (app cerakoteGrey) |
| Dead Air Sandman-S | 6.8 x 1.5 in (Dead Air) | side-render trace: rounded castellated KeyMo nut, two thin spring rings, straight body, flat front with small chamfer | black |
| Dead Air Sandman-L | 8.9 x 1.5 in (Dead Air) | as Sandman-S at 8.9 in | black |
| Rugged Razor556 | 6.4 x 1.5 in (Rugged) | render trace: rear locking collar with grip flats, groove, scalloped grip band (plain in rough), straight tube, front cap with toothed rim | black |
| HUXWRX FLOW 556 Ti | 6.8 x 1.8 in (HUXWRX) | HUXWRX 3/4 photo: stepped, faceted rear QD base (approx), straight tube, rounded front rim, ring of 16 front ports (approx count/size) | titanium grey (sold FDE or black Cerakote) |
| SilencerCo Omega 300 | 6.98 x 1.57 in (catalog; SilencerShop lists 7.08 in) | SilencerShop photos: flat rear with direct-thread mount, straight tube, three ring grooves near the front, flat front cap (star slots later) | black |
| SilencerCo Saker 556 ASR | 6.8 x 1.5 in (catalog; SilencerShop lists 6.4-7.3 in by front cap) | SilencerShop photos: rear ASR ratchet collar, straight tube, gently rounded/tapered front | black |
| CGS Hyperion | 9.5 x 1.75 in (CGS) | CGS photos: flat rear with threaded insert, straight tube, castellated front crown | titanium grey |
| KAC 5.56 MCQ-1 | 4.43 in overall (KAC); collar 1.5 in | side-photo trace: rear QDC collar with flats, narrower neck, straight body, conical nose to small toothed front | black (KAC photo is FDE) |

Approx sub-dimensions: SureFire collar length ~0.87 in and latch lever size; Sandman nut length ~0.88 in; Razor collar ~0.66 in; HUX rear base step ~0.6 in long, r ~0.70; Omega groove positions; Saker collar ~0.65 in and nose taper; Hyperion crown depth; MCQ neck length. All fitted from photos, about +-0.1 in.

## v40 rebuild of 4 suppressors after Chad's review (branch suppressors-v40, blender/cans_mock_v40.py; NOT wired, NOT merged)
Chad: "The huxworks, silencerco Omega, hyperion, and Knights armament are all wrong... look at many reference photos for each one." Only these 4 were rebuilt; the other 8 mockups are unchanged. Still rough shapes, no detail pass.
References (tracing only, never textures, no logos/text): SilencerShop studio galleries (side, front 3/4, front end, rear/mount) for HUXWRX FLOW 556 Ti, SilencerCo Omega 300 and CGS Hyperion; KAC / dealer side photos for the MCQ-1. Local copies in scratch only (not committed). Side profiles were measured in pixels and scaled to the published length/diameter.
Compare sheets: previews/v40/suppressors_4fix_1.png (HUXWRX + Omega) and suppressors_4fix_2.png (Hyperion + MCQ-1). Each row: 2 reference angles, then new mockup side, front 3/4, front straight-on, rear/mount 3/4. For the MCQ-1 both references are side views (no clear front 3/4 studio photo found).

| Part | Published | Rebuilt rough shape | approx (from photos) |
|---|---|---|---|
| HUXWRX FLOW 556 Ti | 6.8 x 1.8 in (HUXWRX) | rear QD base dia ~1.37 in with wrench flats (8, approx), shoulder tapering out to the body by ~0.8 in; straight body; front ogive over the last ~0.8 in down to a chamfered front; ring of 16 elongated teardrop vents cut into the ogive; tri-lobe (rounded triangular) central flash-hider cap at the front. Old version was a plain cylinder with 16 round holes. Subtle printed body panels/texture left for detail pass. | base length ~0.45 in, shoulder, vent count/size, lobe size |
| SilencerCo Omega 300 | 6.98 x 1.57 in (catalog; SilencerShop 7.08 in) | rear direct-thread/Bravo base ring with spanner notches (~0.2 in); smooth tube; Anchor Brake at the front ~1.0 in long: three separate discs (dia ~1.49 in) on a central core (dia ~1.0 in) with deep open gaps between discs and 4 posts per gap; front disc face with radial brake slots and holes. Old version had three shallow grooves on a solid tube. | disc thickness/gaps, core dia, post count |
| CGS Hyperion | 9.5 x 1.75 in (CGS), 5/8x24 direct thread; full size, not Hyperion K (6.4 in) | x = 0 at the rear of the threaded boss (~0.5 in, dia ~0.62 in), stepped rear base; rear section ~0.7-3.7 in with 8 longitudinal angular flutes; smooth middle; raised stepped block band ~5.9-6.5 in; smooth front section; front end cap with notched rim. Note: the studio photos show the fluted section on the rear half, beside the threaded mount, not at the front. Old version had a flat rear and a castellated crown only. | boss length/dia, flute count/depth, band position |
| KAC 5.56 MCQ-1 | 4.43 in OAL (KAC) | rear QDC collar dia ~1.50-1.61 in to ~1.42 in, crenellated rear rim and recessed windows on the flats; thin ring; narrower neck dia ~1.24 in ~1.50-1.88 in; shoulder to body dia ~1.52 in; straight body to ~4.08 in; short blunt chamfered PRT nose over the last ~0.35 in to a small slotted front. Old version had a longer conical nose. Dimple texture left for detail pass. | collar flat count, window size, nose slot pattern |

## v40 detail pass: all 12 suppressors (branch suppressors-v40, blender/cans_detail_v40.py; GLBs in blender/detail_v40/; wired into assets/, not merged, not deployed)
Chad approved all 12 rough shapes ("Shapes look good, add details to all 12"). The detail script starts from the approved rough profiles in cans_mock_v40.py, so every approved silhouette is kept, including the rebuilt FLOW 556 Ti, Omega 300, Hyperion and MCQ-1. Details are shallow cuts or small additions (0.01-0.06 in). No logos or text; photos were tracing reference only.
SB2 stays shared with the RC2 model (cans_rc2), as on main; SB2 and RC2 have the same outer shape.

| Part | Details added |
|---|---|
| SureFire SOCOM556-RC2 / SB2 | Fast-Attach latch housing gets a release button and hinge pin; index-ring groove on the collar; front weld band and seam line; 6 notches in the recessed front end cap |
| SureFire SOCOM556-MINI2 | same collar/latch details; faceted front rim kept, with 6 end-cap notches; front weld band and seam |
| SureFire SOCOM556-RC4 | same collar/latch details; 3 stepped rings on the tapered nose; 4 notches at the nose tip; weld band before the nose |
| Dead Air Sandman-S / -L | 10 round-ended longitudinal body flutes (S ends ~4.8 in, L ~4.75 in, from the v20 traces); KeyMo nut castellations kept plus 12 grip flats on the front half of the nut; spring rings kept; front seam |
| Rugged Razor556 | 10 rounded-oblong grip recesses on the Dual Taper collar; 10 scallops on the grip band behind the collar; 3 body weld-seam grooves; front-cap teeth extended back to 0.30 in |
| HUXWRX FLOW 556 Ti | rebuilt silhouette kept (faceted rear QD base, chamfered nose, 16 teardrop vents, tri-lobe cap); 4 subtle printed contour bands on the body |
| SilencerCo Omega 300 | rebuilt open 3-disc Anchor Brake kept; rear wrench notches slightly deeper; rear weld seam and seam where the brake joins the tube |
| SilencerCo Saker 556 ASR | ASR ratchet ring kept; 2 ASR collar grooves; ASR latch on top of the collar; waffle texture as 14 staggered rows of 16 shallow square pockets; front seam |
| CGS Hyperion | rebuilt full-size shape kept (rear flutes, mid block band, notched front cap); 3 thread lines on the rear boss; seam groove behind the block band |
| KAC 5.56 MCQ-1 | rebuilt stubby shape kept (QDC collar, neck, short blunt 3-slot nose); dimpled body: 6 staggered rows of 14 shallow dimples, low-poly spheres |

Triangle counts (raw): RC2/SB2 5,044; MINI2 6,217; RC4 8,218; Sandman S/L 7,084; Razor 9,217; HUX 9,552; Omega 8,484; Saker 12,966; Hyperion 6,592; MCQ-1 10,194.
Compare sheets: previews/v40_final/suppressors_final_1..4.png and suppressors_mounted_final.png (not in git).

## v41 rough mockups: muzzle devices (branch muzzles-v41, blender/muzzles_mock_v41.py; GLBs in blender/mockups_v41/; render helper blender/mz_render_v41.py; NOT wired into the app)
Rough silhouette pass only, for Chad's shape review. Frame = app muzzle frame: x = 0 at the barrel thread shoulder, +x toward the muzzle, +y up. Length = overall length including the part that covers the ~0.6 in of barrel threads. Each mockup has a rear thread socket and a bore. Maker/dealer photos are tracing references only, never textures. No logos or text. Knurl, fine chamfers, serrations and small holes are left for the detail pass; QD interfaces are coarse stand-ins (threads as ridges, ratchet teeth as bars).
Catalog: 16 muzzle devices (src/template.html `muzzle` slot). Diameters are not published by any of these makers, so every OD is approx (fitted from photos). "Catalog" = `spec.length` in src/template.html.

| Part (variant) | Published length | Mockup L x max OD (in) | Mockup silhouette / features | Finish |
|---|---|---|---|---|
| SureFire WARCOMP 5.56, 1/2-28 (warcomp556) | 2.7 in (SureFire) | 2.70 x 1.03 (flange) | rear boss, SOCOM flange, wrench-flat band, two staggered rings of round comp ports, 3 open tines with rounded tips | black (DLC) |
| SureFire WARCOMP 7.62, 5/8-24 (warcomp762) | not published by SureFire; catalog 2.6 (approx); one dealer lists 3 in | 2.60 x 1.17 | same as 5.56, scaled up | black (DLC) |
| SureFire SOCOM 3-Prong (sf3p) | 2.6 in (SureFire); catalog says 2.3 | 2.60 x 1.00 | SOCOM flange, wrench flats, two labyrinth seal grooves, 3 open prongs | black (DLC) |
| BCM Compensator Mod 0 (bcm0) | BCM: "shorter, similar in length to an A2"; Global Ordnance lists 6.25 cm (2.46 in); catalog 2.0 (approx) | 2.00 x 0.88 | birdcage-style comp: 6 slots around (incl. bottom), closed front ring, step collar | black |
| BCM Compensator Mod 2 (bcm2) | not published; catalog 1.9 (approx) | 1.90 x 0.89 | large left/right side windows, smaller top window, closed front | black |
| BCM Compensator Mod 4 (bcm4) | not published; catalog 2.2 (approx) | 2.20 x 0.88 | rear wrench-flat collar, slightly tapered body, one elongated window per side opening into a forward scoop, one top port, closed front, no bottom openings | black |
| Aero Precision A2 Birdcage (aeroa2) | not published; catalog 2.1 (approx) | 2.10 x 0.88 | stepped rear with side wrench flats, 5 slots, closed at 6 o'clock, closed front ring | phosphate |
| BCM A2 Flash Hider (bcma2) | not published; catalog 2.1 (approx) | 2.10 x 0.88 | same A2 geometry as Aero | phosphate |
| Daniel Defense Flash Suppressor Assembly, standard (ddfs) | 1.875 in standard, 2.25 in extended (Daniel Defense) | 1.875 x 0.88 | rear hex, shallow longitudinal flats between slots, 5 elongated slots (bottom closed), scalloped front rim | black |
| Dead Air KeyMo GOV Flash Hider (keymo) | 2.70 in (Dead Air); catalog says 2.2 | 2.70 x 1.00 | rear hex, KeyMo threads (coarse ridges), 3 flat-faced open prongs | black |
| Rugged M2 Brake (m2) | Rugged page gives no length; Silencer Shop says 1.3 in and 1.5 oz; catalog 1.9 (approx, conflicting) | 1.90 x 1.09 | rear hex, Dual-Taper threads (coarse ridges), tapered nose with a ring of round ports alternating with oval recesses | black |
| Rugged R3 Flash Mitigation System (r3) | 1.9 in, 2.9 oz (Rugged); catalog says 2.0 | 1.90 x 1.09 | rear hex, Dual-Taper threads, 3 open prongs | black |
| HUXWRX Flash Hider-QD 556 (huxfh) | 2.3 in, adds 1.7 in to barrel (HUXWRX) | 2.30 x 1.06 | rear hex, stepped HUX QD collar, 3 helical slots, closed front ring | black |
| HUXWRX Muzzle Brake-QD 556 (huxmb) | 2.3 in, adds 1.7 in (HUXWRX); catalog says 2.2 | 2.30 x 1.06 | same QD collar, 4 square ports per side (left/right) | black |
| SilencerCo ASR Flash Hider 5.56 (asr) | 2.46 in, 4.1 oz (AT3 Tactical listing); catalog says 2.1 | 2.40 x 1.04 | rear ASR ratchet ring (coarse teeth), 3 prongs with flat faces | black |
| KAC 5.56 QDC 3-Prong Flash Eliminator (kac) | 2.15 in, 2.3 oz (KAC); catalog says 2.4 | 2.15 x 1.03 (incl. pin) | QDC collar with ring of holes and bottom pin, 3 open prongs | black |

Findings: catalog `spec.length` differs from the published length for SF3P (2.3 vs 2.6), KeyMo GOV (2.2 vs 2.70), R3 (2.0 vs 1.9), HUX MB-QD (2.2 vs 2.3), ASR FH (2.1 vs 2.46) and KAC QDC (2.4 vs 2.15). The mockups use the published lengths. Catalog lengths not changed in this pass.
Approx sub-dimensions (photo-fitted): SOCOM flange OD/length, wrench-flat depth, port sizes, tine gap widths, QD thread ridge pitch, HUX collar steps, ASR ratchet teeth, KAC collar holes.
Compare sheets: previews/v41_rough/muzzles_compare_1..4.png and muzzles_mounted_1..2.png.

## v41 detail pass: muzzle devices (branch muzzles-v41, blender/muzzles_detail_v41.py; wired into assets/muzzles_*.glb & models/muzzles_*.glb)
Built on the approved v41 rough shapes with Chad's Rugged M2 tweak (shortened from 1.9 in to 1.30 in overall length; catalog `spec.length` in `src/template.html` updated to `1.3` to match Silencer Shop's 1.3 in spec). Aero Precision A2 and BCM A2 share `assets/muzzles_a2.glb` (15 meshopt-compressed GLBs covering all 16 catalog muzzle devices). Procedural models remain in `src/models.js` as lazy-load fallbacks. No brand logos or trademark text.

Detail pass additions:
- **All 16 devices:** chamfered rear/front faces and major steps, rear thread socket (0.55 in deep; 0.52 in on compact M2), realistic bore/wall thickness, smooth normals with crisp creases, and app PBR finishes (`dlc`, `nitride`, `phosphate`). Verified zero clipping or peeking under all 9 compatible v40 QD suppressors.
- **SureFire WARCOMP 5.56 / 7.62 & SOCOM 3-Prong:** 6 o'clock SOCOM flange alignment notch, chamfered wrench flats, neutral-timed staggered upper/side comp ports on WARCOMP (no ground blast), dual labyrinth seal grooves on SF3P, bevelled tine tips.
- **BCM Mod 0 / Mod 2 / Mod 4:** rear wrench flats on Mod 0 & Mod 2, circumferential relief grooves on Mod 0 & Mod 2, bevelled side/top windows on Mod 2, forward side scoops + dual top comp ports on Mod 4.
- **Aero A2 & BCM A2 (shared `muzzles_a2`):** 3/4" rear wrench flats, grenade-ring grooves, 5 slots with closed 6 o'clock bottom, front retention ring.
- **Daniel Defense Flash Suppressor:** chamfered rear hex, 5 longitudinal flats between 5 slots (closed bottom), scalloped front rim.
- **Dead Air KeyMo GOV:** chamfered rear hex, 5 ACME QD thread ridges, 3 flat-faced open prongs with longitudinal outer flutes.
- **Rugged M2 Brake (1.30 in) & R3:** chamfered rear hex, Dual-Taper rear/front lock tapers + 4 thread ridges; M2 shortened to 1.30 in with compact ported/scalloped nose (6 round ports alternating with 6 oval scallops); R3 keeps 1.90 in with 3 flat-faced prongs.
- **HUXWRX FH-QD & MB-QD 556:** rear hex, threaded HUX QD collar, 3 helical slots + front groove on FH-QD; 4 side ports per side + 3 top comp ports on MB-QD.
- **SilencerCo ASR FH 556:** 36-tooth rear ratchet ring, 4 ACME external thread ridges, 3 flat-faced open prongs.
- **KAC 5.56 QDC 3-Prong:** QDC collar with 8 locking dimples/holes + bottom index pin, wrench flats behind 3 open prongs.

Triangle counts (raw) & meshopt GLB sizes: warcomp556 3,894 (26.9 KB); warcomp762 3,824 (26.8 KB); sf3p 3,849 (28.6 KB); bcm0 4,753 (35.1 KB); bcm2 3,584 (23.6 KB); bcm4 2,703 (17.9 KB); a2 3,470 (22.9 KB); ddfs 2,748 (20.0 KB); keymo 6,523 (40.5 KB); m2 6,454 (44.8 KB); r3 5,141 (32.5 KB); huxfh 6,466 (42.5 KB); huxmb 6,072 (37.0 KB); asr 5,688 (36.7 KB); kac 2,734 (20.2 KB). Total: 15 GLBs, 456.1 KB.
Final compare sheets: previews/v41_final/muzzles_final_1..4.png, muzzles_mounted_final_1..2.png, and muzzles_suppressor_check.png (not in git).


---

## Wave 1 Catalog Expansion (v42 — Stage 1 Rough Mockups, 2026-12-22)

All MSRPs and dimensions below are verified from official manufacturer pages or live retailer listings (checked 2026-12-22); any photo-fitted or unpublished dimensions are explicitly marked `approx`. No brand logos or trademark text appear on any 3D mesh.

### 1. EOTech EXPS3-0 (optic)
- **MSRP:** $859.00 (EOTech official: `https://www.eotechinc.com/products/eotech-hws-exps3`, HTTP 200)
- **Retailer URLs:** `https://www.sportsmans.com/hunting-gear-supplies/optics-binoculars-scopes-rangefinders/red-dots/eotech-hws-exps3-red-dot-tan/p/1734571` ($815.00, HTTP 200)
- **Dimensions:** 3.8" L × 2.3" W × 2.9" H (96.5 × 58.4 × 73.7 mm), 11.2 oz.
- **Mount / Axis:** Integrated 7mm raised QD lever base, lower-1/3 cowitness (~1.69" optical axis above rail, `approx`). Transverse CR123 battery housing at front, left-side brightness/NV buttons, protective aluminum hood.
- **3D GLB:** `mockups_v42/optics_exps.glb` (shared with EXPS2-0).
- **v44 details (photo est., approx):** Recessed dial wells 0.81 in diameter; scalloped dials 0.75 in; raised slotted centers 0.36 in; tick-dot rings about 0.91 in. Battery deck top about 1.25–1.32 in above the rail. Front side skirt and clamp nut lowered to match the side photo; dial centers and window unchanged.

### 2. EOTech EXPS2-0 (optic)
- **MSRP:** $739.00 (EOTech official: `https://www.eotechinc.com/products/eotech-hws-exps2`, HTTP 200)
- **Retailer URLs:** `https://www.sportsmans.com/hunting-gear-supplies/optics-binoculars-scopes-rangefinders/red-dots/eotech-hws-exps2-1x-red-dot-moa-ring-w-dot/p/1280510` ($699.00, HTTP 200)
- **Dimensions:** 3.8" L × 2.3" W × 2.9" H, 11.2 oz. Identical exterior housing/silhouette to EXPS3-0 (non-NV).
- **3D GLB:** Shares `mockups_v42/optics_exps.glb` with EXPS3-0.

### 3. Aimpoint Micro T-2 (2 MOA, w/ 39mm LRP / Spacer Mount) (optic)
- **MSRP:** $986.00 (standard low mount, Item 200170, Aimpoint.us) / $1,108.00 (w/ LRP + 39mm spacer mount)
- **Retailer URLs:** `https://www.sportsmans.com/hunting-gear-supplies/optics-binoculars-scopes-rangefinders/red-dots/aimpoint-micro-t-2-1x-red-dot-2-moa-dot/p/1937556` ($923.99, HTTP 200); `https://www.bauer-precision.com/aimpoint-micro-t-2-with-lrp-mount/` ($1,108.00, HTTP 200)
- **Dimensions:** Optic body 3.1" L × 1.8" W × 1.9" H (79 × 46 × 48 mm w/ flip covers), 4.6 oz (standard mount). Modeled on 39mm (1.535" lower-1/3) spacer + QD/LRP riser mount (`approx` mount geometry matching `optics_lrp`). Distinctive raised turret-protection ridges (top/right), right-rear 12-position rotary rheostat dial, and flip-up lens covers.
- **3D GLB:** `mockups_v42/optics_t2.glb`.

### 4. Trijicon ACOG TA31 4x32 (w/ TA51 Flattop Mount) (optic)
- **MSRP:** $1,637.00 (Trijicon official: `https://www.trijicon.com/products/details/ta31`, HTTP 200)
- **Dimensions:** 5.8" L × 2.0" W × 2.5" H (height w/ TA51 mount `approx`), 9.9 oz (scope) / 15.1 oz (w/ TA51 mount). Tapered objective bell (~1.60" OD front, `approx`) into central forged prism housing, top fiber-optic light collector tube, rear ocular bell (~1.50" OD, `approx`), top/right capped turrets, TA51 flattop twin-thumbscrew Picatinny mount (~1.535" optical axis, `approx`).
- **3D GLB:** `mockups_v42/optics_acog_ta31.glb`.

### 5. Sig Sauer ROMEO5 (1x20mm, 2 MOA, w/ M1913 Riser) (optic)
- **MSRP:** $139.99 (Sig Sauer official `sigsauer.com/romeo5-1x20-mm.html`, blocked to automated fetch)
- **Retailer URLs:** `https://www.bauer-precision.com/sig-sauer-romeo-5-red-dot-2-moa/` ($149.99, HTTP 200); `https://www.sportsmans.com/hunting-gear-supplies/optics-binoculars-scopes-rangefinders/red-dots/sig-sauer-romeo5-1x-red-dot-2-moa-dot/p/1754613` ($159.99, HTTP 200)
- **Dimensions:** Optic body 2.47" L × 1.50" W × 1.52" H (62.7 × 38.1 × 38.6 mm), 5.1 oz (w/ 1.41" absolute cowitness skeletonized M1913 riser & battery). Top rubberized `+`/`-` buttons, right-side CR2032 battery cap, low-profile recessed turrets, angled skeletonized riser (`approx` riser cutouts).
- **3D GLB:** `mockups_v42/optics_romeo5.glb`.

### 6. B5 Systems Enhanced SOPMOD Stock (stock)
- **MSRP:** $95.99 (verified at Sportsman's Warehouse & PSA; B5 site blocks automated fetch)
- **Retailer URLs:** `https://www.sportsmans.com/shooting-gear-gun-supplies/gun-parts-accessories/gun-parts-magazines/rifle-parts/stocks-recoil-pads/b5-systems-enhanced-sopmod-ar15-stock-black/p/1857713` ($95.99, HTTP 200); `https://www.sportsmans.com/shooting-gear-gun-supplies/gun-parts-accessories/gun-parts-magazines/rifle-parts/stocks-recoil-pads/b5-systems-enhanced-sopmod-ar-15-stock-fde/p/1697733` ($109.99 FDE, HTTP 200)
- **Dimensions:** 7.43" L, 11.80 oz, mil-spec carbine buffer tube. Max width ~2.25" across twin angled battery storage tubes (`approx`), height ~5.15" at vertical rubber buttpad (`approx`), anti-rotation QD socket, recessed adjustment latch, bottom sling slot.
- **3D GLB:** `mockups_v42/stocks_b5_sopmod.glb` (carbine stock frame: front at `x = -2.55`, tube axis `y = 0`, top `y = +0.714`).

### 7. B5 Systems Bravo Stock (stock)
- **MSRP:** $58.00–$61.99 (Freedom Trading $58.00; Sportsman's Warehouse $61.99)
- **Retailer URLs:** `https://freedomtrading.com/b5-systems-bravo-stock-black/` ($58.00, HTTP 200); `https://www.sportsmans.com/shooting-gear-gun-supplies/gun-parts-accessories/gun-parts-magazines/rifle-parts/stocks-recoil-pads/b5-systems-bravo-ar-15-stock-black/p/1697730` ($61.99, HTTP 200)
- **Dimensions:** 7.20" L, 9.3 oz, mil-spec carbine buffer tube. Slimmer SOPMOD-slope cheek weld (~1.85" max width, `approx`), angled cushioned buttpad (~5.05" tall, `approx`), anti-rotation QD socket, recessed adjustment latch, bottom sling slot.
- **3D GLB:** `mockups_v42/stocks_b5_bravo.glb` (carbine stock frame: front at `x = -2.55`, tube axis `y = 0`, top `y = +0.714`).

### 8. B5 Systems Type 23 P-Grip (grip)
- **MSRP:** $20.00 (retail ~$19.00)
- **Retailer URLs:** `https://www.bauer-precision.com/b5-systems-p-grip-type-23-black/` ($19.00, HTTP 200); `https://www.sportsmans.com/shooting-gear-gun-supplies/gun-parts-accessories/gun-parts-magazines/rifle-parts/rifle-grips/b5-systems-p-grip-23-rifle-grip-multicam-black/p/1890652` ($29.00 MultiCam Black, HTTP 200)
- **Dimensions:** 13° steep vertical grip angle, extended beavertail tang, ~4.0" height (`approx`), ~1.15" body width (`approx`; top narrowed <= 1.0" and front `x <= 0.40` to seat cleanly inside the lower behind trigger guard ears), ~2.3 oz (`approx`).
- **3D GLB:** `mockups_v42/grips_b5_p23.glb` (grip mount frame: level top pad at `y = 0`).

### 9. SB Tactical SBA3 Pistol Stabilizing Brace (stock slot / brace)
- **MSRP:** $124.99 (SB Tactical official: `https://www.sb-tactical.com/product/sba3/`, HTTP 200)
- **Retailer URLs:** `https://www.sportsmans.com/shooting-gear-gun-supplies/gun-parts-accessories/gun-parts-magazines/rifle-parts/stocks-recoil-pads/sb-tactical-sba3-5-position-mil-spec-carbine-extension-pistol-brace/p/p327065` ($99.99, HTTP 200)
- **Dimensions:** ~6.75" L, ~2.0" max width, ~6.75–7.0 oz, 5-position mil-spec carbine buffer tube sleeve, split rubberized flexible arm cuff (~4.75" tall, `approx`) with twin lower flaps and nylon Velcro retention strap, front adjustment lever, ambidextrous QD socket.
- **Compatibility (Stage 2):** Uses `brace: true` in the `stock` slot. Suppresses SBR NFA warning on `< 16"` barrels (pistol build info note instead; warn if paired with a vertical foregrip on a pistol).
- **3D GLB:** `mockups_v42/stocks_sba3.glb` (carbine stock frame: front at `x = -2.55`, tube axis `y = 0`, top `y = +0.714`).

### 10. LaRue Tactical MBT-2S Trigger (Curved Bow) (trigger)
- **MSRP:** $139.99 (LaRue official: `https://larue.com/mbt-2-stage-ar-triggers-mc7h/`, HTTP 200)
- **Retailer URLs:** `https://larue.com/mbt-2-stage-ar-triggers-mc7h/` ($139.99, HTTP 200)
- **Dimensions:** CNC-machined solid S7 tool steel, 2-stage 4.5 lb pull (2.5 lb + 2.0 lb), mil-spec .154" pins (0.899" center-to-center: trigger pin `(-0.54, -0.20)`, hammer pin `(+0.30, +0.12)` in `F.trig` frame). Distinctive wider flat-faced curved trigger shoe (~0.33" wide, `approx`), notched/skeletonized S7 hammer + disconnector + springs.
- **3D GLB:** `mockups_v42/fcg_mbt2s.glb` (`blender/fcg.py` frame).

### 11. Criterion CORE 16" Mid-Length Barrel (.223 Wylde) (barrel)
- **MSRP:** $329.99 (Criterion official: `https://criterionbarrels.com/products/ar-platform/ar-15/ar-15-core-series-mid-length-gas/`, HTTP 200)
- **Retailer URLs:** `https://sotarms.com/product/criterion-core-16-223-wylde-chrome-lined-mid-length-ar-15-barrel/` ($313.49, HTTP 200)
- **Specs:** 16.0" length, .223 Wylde (5.56 / .223), 1:8 twist, chrome-lined 4150 CMV, mid-length gas, **.625" gas journal** (compatible with existing `bcm-gb-625`, `aero-agb-625`, `sa-agb-625`), 1/2x28 muzzle threads, 1.70 lb (27.2 oz). Continuous tapered CORE contour (heavier over chamber, tapering smoothly to .625" at gas block).
- **3D Note:** Barrels are rendered procedurally in `src/models.js`; no GLB needed (Stage 2 adds a `coreBody` tapered profile function).

### 12. Otter Creek Labs Polonium K (suppressor)
- **MSRP:** $540.00 (retail $522.00–$539.00; Silencer Central lists $540.00 MSRP / $522.00; OCL site blocks automated fetch)
- **Retailer URLs:** `https://www.silencershop.com/otter-creek-labs-polonium-k.html` (HTTP 200); `https://www.capitolarmory.com/otter-creek-labs-polonium-k-556-suppressor.html` ($539.00, HTTP 200)
- **Dimensions:** 4.8" L (body w/o mount; ~5.15" w/ included 1/2x28 direct-thread HUB mount, `approx`), 1.625" OD, 11.5 oz (w/o mount), 5.56 / 6mm bore, CNC-welded tubeless H900 17-4 stainless steel, 1.375x24 HUB rear mount (ships w/ 1/2x28 direct-thread adapter). Stepped rear taper into welded baffle rings and distinctive recessed stepped front end cap.
- **3D GLB:** `mockups_v42/cans_polonium_k.glb` (`blender/cans.py` frame: `x = 0` rear face, `x = 4.80` front face, `y = 0` bore axis).


## Wave 2 Catalog Expansion (v43 — data only, 2026-12-23, branch `wave2-parts-v43`)

15 parts. 3D GLBs are not in the repo yet; each part is mapped to its agreed GLB name and is not drawn until that file exists (no stand-in shape from another product).

| Part id | Exact variant / SKU | MSRP | GLB key |
|---|---|---|---|
| eotech-g33 | G33.STS, black, 3x with QD switch-to-side mount + 7mm riser | $679.00 (EOTech) | optics_g33 |
| eotech-g45 | G45.STS, black, 5x with QD switch-to-side mount + 7mm riser | $755.00 (EOTech) | optics_g45 |
| pa-slx-1x-microprism | PA-SLX-1XMP-CYCLOPS / MPN 710034, red ACSS Cyclops Gen II, black | $299.99 (Primary Arms Optics) | optics_slx1x |
| pa-slx-3x-microprism | PA-SLX-3XMP-RAPTOR-5YP / MPN 710036, red ACSS Raptor 5.56/.308 Yard, black | $399.99 (Primary Arms Optics) | optics_slx3x |
| holosun-aems | AEMS-211301, red 2 MOA dot + 65 MOA circle, lower-1/3 mount. Original AEMS no longer listed by Holosun | approx $470.58 (last Holosun MSRP, archived) | optics_aems |
| sig-romeo4t-pro | SOR44101, black, quad reticle | $569.99 (Sig current regular price; older sell sheet $719.99) | optics_romeo4t |
| trijicon-credo-16 | CR624-C-2900015, SFP red BDC segmented circle .223/55gr, 30mm tube, no mount | $1,338.00 (Trijicon retail) | optics_credo16 |
| nightforce-nx8 | C654, NX8 1-8x24 F1, FC-DMx, capped, black, 30mm tube, no mount | approx $2,000 (dealer listings; Nightforce publishes no MSRP) | optics_nx8 |
| nightforce-atacr-18 | C653, ATACR 1-8x24 F1, FC-DMx, black, 34mm tube, no mount | approx $2,800 (dealer listings) | optics_atacr18 |
| cloud-rein3 | REIN 3.0-DF-S-650 BLK, black complete kit with M-LOK mount and switch. Cloud now lists it as "Cloud Defensive REIN" | $369.99 (Cloud Defensive) | lights_rein3 |
| modlite-plhv2 | PLHV2-650-WML-BLK, black complete package, no mount. Discontinued by Modlite (replaced by PLHv3) | approx $309 (dealer list price) | lights_plhv2 |
| sf-m340dft-pro | M340DFT-BK-PRO, black, Picatinny + M-LOK mount included | $419.00 (SureFire) | lights_m340dft |
| holosun-iris3 | IRIS-GR3 (green version of IRIS-3) | $1,058.81 (Holosun) | lasers_iris3 |
| duramag-30 | 3023001178CPD, black aluminum, orange follower | $20.10 (DuraMag) | mags_duramag |
| okay-surefeed-30 | OK483-BLK-P, black aluminum | approx $18.95 (dealer listings) | mags_surefeed |

Dimensions used (maker or dealer listing): G33 4" x 2.2" x 3.3", 10.6 oz with STS; G45 3.9" x 2.3" x 3.3", 12.8 oz with STS; SLx 1x 2.48" long; SLx 3x 2.95" long; Credo 10.9" long, 18.9 oz; NX8 8.7" long; ATACR 10.1" long; REIN 3.0 6.17" long, 1.3" bezel; PLHv2 5.5" with clicky tailcap, 1-3/16" head; M340DFT-PRO 4.8" long, 1.258" bezel; IRIS-GR3 3.2" x 1.97" x 1.34", 6.4 oz.

v46 front barrels (approx; EOTech does not publish front barrel outer diameters): measured from EOTech side-view product photos, scaled against published overall dimensions. Both barrels remain concentric with the existing optical axis.
- G33: front barrel outer diameter approx 1.27 in (32.3 mm), top approx 2.360 in above the rail with the 7 mm riser. Source: https://www.eotechinc.com/cdn/shop/files/EOTECH-G33-Black-1.webp?v=1763407779
- G45: front barrel outer diameter approx 1.55 in (39.4 mm), top approx 2.500 in above the rail with the 7 mm riser. Front opening, glass, rubber transition, and cradle fitted to the larger barrel. Source: https://www.eotechinc.com/cdn/shop/files/EOTECH-G45-Black-1.webp?v=1763404016 and https://cdn.shopify.com/s/files/1/0698/3044/3191/files/EOTECH-G45-Black-3.webp?v=1763404016

### Magnifier slot and compatibility rules
- New optional slot `magnifier` (Upper section, right after Optic) holding the G33 and G45.
- Warn "Magnifier without an optic" when no optic is picked. Source: EOTech G-Series quick reference — the magnifier mounts directly behind an EOTech HWS; EOTech lists G33/G45 as compatible with all HWS models.
- Warn "Magnifier behind an LPVO" when the optic is an LPVO. Source: magnifiers are used behind non-magnified sights; an LPVO is the alternative variable-magnification setup (RECOIL, LPVO vs red dot + magnifier).
- Warn "Magnifier behind a magnified prism" when the optic is a prism with magnification above 1x (SLx 3x, Spitfire 3x, ACOG 4x). The SLx 1x MicroPrism (1x) does not trigger it.
- Warn "Magnifier and rear sight share rail space" when a rear BUIS or front+rear set is picked, except 45° offset sights. Source: EOTech mounts the magnifier on the top rail directly behind the sight; the rear BUIS also mounts at the rear of the upper's top rail (build guide).
- Scope tubes: Credo 1-6x24 = 30mm (Trijicon), NX8 1-8x24 = 30mm (Nightforce), ATACR 1-8x24 = 34mm (Nightforce). Existing ring-size rule flags a mismatch; "Optic needs a mount" names the tube size.
- Lights: REIN 3.0 kit includes an inline M-LOK mount (Cloud / AT3 listing) and uses the Scout-style mount interface, so `mountIncl:'mlok'`, `body:'scout'`, `tail:'cloud'`, switch included. New info note if a separate light mount is also picked. PLHv2 uses a Scout-style body, Modlite tail, mount sold separately (`mountIncl:'none'`). M340DFT-PRO is a Scout Light Pro body with Picatinny + M-LOK cleats included (`mountIncl:'both'`), SureFire tail.
- IRIS-GR3 clamps to Picatinny (`mount:'pic'`), same as the other lasers.
- Mags: DuraMag and SureFeed are AR-15 / 5.56 magazines (`platform:'ar15'`); the existing platform-mismatch rule flags them on an AR-10 lower.

### Wave 2 link audit (2026-12-23, about 7:45 AM CT)
Every offer for the 15 Wave 2 parts was opened and checked against the SKU/MPN above.
- Nightforce NX8: all 6 offers are C654 (capped). Primary Arms, AR15Discounts, Mile High and Sportsman's Warehouse each list MPN/SKU C654 and describe capped turrets, so the $2,000 pages are C654, not the exposed-dial version. Charlie's Custom Clones prints "Nightforce MSRP: $1,876.00" for C654; the catalog keeps approx $2,000 (dealer list price).
- SureFire M340DFT-PRO: the Primary Arms URL says "m340df ... 550-lumens", but the page is SKU/MPN M340DFT-BK-PRO, "M340DF Pro", 650 lumens. Kept.
- EOTech G45: the AR15Discounts page is G45.STS (MPN G45.STS). $549 is its price (page MSRP $715). Kept.
- holosun-aems: removed the AR15Discounts link. Its URL slug says aems-211301, but the page title, H1 and MPN are AEMS-PRO-X2-RD (Holosun AEMS Pro). Added Heart of Texas Armory (SKU 211301, lower-1/3 mount, in stock at $399.99) and Grit Outdoors (AEMS-211301, lower-1/3 mount, discontinued/sold out, $350.99). Now 7 links, 1 in stock.
- modlite-plhv2: added Sportsman's Warehouse (MPN PLHV2-650-WML-BLK, complete package, out of stock, $249.97). Now 3 links. Checked and not added: Blackstone Shooting ("No Tailcap" version), BattleHawk Armory (right SKU, but the page has no machine-readable price), Modlite.com (product page now redirects to the home page), RifleGear (403), Brownells (no-tailcap/no-charger version), Endeavour Tactical (UK, tax included), Alexander Ammo (handheld version).
- Pre-existing live error, holosun-le321-gr: removed the AT3 Tactical IRIS 3 link and the Sportsman's Outdoor Superstore AEMS EVO Dual link. The AT3 page offers both IRIS-RD3 (red) and IRIS-GR3 (green), and the checker reads the red default (harvested MPN IRIS-RD3), so it was not added to holosun-iris3. Best price is now $824.99 at Bauer Precision (in stock). The bad 2026-12-22 history point ($699.99) was dropped and the low reset to $824.99.
- Multi-variant pages where the checker reads the default/first offer: EOTech G33/G45 pages default to Black / STS; Atomic Defense PLHv2 defaults to Black / Complete Package ($309); Rooftop Defense G33/G45 list tan first, but tan and black are the same price.

## Sight height and riser information (2026-12-30)
Display-only data in SIGHT_INFO; 3D models and magnifier placement are unchanged. Heights are from the top of the rail to the center of the sight.

| Part | Displayed sight height | Status | Source |
|---|---|---|---|
| aimpoint-pro-lrp | 1.535 in (39 mm) | Verified from Aimpoint's spacer and PRO specifications | https://aimpoint.us/aimpoint-ar15-spacer-fits-qrp2-tnp-lrp/ ; https://www.aimpoint.com/products/pro-patrol-rifle-optic-2-moa-red-dot-reflex-sight-with-standard-spacer-and-qrp2-mount/ |
| aimpoint-pro-fast | 2.26 in | Verified | https://unitytactical.com/product/fast-pro-mount/ |
| holosun-510c | 1.41 in | Verified | https://www.holosun.com/products/hs510c |
| holosun-he510c-gr | 1.41 in | Verified | https://www.holosun.com/products/he510c-gr |
| holosun-510c-spacer, with either 510C | Adds 0.25 in; 1.66 in total | Approx | https://www.holosun.com/products/510c-spacer (lower 1/3 co-witness; no exact added height published) |
| eotech-exps2-0, eotech-exps3-0 | 1.725 in | Sourced from Arisaka Defense, a mount maker; EOTech itself does not publish a numerical centerline on its product pages | https://arisakadefense.com/eotech-exps-mount-mk2/ ; https://www.eotechinc.com/products/eotech-hws-exps2 ; https://www.eotechinc.com/products/eotech-hws-exps3 |
| aimpoint-t2 | 1.535 in (39 mm) | Verified | https://www.aimpoint.com/products/micro-t-2-2-moa-red-dot-reflex-sight-with-39-mm-spacer-and-lrp-mount/ |
| sig-romeo5 | 1.41 in | Verified from SIG's product page | https://sigsauer.com/romeo5-1x20-mm.html |
| pa-slx-1x-microprism | 1.1–2.075 in range; eight included setups: 1.1, 1.41, 1.535 (cantilever), 1.64, 1.535 (straight), 1.845, 1.97, 2.075 in | Verified | Primary Arms manual: https://www.opticsplanet.com/i/pdf/opplanet-primary-arms-slx-1x-micro-prism-scope-manual-pdf.pdf ; https://www.primaryarms.com/primary-arms-slx-1x-microprism-with-red-illuminated-acss-cyclops-gen-2-reticle |
| holosun-aems | 1.63 in | Verified from indexed Holosun manual text; the original PDF URL now redirects to Holosun's home page | https://holosun.com/uploads/20210830/0d535ac15dbf7e6686efcbc5d095762b.pdf ; https://www.bhphotovideo.com/c/product/1771940-REG/holosun_aems_211301_aems_advanced_enclosed_micro.html |
| sig-romeo4t-pro | 1.41 in; included riser gives 1.63 in | Verified | https://www.sigsauer.com/media/sigsauer/resources/OPERATORS_MANUAL_ROMEO4XT-PRO_7403547-01_REV02_WEB_FILE.pdf |

- SLx 1x ships at 1.41 in; the existing 3D view shows 1.535 in. Both are included mounting options. The eight setups give seven distinct heights because two setups are 1.535 in.
- G33.STS and G45.STS include a 7 mm riser. EOTech says HWS models with side buttons or quick-detach levers require it: https://cdn.shopify.com/s/files/1/0698/3044/3191/files/EOTECH_G-Series_Magnifier_Manual_R5FA.pdf?v=1754447761 . With the riser, the model uses the EXPS height of 1.725 in. Without it, 1.725 − 7/25.4 = 1.449 in (approx). This riser-off height is our own calculation, not a published figure. The site rounds height differences to two decimals and describes them as approximate; published sight heights are shown as published.
- Unity FAST FTC OMNI: 2.26 in optical centerline; Unity lists compatibility with EOTech G33 and G45. https://unitytactical.com/product/fast-ftc-omni/
- LPVOs and magnified prisms are left without the new display.
