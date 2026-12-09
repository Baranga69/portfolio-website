#!/usr/bin/env python3
"""Write src/components/PodBlueprint.astro from parts.json (made by make.py).

Separate from make.py so the layout, fasteners, balloons and dimensions can be
changed without the 135 MB of STLs. All lengths are mm; SVG y points down.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P = json.loads((ROOT / 'scripts/pod-blueprint/parts.json').read_text())
OUT = ROOT / 'src/components/PodBlueprint.astro'

GAP = 7


def extent(name):
    xs = []
    for v in P[name].values():
        xs += list(map(float, re.findall(r'-?\d+\.?\d*', v)))[0::2]
    return min(xs), max(xs)


# Fasteners, assembled positions (from the CAD: boss holes 6.5 mm deep in the
# can, counterbore floor 4.1 mm below the cover's mating face, at 30.5 mm).
INSERT = dict(x0=24.8, x1=30.5, r=2.3)          # M3 heat-set insert, 5.7 long
BOLT = dict(head0=34.6, head1=37.6, rh=2.75, tip=24.6, r=1.5)   # M3 x 10 SHCS
ROWS = [-21.5, 10.75]  # SVG y of the boss in the section plane, and the two behind

ext = {n: extent(n) for n in P}
ext['inserts'] = (INSERT['x0'], INSERT['x1'])
ext['bolts'] = (BOLT['tip'], BOLT['head1'])

# Exploded layout: the can stays, everything else steps out along the axis.
dx = {'can': 0}
left = ext['can'][0]
for n in ('carrier', 'display', 'ring'):
    dx[n] = (left - GAP) - ext[n][1]
    left = ext[n][0] + dx[n]
right = ext['can'][1]
for n in ('inserts', 'cover', 'bolts'):
    dx[n] = (right + GAP) - ext[n][0]
    right = ext[n][1] + dx[n]
X0, X1 = left - 8, right + 8


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def insert_svg(y):
    x0, x1, r = INSERT['x0'], INSERT['x1'], INSERT['r']
    k = []
    # knurl: two crossed bands, the drafting shorthand
    for band in ((x0 + 0.5, x0 + 2.5), (x1 - 2.5, x1 - 0.5)):
        a, b = band
        t = a
        while t < b - 0.2:
            k.append(f'M{f(t)} {f(y - r)}L{f(t + 0.8)} {f(y + r)}M{f(t + 0.8)} {f(y - r)}L{f(t)} {f(y + r)}')
            t += 0.8
    out = (f'<path class="bp-fill" d="M{f(x0)} {f(y-r+0.3)}L{f(x0+0.3)} {f(y-r)}H{f(x1)}V{f(y+r)}H{f(x0+0.3)}L{f(x0)} {f(y+r-0.3)}Z"/>'
           f'<path class="bp-line" d="M{f(x0)} {f(y-r+0.3)}L{f(x0+0.3)} {f(y-r)}H{f(x1)}V{f(y+r)}H{f(x0+0.3)}L{f(x0)} {f(y+r-0.3)}Z'
           f'M{f(x0)} {f(y-1.5)}H{f(x1)}M{f(x0)} {f(y+1.5)}H{f(x1)}"/>'
           f'<path class="bp-thin" d="{"".join(k)}"/>')
    return out


def bolt_svg(y):
    h0, h1, rh, tip, r = BOLT['head0'], BOLT['head1'], BOLT['rh'], BOLT['tip'], BOLT['r']
    outline = (f'M{f(tip)} {f(y-r+0.4)}L{f(tip+0.4)} {f(y-r)}H{f(h0)}V{f(y-rh)}H{f(h1-0.4)}L{f(h1)} {f(y-rh+0.4)}'
               f'V{f(y+rh-0.4)}L{f(h1-0.4)} {f(y+rh)}H{f(h0)}V{f(y+r)}H{f(tip+0.4)}L{f(tip)} {f(y+r-0.4)}Z')
    thread = f'M{f(tip+0.4)} {f(y-r+0.35)}H{f(h0-1.2)}M{f(tip+0.4)} {f(y+r-0.35)}H{f(h0-1.2)}'
    socket = f'M{f(h1)} {f(y-1.25)}H{f(h1-1.6)}V{f(y+1.25)}H{f(h1)}'
    return (f'<path class="bp-fill" d="{outline}"/><path class="bp-line" d="{outline}"/>'
            f'<path class="bp-thin" d="{thread}"/><path class="bp-hidden" d="{socket}"/>')


def grp(name, body, extra=''):
    return f'<g class="bp-part bp-{name}" style="--dx:{f(dx[name])}px"{extra}>{body}</g>'


hatch = {'ring': 'h1', 'can': 'h2', 'cover': 'h1'}
backs, fronts = [], []
for n in ('cover', 'can', 'ring'):
    p = P[n]
    backs.append(grp(n, f'<path class="bp-fill" d="{p["back_fill"]}"/>'
                        f'<path class="bp-line" d="{p["back_lines"]}"/>'
                        f'<path class="bp-cut" fill="url(#bp-{hatch[n]})" d="{p["section"]}"/>'))
    fronts.append(grp(n, f'<path class="bp-fill" d="{p["front_fill"]}"/>'
                         f'<path class="bp-line" d="{p["front_lines"]}"/>'))
inside = []
for n in ('carrier', 'display'):
    p = P[n]
    cls = 'bp-line' if n == 'carrier' else 'bp-line bp-bought'
    inside.append(grp(n, f'<path class="bp-fill" d="{p["fill"]}"/><path class="{cls}" d="{p["lines"]}"/>'))
inside.append(grp('inserts', '<g class="bp-bought">' + ''.join(insert_svg(y) for y in ROWS) + '</g>'))
inside.append(grp('bolts', '<g class="bp-bought">' + ''.join(bolt_svg(y) for y in ROWS) + '</g>'))

# Centre lines: the pod's axis, and the bolt line through the section boss.
centre = (f'<path class="bp-centre" d="M{f(X0 + 2)} 0H{f(X1 - 2)}"/>'
          f'<path class="bp-centre bp-apart-only" d="M{f(ext["can"][1] - 8)} {f(ROWS[0])}H{f(right + 3)}"/>')

# Dimensions, shown assembled.
def dim_h(x0, x1, y, ext_from, text):
    return (f'<path class="bp-dim" d="M{f(x0)} {f(ext_from)}V{f(y + 1.5)}M{f(x1)} {f(ext_from)}V{f(y + 1.5)}'
            f'M{f(x0)} {f(y)}H{f(x1)}" marker-start="url(#bp-arrow)" marker-end="url(#bp-arrow)"/>'
            f'<text class="bp-text" x="{f((x0 + x1) / 2)}" y="{f(y - 1.4)}" text-anchor="middle">{text}</text>')


def dim_v(x, y0, y1, ext_from, text, side):
    tx = x - 1.6 if side < 0 else x + 1.6
    return (f'<path class="bp-dim" d="M{f(ext_from)} {f(y0)}H{f(x + 1.5 * side)}M{f(ext_from)} {f(y1)}H{f(x + 1.5 * side)}'
            f'M{f(x)} {f(y0)}V{f(y1)}" marker-start="url(#bp-arrow)" marker-end="url(#bp-arrow)"/>'
            f'<text class="bp-text" transform="translate({f(tx)} {f((y0 + y1) / 2)}) rotate(-90)" text-anchor="middle">{text}</text>')


dims = ('<g class="bp-dims">'
        + dim_h(0, 42.5, 36, 29.8, '42.5')
        + dim_v(-7, -29.5, 29.5, -0.6, 'Ø59 bezel', -1)
        + dim_v(50, -25.9, 25.9, 43.1, 'Ø51.8, fits a 52 mm pod', 1)
        + '</g>')

# Balloons, shown apart: (number, part, anchor x in assembled frame, anchor y, above?)
def cx(n):
    a, b = ext[n]
    return (a + b) / 2 + dx[n]


balloons = [
    (1, cx('ring'), -27, True),
    (2, cx('display'), 18, False),
    (3, cx('carrier'), -16, True),
    (4, ext['can'][0] + 18, 27.4, False),
    (5, cx('inserts'), ROWS[0] - INSERT['r'], True),
    (6, cx('cover'), 24, False),
    (7, cx('bolts') + 4, ROWS[0] - BOLT['rh'], True),
]
bl = []
for num, x, y, up in balloons:
    by = -40 if up else 40
    bx = x
    edge = by + (3.4 if up else -3.4)
    bl.append(f'<path class="bp-leader" d="M{f(bx)} {f(edge)}L{f(x)} {f(y)}"/><circle class="bp-dot" cx="{f(x)}" cy="{f(y)}" r=".55"/>'
              f'<circle class="bp-balloon" cx="{f(bx)}" cy="{by}" r="3.4"/>'
              f'<text class="bp-num" x="{f(bx)}" y="{by + 1.3}" text-anchor="middle">{num}</text>')
balloons_svg = '<g class="bp-balloons">' + ''.join(bl) + '</g>'

W = X1 - X0
H = 92
defs = ('<defs>'
        '<pattern id="bp-h1" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<path class="bp-hatch" d="M0 0V1.1"/></pattern>'
        '<pattern id="bp-h2" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<path class="bp-hatch" d="M0 0V1.1"/></pattern>'
        '<marker id="bp-arrow" viewBox="0 0 6 6" refX="3" refY="3" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
        '<path class="bp-arrowhead" d="M0 1.2 6 3 0 4.8Z"/></marker>'
        '</defs>')

svg = (f'<svg class="pod__svg" viewBox="{f(X0)} {-H/2} {f(W)} {H}" role="img" aria-labelledby="pod-title pod-desc">'
       '<title id="pod-title">Gauge pod, half section</title>'
       '<desc id="pod-desc">A side view of the gauge pod with the top half cut away. From the front: the ring, '
       'the display board, the carrier board and the can, then three heat-set inserts in the can\'s bosses, the cover, '
       'and three M3 bolts that hold the cover on. Assembled it is 42.5 mm deep and 51.8 mm across the body, '
       'with a 59 mm bezel.</desc>'
       + defs + ''.join(backs) + ''.join(inside) + ''.join(fronts) + centre + dims + balloons_svg + '</svg>')

parts_list = [
    ('Ring', 'the bezel. It screws onto the can\'s thread and holds the screen in.'),
    ('Display', 'Waveshare\'s ESP32-S3 board with the 1.75-inch AMOLED. Bought.'),
    ('Carrier board', 'mine, version 1, above.'),
    ('Can', 'the body, sized to drop into a 52 mm gauge pod.'),
    ('M3 heat-set inserts, three', 'melted into the can\'s bosses.'),
    ('Cover', 'closes the back.'),
    ('M3 bolts, three', 'through the cover into the inserts.'),
]
li = ''.join(f'<li><b>{t}</b>: {d}</li>' for t, d in parts_list)

astro = f'''---
/* The gauge pod, v16, as an exploded half section. Generated by
   scripts/pod-blueprint/emit.py from Keith's STLs (via make.py): do not edit
   by hand. "Take it apart" slides each part along the axis; the order is set
   by transition delays in global.css (.pod). When the drawing first scrolls
   into view a scan line prints it across the sheet, the section hatching
   fades in, and it comes apart once by itself. */
---

<figure class="pod">
  <div class="pod__sheet">
    {svg}
    <span class="pod__scan" aria-hidden="true"></span>
  </div>
  <p class="pod__bar"><button class="pod__toggle" type="button" aria-pressed="false" hidden>Take it apart</button></p>
  <figcaption>
    <ol class="pod__parts">{li}</ol>
    <p>Drawn from the version 16 CAD files: a half section, top half cut away, the fasteners and boards left whole as
    a drafter would. Bought parts are drawn fainter. Where the boards sit inside the can is approximate.</p>
  </figcaption>
</figure>

<script>
  const fig = document.querySelector<HTMLElement>('.pod');
  const btn = fig?.querySelector<HTMLButtonElement>('.pod__toggle');
  if (fig && btn) {{
    btn.hidden = false;
    const set = (apart: boolean) => {{
      fig.classList.toggle('is-apart', apart);
      btn.setAttribute('aria-pressed', String(apart));
      btn.textContent = apart ? 'Put it back together' : 'Take it apart';
    }};
    let touched = false;
    btn.addEventListener('click', () => {{ touched = true; set(!fig.classList.contains('is-apart')); }});
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (!still && 'IntersectionObserver' in window) {{
      fig.classList.add('is-waiting');
      const io = new IntersectionObserver((entries) => {{
        if (!entries.some((e) => e.isIntersecting)) return;
        io.disconnect();
        fig.classList.remove('is-waiting');
        fig.classList.add('is-drawing');
        setTimeout(() => {{ if (!touched) set(true); }}, 3400);
      }}, {{ threshold: 0.35 }});
      io.observe(fig);
    }}
  }}
</script>
'''
OUT.write_text(astro)
print('wrote', OUT, len(astro) // 1024, 'KB; viewBox', f(X0), f(W), 'dx', {k: round(v, 1) for k, v in dx.items()})
