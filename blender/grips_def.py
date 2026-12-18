"""v27 foregrip mockup specs. pts = side outline in photo pixels (original image px, traced by eye on a 50 px grid), polygon order arbitrary but closed.
L, H, W = published (or approx, marked) length, height, width in inches. front = which side of the photo the muzzle is on."""
D = '/workspace/bmg-scratch/v21/ref/'
def disp(pts, s=1.465, oy=300): return [(round(x * s), round(oy + y * s)) for x, y in pts]
GR = {
 # Magpul M-LOK AFG: L 3.93 x H 1.72 x W 1.04 in (dealer listing, Black Rifle Depot; ISS ~3.9 x ~1.8). Outline from Magpul on-hand photo (05) in 1:1 side view; width taper approx.
 'afg': dict(photo=D + 's_afg_mag598-blk_magpul_m-lok_afg_angled_fore_grip_05.1.jpg', front='left', L=3.93, H=1.72, W=1.04, taper=-0.07, bev=0.06,
   pts=disp([(108, 190), (682, 190), (680, 240), (668, 300), (666, 327), (624, 327), (613, 290), (600, 285), (560, 271), (480, 262), (400, 266), (330, 280), (260, 312), (200, 345),
             (155, 372), (143, 400), (132, 432), (128, 440), (100, 440), (92, 420), (82, 380), (80, 335), (88, 290), (100, 240)]),
   views={'q1': (-40, 35), 'q2': (-40, -35)},
   refs=[D + 's_afg_mag598-blk_magpul_m-lok_afg_angled_fore_grip_02.1.jpg', D + 's_afg_mag598-blk_magpul_m-lok_afg_angled_fore_grip_03.1.jpg']),

 # Magpul M-LOK MVG: length (height) 3.0 in published (magpul.com); face width from the product photo (ratio 0.517, so ~1.55 in, approx); depth 1.1 approx (no published value). Auto-traced from photo 02 (grey background), top screw bumps clipped (MVG 14 px).
 'mvg': dict(photo=D + 's_mvg_mag597-blk_magpul_m-lok_mvg_vertical_grip_02.1.jpg', front='left', L=1.55, H=3.0, W=1.1, taper=0.0, bev=0.14, note=' (W approx)',
   pts=[(405,235),(396,244),(397,264),(427,326),(433,377),(429,449),(417,500),(404,536),(399,584),(403,588),(403,596),(399,600),(402,610),(399,629),(403,632),(403,641),(399,645),(403,655),(400,665),(403,676),(400,687),(403,698),(400,709),(403,720),(400,731),(403,742),(400,753),(400,783),(403,786),(400,798),(403,808),(400,820),(403,830),(400,841),(403,852),(400,863),(403,874),(400,939),(408,994),(419,1001),(568,1006),(778,999),(789,989),(796,939),(796,905),(793,903),(796,892),(796,818),(793,815),(796,773),(793,763),(797,759),(794,749),(797,738),(794,727),(797,716),(794,705),(797,694),(794,684),(797,672),(794,662),(797,651),(794,610),(798,607),(798,600),(794,596),(794,588),(798,584),(793,539),(778,496),(767,447),(764,374),(775,314),(802,264),(801,243),(787,236),(762,234),(760,234),(734,234),(730,234),(672,234),(669,234),(643,234),(641,234),(558,234),(556,234),(532,234),(528,234),(469,234),(464,234),(439,234),(435,234)], views={'q1': (-40, 25), 'q2': (-130, 25)}, refs=[D + 's_mvg_mag597-blk_magpul_m-lok_mvg_vertical_grip_03.1.jpg', D + 'big_mag597-mcb_magpul_m-lok_mvg_vertical_grip_01.1_1.jpg']),
 # BCM Vertical Grip Mod 3: no published size. H 2.2 in is the app's current approx; face width from the BCM photo ratio (0.72 incl. screws), depth 0.95 approx.
 'vg3': dict(photo='/workspace/bmg-scratch/v27/ref/BCM-VG-MCMR-MOD-3-BLK-2__93729.1571685622.jpg', front='left', L=1.45, H=2.2, W=0.95, taper=0.0, bev=0.12, note=' (all approx)',
   pts=[(482,190),(477,198),(478,216),(485,233),(510,265),(512,280),(509,286),(512,288),(516,326),(512,686),(518,689),(516,718),(552,724),(782,727),(831,721),(839,710),(838,686),(844,683),(831,351),(847,301),(882,268),(889,256),(893,241),(892,223),(882,216),(843,217),(806,211),(806,190),(784,190),(779,190),(753,190),(749,190),(725,190),(722,193),(717,196),(717,190),(654,190),   # v38: drop the traced dip between the two top screws so the top is flat
   (639,190),(640,190),(630,190),(628,190),(602,190),(597,190),(590,190),(586,190),(586,190),(567,190),(565,190),(534,191),(497,190)], views={'q1': (-40, 25), 'q2': (-130, 25)}, refs=['/workspace/bmg-scratch/v27/ref/BCM-VG-MCMR-MOD-3-BLK-4__26420.1571685623.jpg', '/workspace/bmg-scratch/v27/ref/BCM-VG-MCMR-MOD-3-BLK-5__24586.1571685623.jpg']),
 # BCM KAG: no published size; 2.3 L x ~1.7 H approx (v22b); photo is slightly elevated, contour includes some floor shadow. W 0.95 approx.
 'kag': dict(photo='/workspace/bmg-scratch/v27/ref/BCM-KAG-MCMR-BLK-2__96038.1571675237.jpg', front='right', L=2.3, H=1.69, W=0.95, taper=-0.05, bev=0.06, note=' (all approx)',
   pts=[(258,192),(253,206),(257,227),(273,245),(286,248),(288,269),(297,284),(307,292),(343,309),(469,340),(556,373),(636,409),(660,425),(702,462),(707,473),(707,487),(698,507),(698,519),(693,524),(688,550),(682,556),(682,566),(664,587),(657,612),(659,631),(666,646),(665,663),(670,672),(699,697),(738,712),(776,711),(820,700),(863,681),(885,664),(908,631),(937,601),(950,568),(954,535),(950,490),(953,488),(955,305),(966,285),(987,263),(995,242),(1017,229),(1020,200),(1015,193),(868,190),(863,181),(862,155),(795,148),(748,154),(745,157),(745,179),(739,183),(738,189),(649,189),(643,153),(551,151),(527,155),(527,180),(520,184),(519,190)], views={'q1': (40, 35), 'q2': (40, -35)}, refs=[]),
 # Magpul M-LOK hand stop: no true side view found; outline hand-drawn in inches (muzzle right) from the kit photos, 1.45 L x 1.27 H approx (v22b), W 0.9 approx. Base ~1.45 long, forward hook curling rearward.
 'hs': dict(photo=D + 's_hs_mag608-blk_magpul_m-lok_hand_stop_kit_02.jpg', inches=True, front='right', L=1.65, H=1.27, W=0.9, taper=-0.05, bev=0.05, note=' (hand-drawn, approx)',
   pts=[(-0.2,0),(1.45,0),(1.45,-0.88),(1.43,-1.02),(1.37,-1.14),(1.27,-1.23),(1.14,-1.27),(1.02,-1.26),(0.93,-1.20),(0.89,-1.10),(0.92,-0.98),(0.95,-0.86),(0.94,-0.72),(0.89,-0.58),(0.80,-0.46),(0.68,-0.36),(0.54,-0.29),(0.38,-0.25),(-0.2,-0.25)],   # v38: smoother curve, thicker tail (approx)
   views={'q1': (40, 35), 'q2': (40, -35)}, refs=[D + 's_hs_mag608-blk_magpul_m-lok_hand_stop_kit_02.jpg', D + 's_hs_mag608-blk_magpul_m-lok_hand_stop_kit_03.jpg']),
}

def outline(g):
    """Approved v27 side outline of a grip spec -> polygon in inches (x +muzzle, centred; y 0 = top/rail contact, grip hangs to -y)."""
    pts = g['pts']
    if g.get('inches'):
        cx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2; return [(x - cx, y) for x, y in pts]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sx = g['L'] / (x1 - x0); sy = g['H'] / (y1 - y0)
    out = []
    for p in pts:
        x = (p[0] - x0) * sx - g['L'] / 2
        out.append((-x if g['front'] == 'left' else x, -(p[1] - y0) * sy))
    return out[::-1] if g['front'] == 'left' else out
