#!/usr/bin/env python3
"""Reproduce Figures 2, 4 and 5 from the linked inventory.

Inputs : ../data/plants.csv, ../data/capacity_match.csv, ../data/registry_missing.csv
Outputs: ../figures/Figure_2.png  registry audit
         ../figures/Figure_4.png  co-location structure
         ../figures/Figure_5.png  capacity and correlated exposure
Usage  : cd code && python3 make_figs2.py
"""
import csv, io, math
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

GREEN, ORANGE, AMBER, GREY = '#1D9E75', '#D85A30', '#EF9F27', '#B0B0B0'
INDIGO, BAND = '#4B3F９E'.replace('９','9'), '#F7E0B5'
R_EARTH_KM = 6371.0088
SHARJAH_EMIRATE_TOTAL = 637000.0   # SEWA emirate aggregate; plant level unpublished

def load(p): return list(csv.DictReader(io.open(p, encoding='utf-8')))
def hav(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R_EARTH_KM * math.asin(math.sqrt(h))

plants = load('../data/plants.csv')
cap    = {r['fgic_name']: r for r in load('../data/capacity_match.csv')}
miss   = load('../data/registry_missing.csv')
val    = lambda r: float(r['capacity_m3d']) if r['capacity_m3d'] else 0.0

# ---------------- Figure 2 : registry audit -------------------------------
matched, absent = {}, {}
n_matched = n_oos = 0
for r in cap.values():
    if r['status'].startswith('operating'):
        matched[r['emirate']] = matched.get(r['emirate'], 0.0) + val(r); n_matched += 1
    elif 'duplicate' not in r['status']:
        n_oos += 1          # withdrawn from service; the duplicate record is not a facility
for r in miss:
    absent[r['emirate']] = absent.get(r['emirate'], 0.0) + val(r)
unpub = {'Sharjah': SHARJAH_EMIRATE_TOTAL - absent.get('Sharjah', 0.0)}

ems = sorted(set(matched) | set(absent), key=lambda e: -(matched.get(e,0)+absent.get(e,0)+unpub.get(e,0)))
lab = ['Fujairah\n(Gulf of Oman)' if e == 'Fujairah' else e for e in ems]
y = np.arange(len(ems))
m = np.array([matched.get(e,0) for e in ems])/1e6
a = np.array([absent.get(e,0)  for e in ems])/1e6
u = np.array([unpub.get(e,0)   for e in ems])/1e6

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
ax[0].barh(y, m, color=GREEN,  height=.58, label='In registry, capacity matched')
ax[0].barh(y, a, left=m, color=ORANGE, height=.58, label='Operating, absent from registry')
ax[0].barh(y, u, left=m+a, color=GREY, height=.58, label='Emirate total only, plant level unpublished')
ax[0].set_yticks(y); ax[0].set_yticklabels(lab, fontsize=9); ax[0].invert_yaxis()
ax[0].set_xlabel('Capacity (million m$^3$/day)')
ax[0].set_title('(a) Where UAE capacity is accounted for', fontsize=11)
ax[0].legend(fontsize=8, loc='lower right', frameon=False)
ax[0].grid(axis='x', alpha=.3); ax[0].set_axisbelow(True)

tot_a = sum(absent.values())
bars = [(f'Matched and\noperating', sum(matched.values()), n_matched, GREEN),
        ('Operating but\nabsent from\nregistry', tot_a, len(miss), ORANGE),
        ('Listed in registry\nbut out of service', 0.0, n_oos, GREY)]
for i, (t, v, n, c) in enumerate(bars):
    ax[1].bar(i, v/1e6, color=c, width=.55)
    ax[1].text(i, v/1e6 + .18, f'{n} facilities\n{v/1e6:.2f} Mm$^3$/d',
               ha='center', fontsize=9, color='#555')
ax[1].set_xticks(range(3)); ax[1].set_xticklabels([b[0] for b in bars], fontsize=9)
ax[1].set_ylabel('Capacity (million m$^3$/day)'); ax[1].set_ylim(0, 7.6)
ax[1].set_title('(b) Public registry audit against operator filings', fontsize=11)
ax[1].annotate(f"Missing capacity is {100*tot_a/sum(matched.values()):.0f}%\nof the registry's own total",
               xy=(1.3, 1.6), xytext=(1.15, 4.9), fontsize=9, color=ORANGE, ha='center',
               arrowprops=dict(arrowstyle='->', color=ORANGE, lw=1.1))
ax[1].grid(axis='y', alpha=.3); ax[1].set_axisbelow(True)
fig.tight_layout(); fig.savefig('../figures/Figure_2.png', dpi=150); plt.close(fig)

# ---------------- Gulf-facing scope for clustering ------------------------
oman = {k for k, v in cap.items() if 'Gulf of Oman' in v['status']}
recs = [{'n': p['name'], 'pt': (float(p['lat']), float(p['lon'])),
         'cap': val(cap[p['name']]) if p['name'] in cap else 0.0}
        for p in plants if p['name'] not in oman]
pts  = [r['pt'] for r in recs]; caps = [r['cap'] for r in recs]
total = sum(caps)

def clusters(radius):
    n = len(pts); par = list(range(n))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in range(i+1, n):
            if hav(pts[i], pts[j]) <= radius:
                x, yy = f(i), f(j)
                if x != yy: par[x] = yy
    g = {}
    for i in range(n): g.setdefault(f(i), []).append(i)
    return list(g.values())

# ---------------- Figure 4 : co-location structure ------------------------
nn = [min(hav(pts[i], pts[j]) for j in range(len(pts)) if j != i) for i in range(len(pts))]
xs = np.sort(np.array(nn)); ys = np.arange(1, len(xs)+1)/len(xs)
grid = np.arange(0.25, 60.01, 0.25)
ncl  = [len(clusters(r)) for r in grid]
big  = [max(len(g) for g in clusters(r)) for r in grid]

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
ax[0].step(xs, ys, where='post', color=GREEN, lw=1.8)
ax[0].axvspan(1, 4, color=BAND, alpha=.75, zorder=0)
ax[0].set_xscale('symlog', linthresh=0.05)
ax[0].set_xticks([0, 0.1, 1, 10, 100]); ax[0].set_xlim(-0.004, 120)
ax[0].set_xlabel('Nearest-neighbour distance (km)')
ax[0].set_ylabel('Cumulative fraction of facilities')
ax[0].set_title(f'(a) Inter-facility spacing, Gulf-facing registry (n={len(pts)})', fontsize=11)
ax[0].text(.02, .95, 'Shaded: receptor radius band used by\nRamnauth et al. (2026), 1\u20134 km',
           transform=ax[0].transAxes, fontsize=9, color='#8A5A1E', va='top')
ax[0].grid(alpha=.3); ax[0].set_axisbelow(True)

ax[1].plot(grid, ncl, color=INDIGO, lw=1.8, label='Number of clusters')
ax[1].plot(grid, big, color=ORANGE, lw=1.8, label='Largest cluster size')
ax[1].axvspan(1, 4, color=BAND, alpha=.75, zorder=0)
ax[1].text(5.0, 38, 'receptor\nradius band', fontsize=9, color='#8A5A1E', va='top')
ax[1].set_ylim(0, 40)
ax[1].set_xlabel('Single-linkage threshold (km)'); ax[1].set_ylabel('Count')
ax[1].set_title('(b) Independent units collapse as merge radius grows', fontsize=11)
ax[1].legend(fontsize=9, frameon=False, loc='center right')
ax[1].grid(alpha=.3); ax[1].set_axisbelow(True)
fig.tight_layout(); fig.savefig('../figures/Figure_4.png', dpi=150); plt.close(fig)

# ---------------- Figure 5 : capacity and exposure ------------------------
SITES = ['Jebel Ali', 'Taweelah', 'Shuweihat', 'Umm Al Nar', 'Al Mirfa', 'Al Zawra', 'Ghalilah']
site_cap = {s: 0.0 for s in SITES}
for r in recs:
    for s in SITES:
        if r['n'].startswith(s): site_cap[s] += r['cap']; break
order = sorted(SITES, key=lambda s: -site_cap[s])
labels = list(order)
vals = np.array([site_cap[s] for s in order])/1e6

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
cols = [ORANGE if s == 'Jebel Ali' else GREEN for s in order]
yy = np.arange(len(order))
ax[0].barh(yy, vals, color=cols, height=.58)
for i, v in enumerate(vals):
    ax[0].text(v + .05, i, f'{v:.2f}  ({100*v/(total/1e6):.0f}%)', va='center', fontsize=9, color='#555')
ax[0].set_yticks(yy); ax[0].set_yticklabels(labels, fontsize=9.5); ax[0].invert_yaxis()
ax[0].set_xlim(0, 3.0); ax[0].set_xlabel('Contracted capacity (million m$^3$/day)')
ax[0].set_title(f'(a) Capacity by coastal site, Gulf-facing linked subset ({total/1e6:.2f} Mm$^3$/day)', fontsize=10.5)
ax[0].grid(axis='x', alpha=.3); ax[0].set_axisbelow(True)

share = [max(sum(caps[i] for i in g) for g in clusters(r))/total*100 for r in grid]
ax[1].step(grid, share, where='post', color=ORANGE, lw=1.9)
ax[1].axvspan(1, 4, color=BAND, alpha=.75, zorder=0)
ax[1].axhline(47.8, ls='--', color='#999', lw=1)
ax[1].set_ylim(0, 100); ax[1].set_xlim(0, 60)
ax[1].set_xlabel('Merge radius (km)')
ax[1].set_ylabel('Share of Gulf-facing linked capacity in\nlargest single correlated unit (%)')
ax[1].set_title('(b) Capacity exposed to one coincident intake event', fontsize=11)
ax[1].text(5.5, 40.5, 'Jebel Ali complex alone (Dubai): 47.8%', fontsize=9, color='#777')
ax[1].text(1.2, 24, 'receptor\nradius band\nof Ramnauth\net al. (2026)', fontsize=8, color='#8A5A1E', va='top')

# inset: the three emirate-crossing steps, which overlap at full scale
ins = ax[1].inset_axes([0.27, 0.52, 0.42, 0.40])
ins.step(grid, share, where='post', color=ORANGE, lw=1.6)
ins.set_xlim(49.2, 53.9); ins.set_ylim(42, 96)
ins.set_yticks([50, 70, 90]); ins.set_xticks([50, 52])
ins.tick_params(labelsize=7.5); ins.grid(alpha=.3); ins.set_axisbelow(True)
ins.set_title('steps in detail', fontsize=8, color='#555', pad=3)
for r_km, pct, name, tx, ty in [(49.75, 50.3, '+ Ajman', 49.35, 61),
                                (50.0, 52.1, '+ Ras Al Khaimah', 49.45, 73),
                                (52.75, 85.1, '+ Abu Dhabi', 49.35, 91)]:
    ins.annotate(name, xy=(r_km, pct), xytext=(tx, ty), fontsize=7.5, color='#444',
                 arrowprops=dict(arrowstyle='->', color='#888', lw=.8))
ax[1].indicate_inset_zoom(ins, edgecolor='#999', alpha=.6)
ax[1].grid(alpha=.3); ax[1].set_axisbelow(True)
fig.tight_layout(); fig.savefig('../figures/Figure_5.png', dpi=150); plt.close(fig)
print('wrote Figures 2, 4, 5')
