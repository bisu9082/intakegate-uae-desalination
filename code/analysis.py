#!/usr/bin/env python3
"""Reproduce the clustering and capacity-weighted exposure results.

Inputs : plants.csv, capacity_match.csv, registry_missing.csv
Outputs: every number quoted in Sections 3.4 and 3.5 of the manuscript.
Usage  : python3 analysis.py
"""
import csv, io, math

R_EARTH_KM = 6371.0088

def haversine(a, b):
    (la1, lo1), (la2, lo2) = a, b
    p1, p2 = math.radians(la1), math.radians(la2)
    dp, dl = p2 - p1, math.radians(lo2 - lo1)
    h = math.sin(dp/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    return 2 * R_EARTH_KM * math.asin(math.sqrt(h))

def load(path):
    return list(csv.DictReader(io.open(path, encoding='utf-8')))

def single_linkage(points, radius):
    """Return clusters as lists of indices (union-find over pairs <= radius)."""
    n = len(points)
    parent = list(range(n))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(n):
        for j in range(i+1, n):
            if haversine(points[i], points[j]) <= radius:
                ri, rj = find(i), find(j)
                if ri != rj: parent[ri] = rj
    groups = {}
    for i in range(n):
        groups.setdefault(find(i), []).append(i)
    return list(groups.values())

# ---- load and scope -------------------------------------------------------
plants = load('../data/plants.csv')
cap    = {r['fgic_name']: r for r in load('../data/capacity_match.csv')}

# Fujairah sits on the Gulf of Oman and is excluded from the Gulf-facing scope.
GULF_OF_OMAN = {k for k, v in cap.items() if 'Gulf of Oman' in v['status']}

recs = []
for p in plants:
    if p['name'] in GULF_OF_OMAN:
        continue
    c = cap.get(p['name'])
    q = float(c['capacity_m3d']) if c and c['capacity_m3d'] else 0.0
    recs.append({'name': p['name'],
                 'pt': (float(p['lat']), float(p['lon'])),
                 'cap': q})

pts  = [r['pt'] for r in recs]
caps = [r['cap'] for r in recs]
print('Gulf-facing registry records: %d' % len(recs))
print('linked Gulf-facing capacity : %.3f Mm3/d' % (sum(caps)/1e6))

# ---- 3.4 co-location structure -------------------------------------------
nn = []
for i in range(len(pts)):
    nn.append(min(haversine(pts[i], pts[j]) for j in range(len(pts)) if j != i))
nn_sorted = sorted(nn)
median_nn = (nn_sorted[len(nn)//2] if len(nn) % 2
             else (nn_sorted[len(nn)//2 - 1] + nn_sorted[len(nn)//2]) / 2)
print('\n[3.4] median nearest-neighbour : %.3f km' % median_nn)
print('[3.4] within 500 m             : %.0f%%' % (100*sum(d <= 0.5 for d in nn)/len(nn)))
print('[3.4] within 1 km              : %.0f%%' % (100*sum(d <= 1.0 for d in nn)/len(nn)))

g3 = single_linkage(pts, 3.0)
print('[3.4] groups at 3 km           : %d (singletons %d, largest %d)'
      % (len(g3), sum(len(g) == 1 for g in g3), max(len(g) for g in g3)))

# ---- 3.5 capacity-weighted correlated loss -------------------------------
total = sum(caps)
print('\n[3.5] denominator (linked)     : %.3f Mm3/d' % (total/1e6))

def largest_share(radius):
    return max(sum(caps[i] for i in g) for g in single_linkage(pts, radius)) / total

prev, steps = None, []
r = 0.25
while r <= 60.0 + 1e-9:
    s = largest_share(r)
    if prev is None or abs(s - prev) > 1e-9:
        steps.append((r, s)); prev = s
    r = round(r + 0.25, 2)

print('[3.5] step function of merge radius (largest correlated unit):')
for r, s in steps:
    print('        >= %6.2f km : %5.1f%%' % (r, 100*s))
