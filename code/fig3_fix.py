#!/usr/bin/env python3
"""Reproduce Figure 3: resolution of the inventory against the hazard literature.

Inputs : ../data/plants.csv, ../data/capacity_match.csv, ../data/registry_missing.csv
Output : ../figures/Figure_3.png
Usage  : cd code && python3 fig3_fix.py

Panel (a) counts units resolved by each source, so its third bar adds the four
operating facilities that the registry omits but operator filings reveal.
Panel (b) asks what one receptor label stands for in the registry, so it counts
registry units and the capacity the filings confirm for them; omitted facilities
are reported separately in Figure 2.
"""
import csv, io
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

def load(p): return list(csv.DictReader(io.open(p, encoding='utf-8')))
plants = load('../data/plants.csv')
cap    = {r['fgic_name']: r for r in load('../data/capacity_match.csv')}
val    = lambda r: float(r['capacity_m3d']) if r['capacity_m3d'] else 0.0
oman   = {k for k, v in cap.items() if 'Gulf of Oman' in v['status']}

gulf = [p for p in plants if p['name'] not in oman]
operating = [p for p in gulf if p['name'] in cap and cap[p['name']]['status'].startswith('operating')]
missing   = load('../data/registry_missing.csv')   # operating, absent from the registry
RAMNAUTH_RECEPTORS = 7          # Ramnauth et al. (2026), Fig. 2a, UAE desalination receptors

fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
labs = ['Ramnauth et al. (2026)\nFig. 2a UAE receptors', 'FGIC public\nregistry',
        'Registry + operator\nfilings, operating only']
vals = [RAMNAUTH_RECEPTORS, len(gulf), len(operating) + len(missing)]
C = ['#878787', '#4C43B8', '#17A07E']
ax[0].bar(range(3), vals, color=C, width=.55)
for i, v in enumerate(vals):
    ax[0].text(i, v + 0.9, str(v), ha='center', fontsize=11.5, color='#444444')
ax[0].set_xticks(range(3)); ax[0].set_xticklabels(labs, fontsize=8.5)
ax[0].set_ylabel('Distinct Gulf-facing UAE units resolved', fontsize=9.5)
ax[0].set_ylim(0, 48)
ax[0].set_title('(a) Spatial resolution of the Gulf-facing fleet, by source', fontsize=10.5, loc='left')
ax[0].grid(axis='y', lw=.5, alpha=.35); ax[0].set_axisbelow(True)
for s in ('top', 'right'): ax[0].spines[s].set_visible(False)

SITES = ['Jebel Ali', 'Taweelah', 'Al Mirfa', 'Shuweihat', 'Ghalilah']
rec = []
for site in SITES:
    members = [p for p in gulf if p['name'].startswith(site)]
    total = sum(val(cap[p['name']]) for p in members if p['name'] in cap)
    rec.append((site, total/1e6, len(members)))
rec.sort(key=lambda r: -r[1])

y = np.arange(len(rec))[::-1]
ax[1].barh(y, [r[1] for r in rec], color='#D85A30', height=.6)
for yy, (n, v, u) in zip(y, rec):
    ax[1].text(v + 0.09, yy, '%.2f Mm$^3$/d  across %d registry unit%s' % (v, u, '' if u == 1 else 's'),
               va='center', fontsize=8.8, color='#444444')
ax[1].set_yticks(y); ax[1].set_yticklabels([r[0] for r in rec], fontsize=9.5)
ax[1].set_xlim(0, 4.1)
ax[1].set_xlabel('Capacity behind one Ramnauth receptor point (million m$^3$/day)', fontsize=9.5)
ax[1].set_title('(b) Capacity collapsed into a single receptor', fontsize=10.5, loc='left')
ax[1].grid(axis='x', lw=.5, alpha=.35); ax[1].set_axisbelow(True)
for s in ('top', 'right'): ax[1].spines[s].set_visible(False)
fig.tight_layout(); fig.savefig('../figures/Figure_3.png', dpi=200)
for n, v, u in rec: print('%-12s %.3f Mm3/d across %d units' % (n, v, u))
