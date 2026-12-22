"""Draws the last year of GitHub contributions as a small voxel town.

Every tile is a day, from a year ago (bottom left) to today (top right).
A day with contributions gets a building, one floor for every two contributions.
The ore under each week shows how busy that week was.

    GITHUB_TOKEN=... python scripts/build_world.py chibin-loo     # live data
    python scripts/build_world.py --file data.json                # {"2026-12-20": 6, ...}

Writes assets/world-light.svg (day) and assets/world-dark.svg (night). Standard library only.
"""
import datetime as dt, json, math, os, pathlib, sys, urllib.request, hashlib
from collections import defaultdict
import pixelfont as pf

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAME = 'Chibin Loo'
W, H = 880, 420
X0, Y0 = 30, 316                 # where the first day sits
WX, WY, DX, DY = 14, -5, 9, 6    # one week right / up, one day right / down
FLOOR, BASE = 11, 4              # block height, layers of ground
MAX_FLOORS = 8

THEMES = {
  'light': dict(ink='#1F2328', soft='#59636E', track='#D8DEE4', shade=(1, 1, 1), lit='#4E7C99', dim='#4E7C99'),
  'dark':  dict(ink='#F0F6FC', soft='#9198A1', track='#262C36', shade=(.56, .60, .72), lit='#FFD36B', dim='#2A2F45'),
}
GROUND = {'winter': ('#E6EEF3', '#D9E5EC'), 'spring': ('#93CB62', '#86BF57'), 'summer': ('#6DB04A', '#62A441'), 'autumn': ('#C79A45', '#BC8E3C')}
LEAVES = {'winter': '#3F6F5B', 'spring': '#EFA3BE', 'summer': '#3F8A3A', 'autumn': '#D5622C'}
DIRT, STONE, TRUNK = '#8A6242', '#8C9096', '#6B4A30'
WALLS = [(3, '#B98B56', '#7C5733'), (8, '#B4604A', '#5C6B78'), (99, '#E6E0D2', '#3E7F8C')]     # up to n contributions: wall, roof
ORES = [(30, '#5FE0DC'), (15, '#F6C945'), (5, '#E2B08E'), (1, '#33363B')]                        # at least n in the week

def season(d): return ('winter', 'spring', 'summer', 'autumn')[d.month % 12 // 3]
def rnd(*k): return int(hashlib.md5(repr(k).encode()).hexdigest()[:8], 16) / 2**32          # same picture for the same data
def tint(c, k):
    r = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    k = k if isinstance(k, tuple) else (k, k, k)
    return '#%02X%02X%02X' % tuple(min(255, round(v * m)) for v, m in zip(r, k))

def P(w, d, z=0): return X0 + WX*w + DX*d, Y0 + WY*w + DY*d - z
def poly(pts): return 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in pts) + 'z'

def fetch(login, token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql', json.dumps({'query': q, 'variables': {'u': login}}).encode(),
                                 {'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r: data = json.load(r)
    if data.get('errors'): sys.exit(f"GitHub returned an error: {data['errors']}")
    weeks = data['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    return {d['date']: d['contributionCount'] for w in weeks for d in w['contributionDays']}

def draw(days, theme):
    T = THEMES[theme]; sh = T['shade']; night = theme == 'dark'
    col = lambda c, k=1.0: tint(c, tuple(k * v for v in sh))
    dates = sorted(dt.date.fromisoformat(d) for d in days)
    start = dates[0] - dt.timedelta(days=(dates[0].weekday() + 1) % 7)
    cells = {divmod((d - start).days, 7): d for d in dates}
    count = {c: days[d.isoformat()] for c, d in cells.items()}
    nw = max(w for w, _ in cells) + 1
    total = sum(days.values())
    level = math.isqrt(total); into, need = total - level**2, 2*level + 1
    o = []

    # ground: tops, then the cut-away front and left side
    layer, sides, lips, back = (defaultdict(list) for _ in range(4))
    for (w, d), date in cells.items():
        g = GROUND[season(date)][(w + d) % 2]
        layer[col(g)].append(poly([P(w, d), P(w+1, d), P(w+1, d+1), P(w, d+1)]))
    front = {w: max(d for (a, d) in cells if a == w) + 1 for w in range(nw)}
    week = {w: sum(count.get((w, d), 0) for d in range(7)) for w in range(nw)}
    def side(a, b, top, k, to=sides, lip=lips):                    # one stack of ground blocks between points a and b
        for z in range(BASE):
            c = DIRT if z == 0 else STONE
            j = 1 + .10 * (rnd(a, z) - .5)
            y0, y1 = z*FLOOR, (z+1)*FLOOR
            to[col(c, k*j)].append(poly([(a[0], a[1]+y0), (b[0], b[1]+y0), (b[0], b[1]+y1), (a[0], a[1]+y1)]))
        lip[col(top, k*.93)].append(poly([a, b, (b[0], b[1]+3.5), (a[0], a[1]+3.5)]))
    for w in range(nw):
        s = GROUND[season(cells.get((w, 0)) or cells[min(c for c in cells if c[0] == w)])][0]
        a, b = P(w, front[w]), P(w+1, front[w])
        if front[w] < 7:
            side(a, b, s, .86, back, back); continue
        side(a, b, s, .86)
        ore = next((c for n, c in ORES if week[w] >= n), None)
        if ore:
            z = 1 + int(rnd('ore', w) * (BASE-1))
            for z in {z} | ({1 + z % (BASE-1)} if week[w] >= 15 else set()):
                for u, v in ((.14, .2), (.55, .12), (.36, .5), (.7, .6), (.12, .68)):
                    x, y = a[0] + WX*u, a[1] + WY*u + (z+v)*FLOOR
                    lips[tint(ore, .8 if night else 1)].append(poly([(x, y), (x+3, y-1.07), (x+3, y+1.93), (x, y+3)]))
    first = min(d for (w, d) in cells if w == 0)
    for d in range(first, front[0]):
        side(P(0, d), P(0, d+1), GROUND[season(cells[(0, d)])][0], .68)
    for group in (back, layer, sides, lips):
        for c, ps in group.items(): o.append(f'<path fill="{c}" d="{"".join(ps)}"/>')

    # things standing on the ground, back to front
    def box(w, d, z, h, i, c, topc=None):
        a, b, e = P(w+i, d+1-i, z), P(w+1-i, d+1-i, z), P(w+i, d+i, z)
        up = lambda p: (p[0], p[1]-h)
        f = P(w+1-i, d+i, z)
        o.append(f'<path fill="{col(c, .66)}" d="{poly([e, a, up(a), up(e)])}"/><path fill="{col(c, .88)}" d="{poly([a, b, up(b), up(a)])}"/><path fill="{col(topc or c, 1.06)}" d="{poly([up(e), up(a), up(b), up(f)])}"/>')
    for w, d in sorted(cells, key=lambda c: (-c[0], c[1])):
        n, date = count[(w, d)], cells[(w, d)]
        if n:
            floors = min(MAX_FLOORS, math.ceil(n / 2))
            wall, roof = next((a, b) for m, a, b in WALLS if n <= m)
            box(w, d, 0, floors*FLOOR, .06, wall)
            win = defaultdict(list)
            for f in range(floors):
                for face, us in (('f', (.18, .58)), ('l', (.34,))):
                    for u in us:
                        z = f*FLOOR + 3.4
                        p, q = (P(w+u, d+.94, z), P(w+u+.24, d+.94, z)) if face == 'f' else (P(w+.06, d+u, z), P(w+.06, d+u+.32, z))
                        on = rnd(date, f, face, u) < .72
                        win[('lit' if on else 'dim', on and rnd(date, f, u, 1) < .12)].append(poly([p, q, (q[0], q[1]-4.6), (p[0], p[1]-4.6)]))
            for (k, tw), ps in win.items():
                o.append(f'<path{" class=\"tw\"" if tw and night else ""} fill="{T[k]}" d="{"".join(ps)}"/>')
            box(w, d, floors*FLOOR, 3, 0, roof)
        elif rnd('tree', date) < .075 and not any(count.get((w+a, d+b)) for a in (0, 1) for b in (-1, 0)):
            s = season(date); box(w, d, 0, 6, .36, TRUNK); box(w, d, 6, 10, .1, LEAVES[s]); box(w, d, 16, 5, .28, LEAVES[s], '#F1F6F8' if s == 'winter' else None)

    # month names along the front edge
    seen = None
    for w in range(nw):
        d = cells.get((w, 0))
        if d and d.day <= 7 and d.month != seen and w < nw - 2:
            seen = d.month; x, y = P(w, 7)
            o.append(pf.text(d.strftime('%b'), x + 2, y + BASE*FLOOR + 8, 1.5, T['soft']))

    # name and level
    o.append(pf.text(NAME, 30, 30, 5, T['ink']))
    L, B, bar = 610, 336, 240
    o.append(pf.text(f'Level {level}', L, B, 3, T['ink']))
    slots, gap = 20, 2; seg = (bar + gap) / slots - gap; full = into / need * slots
    for i in range(slots):
        x = L + i * (seg + gap); k = max(0, min(1, full - i))
        o.append(f'<path fill="{T["track"]}" d="M{x:.1f} {B+32}h{seg:.1f}v8h-{seg:.1f}z"/>')
        if k: o.append(f'<path fill="#5DBB3F" d="M{x:.1f} {B+32}h{seg*k:.1f}v8h-{seg*k:.1f}z"/>')
    o.append(pf.text(f'{total} contributions in the last year', L, B + 50, min(1.5, bar / pf.width(f'{total} contributions in the last year', 1)), T['soft']))

    alt = f'{NAME}. {total} contributions in the last year, drawn as a voxel town. Level {level}.'
    css = '@media (prefers-reduced-motion:no-preference){.tw{animation:t 7s steps(1) infinite}}@keyframes t{60%{opacity:.25}72%{opacity:1}}'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{alt}" shape-rendering="geometricPrecision"><style>{css}</style>{"".join(o)}</svg>\n'

if __name__ == '__main__':
    if sys.argv[1] == '--file': days = json.load(open(sys.argv[2]))
    else: days = fetch(sys.argv[1], os.environ['GITHUB_TOKEN'])
    for t in THEMES: (ROOT / 'assets' / f'world-{t}.svg').write_text(draw(days, t))
    print(sum(days.values()), 'contributions drawn')
