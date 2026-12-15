"""v29 LPVO mockup parameters (inches). x is measured from the EYEPIECE end of the scope (the app frame is x - L1/2).
Published (Vortex manuals / product pages): L1 overall, L6 eyepiece length, L4 mounting length, L2/L3 front/rear tube, tube dia, H1/H2.
Everything marked approx was read off the maker's small side drawings (manual p.2-3, 41-62 px/in, taken from ~15 deg above) by fitting a
rendered silhouette to them (previews/v29). Turret depths and cap standoffs are NOT published."""
LP = {  # same table as optics.py
  'se16':  dict(L1=10.5, L2=2.9, L3=2.1, L4=6.6, L6=3.9, H1=1.2, H2=1.7, tube=30),
  'se18':  dict(L1=10.0, L2=2.9, L3=1.9, L4=6.4, L6=3.5, H1=1.2, H2=1.7, tube=30),
  'venom': dict(L1=10.3, L2=2.8, L3=2.3, L4=6.7, L6=3.5, H1=1.2, H2=1.8, tube=30),
  'pst':   dict(L1=10.83, L2=3.0, L3=2.19, L4=6.85, L6=3.44, H1=1.29, H2=1.81, tube=30),
  'razor': dict(L1=10.1, L2=2.0, L3=2.5, L4=6.3, L6=3.4, H1=1.3, H2=1.8, tube=34),
}
# per scope shape (approx unless noted). eye_r = eyepiece radius (H2/2, published). mag = (x0, x1) magnification ring band.
# hub = rounded saddle block (hx half length along the scope, y0/y1 bottom/top about the axis, hz half width, bev corner radius)
# el/wd/il = elevation / windage / illumination turret: r cap radius, top (elevation) or z (side) outer face distance from the axis, band = knurled rim height
SH = {
 'razor': dict(xc_img=6.8, eye_r=0.90, mag=(2.3, 3.35), endring=0.42, tube_r=0.665,
               hub=dict(hx=0.76, y0=-0.88, y1=0.92, hz=0.95, bev=0.34),
               el=dict(r=0.76, top=1.37, band=0.42, neck=0.64), wd=dict(r=0.83, z=1.37, band=0.36, neck=0.68), il=dict(r=0.76, z=1.28, band=0.34, neck=0.64, slot=True),
               lever=None, lever_x=None),
 'venom': dict(xc_img=6.7, eye_r=0.90, mag=(2.25, 3.4), endring=0.42, tube_r=0.59,
               hub=dict(hx=0.72, y0=-0.82, y1=0.86, hz=0.90, bev=0.30),
               el=dict(r=0.76, top=1.40, band=0.38, neck=0.60), wd=dict(r=0.79, z=1.30, band=0.34, neck=0.64), il=dict(r=0.74, z=1.22, band=0.32, neck=0.62, slot=True),
               lever=None, lever_x=None),
 'se16':  dict(xc_img=6.7, eye_r=0.85, mag=(2.65, 3.5), endring=0.36, tube_r=0.59,
               hub=dict(hx=0.58, y0=-0.74, y1=0.76, hz=0.82, bev=0.28),
               el=dict(r=0.56, top=1.17, band=0.30, neck=0.48), wd=dict(r=0.64, z=1.08, band=0.30, neck=0.54), il=dict(r=0.62, z=1.02, band=0.30, neck=0.52, slot=True),
               lever='pin', lever_x=3.455),
 'pst':   dict(xc_img=6.4, eye_r=0.905, mag=(2.3, 3.44), endring=0.42, tube_r=0.59, bell=(0.5, 0.645),
               hub=dict(hx=0.66, y0=-0.78, y1=0.82, hz=0.86, bev=0.30),
               el=dict(r=0.70, top=1.30, band=0.38, neck=0.58), wd=dict(r=0.77, z=1.25, band=0.34, neck=0.62), il=dict(r=0.72, z=1.18, band=0.32, neck=0.60, slot=True),
               lever=None, lever_x=None),
}
# v30 detail pass: knurl tooth counts per turret (el, wd, il), plain round recess on the cap faces that show one in the maker photos, ring tooth counts.
# SE 1-8 (se18) = SE 1-6 casting with its own published lengths; xc_img (saddle centre) and the ring position are approx (read off the 1-8 manual drawing).
SH['se18'] = dict(SH['se16'], xc_img=6.15, mag=(2.45, 3.33), lever_x=3.29)
for _k, _v in dict(razor=dict(kn=(40, 38, 36), mag_n=44, end_n=60, inset=()), venom=dict(kn=(56, 52, 48), inset=('el', 'wd')),
                   pst=dict(kn=(50, 44, 40), inset=('el', 'wd')), se16=dict(kn=(30, 28, 28), inset=('wd',)), se18=dict(kn=(30, 28, 28), inset=('wd',))).items():
    SH[_k].update(_v)
