import json, math, sys
from collections import Counter

D = sys.argv[1]
gem = json.load(open(D + '/gem.json', encoding='utf8'))['features']
prov = json.load(open(D + '/prov.json', encoding='utf8'))['features']
osm = json.load(open(D + '/osm.json', encoding='utf8'))['elements']

K = 1000
CX = math.cos(math.radians(52.2))
def proj(lon, lat):
    return ((lon - 3.3) * CX * K, (53.6 - lat) * K)

def dp(pts, tol):
    if len(pts) < 4:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        ax, ay = pts[a]; bx, by = pts[b]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        best, bi = -1, -1
        for i in range(a + 1, b):
            px, py = pts[i]
            d = abs(dy * (px - ax) - dx * (py - ay)) / L if L > 1e-9 else math.hypot(px - ax, py - ay)
            if d > best:
                best, bi = d, i
        if best > tol:
            keep[bi] = True
            stack += [(a, bi), (bi, b)]
    return [p for p, k in zip(pts, keep) if k]

def polys(geom):
    return geom['coordinates'] if geom['type'] == 'MultiPolygon' else [geom['coordinates']]

def inring(x, y, ring):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]; xj, yj = ring[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            c = not c
        j = i
    return c

def inpoly(x, y, mp):
    for poly in mp:
        if inring(x, y, poly[0]) and not any(inring(x, y, h) for h in poly[1:]):
            return True
    return False

def path(mp, tol, minarea=0):
    out = []
    for poly in mp:
        for ring in poly:
            pts = [proj(*p) for p in ring]
            s = dp(pts, tol)
            if len(s) < 4:
                continue
            ip = [(round(x), round(y)) for x, y in s]
            d = 'M%d %d' % ip[0]
            px, py = ip[0]
            seg = []
            for x, y in ip[1:-1]:
                if (x, y) != (px, py):
                    seg.append('%d %d' % (x - px, y - py))
                    px, py = x, y
            if len(seg) < 2:
                continue
            out.append(d + 'l' + ' '.join(seg) + 'z')
    return ''.join(out)

PROV = {}
provs = []
for f in prov:
    n = f['properties']['statnaam']
    PROV[n] = polys(f['geometry'])
    provs.append({'n': n, 'd': path(PROV[n], 0.8)})
provs.sort(key=lambda p: p['n'])
pnames = [p['n'] for p in provs]

def which_prov(lon, lat):
    for n, mp in PROV.items():
        if inpoly(lon, lat, mp):
            return n
    return None

gems = []
GEOM = {}
for f in gem:
    n = f['properties']['statnaam']
    mp = polys(f['geometry'])
    GEOM[n] = mp
    big = max((p[0] for p in mp), key=len)
    step = max(1, len(big) // 60)
    votes = Counter(which_prov(*big[i]) for i in range(0, len(big), step))
    votes.pop(None, None)
    pv = votes.most_common(1)[0][0]
    # label point: bbox center of largest ring projected
    xs = [proj(*p) for p in big]
    gems.append({'n': n, 'p': pnames.index(pv), 'd': path(mp, 0.35)})
gems.sort(key=lambda g: g['n'])

places = []
for e in osm:
    t = e['tags']
    n = t.get('name')
    if not n:
        continue
    pop = t.get('population', '')
    pop = int(pop) if pop.isdigit() else 0
    if n == 'Bunschoten-Spakenburg' and not pop:
        pop = 21000
    lon, lat = e['lon'], e['lat']
    g = next((k for k, mp in GEOM.items() if inpoly(lon, lat, mp)), None)
    if g is None:
        continue  # outside NL land municipalities
    gi = next(i for i, x in enumerate(gems) if x['n'] == g)
    x, y = proj(lon, lat)
    places.append([n, round(x), round(y), pop, gi])
places.sort(key=lambda p: -p[3])
print(len(gems), len(places), sum(p[3] >= 10000 for p in places), file=sys.stderr)
json.dump({'prov': provs, 'gem': gems, 'pl': places}, open(sys.argv[2], 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
