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
| bcm-lower | Forged mil-spec silhouette, separate pinned trigger guard | Photo est. Forged lowers follow the same TDP outline, so the differences are only markings. |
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
