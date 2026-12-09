#!/usr/bin/env python3
"""Write src/components/PodBlueprint.astro from parts.json (made by make.py).

The drawing is an isometric half section: the near half of the ring, can and
cover is cut away and the cut faces hatched; boards and fasteners stay whole.
Every part is one group drawn at its assembled position; taking it apart
moves each group along the pod's axis (a fixed 2D vector on the sheet).

Painter's order. Taken apart, parts are drawn back to front along the axis,
which is exact for parts separated along it. Assembled, the bolt and insert
in the section plane stick out of the cut face, so they are drawn after the
cover and can; the page script moves them between the two orders as they
clear. Fasteners that sat in the cut-away half only show while apart.
Separate from make.py so the layout can change without the STLs.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = json.loads((ROOT / 'scripts/pod-blueprint/parts.json').read_text())
P, AX, EX, BOSS = D['parts'], D['axis'], D['explode'], D['boss']
OUT = ROOT / 'src/components/PodBlueprint.astro'


def f(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def kind(n):
    return n.split('_')[0]


def off(n):
    e = EX[kind(n)]
    return e * AX[0], e * AX[1]


# Only the section-plane bolt and insert differ between the two orders.
ORDER_TOGETHER = ['bolt_far', 'bolt_near', 'cover', 'insert_far', 'insert_near', 'can',
                  'insert_plane', 'bolt_plane', 'carrier', 'display', 'ring']
ORDER_APART = ['bolt_far', 'bolt_plane', 'bolt_near', 'cover', 'insert_far', 'insert_plane', 'insert_near',
               'can', 'carrier', 'display', 'ring']
BOUGHT = ('display', 'bolt', 'insert')
TARGETS = {'display': 'The display: why this one', 'carrier': 'The carrier board: see it assembled'}
HATCH = {'ring': 'h1', 'can': 'h2', 'cover': 'h1'}

groups = []
for n in ORDER_TOGETHER:
    p = P[n]
    tx, ty = off(n)
    cls = f'bp-part bp-{kind(n)}' + (' bp-near' if n.endswith('_near') else '')
    line_cls = 'bp-line' + (' bp-bought' if kind(n) in BOUGHT else '')
    body = f'<path class="bp-fill {line_cls}" d="{p["fill"]}"/><path class="{line_cls}" d="{p["lines"]}"/>'
    if p['section']:
        body += f'<path class="bp-cut" fill="url(#bp-{HATCH[n]})" d="{p["section"]}"/>'
    target = TARGETS.get(n)
    extra = (f' tabindex="0" role="button" aria-label="{target}"' if target else '')
    if target:
        cls += ' bp-target'
    groups.append(f'<g class="{cls}" data-part="{n}" style="--tx:{f(tx)}px;--ty:{f(ty)}px"{extra}>{body}</g>')

# Extents, assembled and apart.
xs, ys = [], []
for n, p in P.items():
    x0, y0, x1, y1 = p['bounds']
    tx, ty = off(n)
    xs += [x0, x1, x0 + tx, x1 + tx]
    ys += [y0, y1, y0 + ty, y1 + ty]

# Balloons sit on two lines parallel to the axis, above and below it.
nx, ny = AX[1], -AX[0]           # perpendicular to the axis on the sheet
if ny > 0:
    nx, ny = -nx, -ny            # make it point up the sheet


def dist(pt):
    return pt[0] * nx + pt[1] * ny


tops = [dist((P[n]['top'][0] + off(n)[0], P[n]['top'][1] + off(n)[1])) for n in P]
bots = [dist((P[n]['bot'][0] + off(n)[0], P[n]['bot'][1] + off(n)[1])) for n in P]
UP, DOWN = max(tops) + 9, min(bots) - 9
callouts = [(1, 'ring', 'top'), (2, 'display', 'bot'), (3, 'carrier', 'top'), (4, 'can', 'bot'),
            (5, 'insert_plane', 'top'), (6, 'cover', 'bot'), (7, 'bolt_plane', 'top')]
bl = []
for num, n, side in callouts:
    ax_, ay_ = P[n][side]
    tx, ty = off(n)
    x, y = ax_ + tx, ay_ + ty
    d = dist((x, y))
    target = UP if side == 'top' else DOWN
    bx, by = x + nx * (target - d), y + ny * (target - d)
    s = 1 if side == 'top' else -1
    ex, ey = bx - nx * 3.4 * s, by - ny * 3.4 * s
    xs += [bx - 4, bx + 4]
    ys += [by - 4, by + 4]
    bl.append(f'<path class="bp-leader" d="M{f(ex)} {f(ey)}L{f(x)} {f(y)}"/><circle class="bp-dot" cx="{f(x)}" cy="{f(y)}" r=".55"/>'
              f'<circle class="bp-balloon" cx="{f(bx)}" cy="{f(by)}" r="3.4"/>'
              f'<text class="bp-num" x="{f(bx)}" y="{f(by + 1.25)}" text-anchor="middle">{num}</text>')
balloons = '<g class="bp-balloons">' + ''.join(bl) + '</g>'

# Centre lines: the axis, and the bolt line through the section-plane boss.
front, back = EX['ring'] + 8, EX['bolt'] - 34.6 - 8
centre = (f'<path class="bp-centre" d="M{f(front * AX[0])} {f(front * AX[1])}L{f(back * AX[0])} {f(back * AX[1])}"/>'
          f'<path class="bp-centre bp-apart-only" d="M{f(BOSS[0] - 22 * AX[0])} {f(BOSS[1] - 22 * AX[1])}'
          f'L{f(BOSS[0] + back * AX[0])} {f(BOSS[1] + back * AX[1])}"/>')

X0, X1, Y0, Y1 = min(xs) - 4, max(xs) + 4, min(ys) - 4, max(ys) + 4
defs = ('<defs>'
        '<pattern id="bp-h1" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<path class="bp-hatch" d="M0 0V1.1"/></pattern>'
        '<pattern id="bp-h2" width="1.1" height="1.1" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">'
        '<path class="bp-hatch" d="M0 0V1.1"/></pattern>'
        '</defs>')
svg = (f'<svg class="pod__svg" viewBox="{f(X0)} {f(Y0)} {f(X1 - X0)} {f(Y1 - Y0)}" role="img" aria-labelledby="pod-title pod-desc">'
       '<title id="pod-title">Gauge pod, isometric half section</title>'
       '<desc id="pod-desc">A three-quarter view of the gauge pod with the half nearest you cut away. From the front: '
       'the ring, the display board, the carrier board and the can, then three heat-set inserts in the can\'s bosses, '
       'the cover, and three M3 bolts that hold the cover on.</desc>'
       + defs + f'<g class="bp-parts">{"".join(groups)}</g>' + centre + balloons + '</svg>')

B = json.loads((ROOT / 'scripts/carrier-assembly/board.json').read_text())
bx0, by0, bx1, by1 = B['bounds']
LIFT = 16  # mm each component drops from
lx, ly = B['lift'][0] * LIFT, B['lift'][1] * LIFT
step_of = {r: i for i, st in enumerate(B['steps']) for r in st['refs']}
nth = {r: j for st in B['steps'] for j, r in enumerate(st['refs'])}
comps = []
for k in B['order']:
    p = B['parts'][k]
    if k not in step_of:
        continue
    comps.append(f'<g class="cb-part" data-ref="{k}" data-step="{step_of[k]}" style="--lx:{f(lx)}px;--ly:{f(ly)}px;--d:{nth[k] * 0.12:.2f}s">'
                 f'<path class="bp-fill bp-line" d="{p["fill"]}"/><path class="bp-line" d="{p["lines"]}"/></g>')
board_svg = (f'<svg class="pod__board" viewBox="{f(bx0 - 2)} {f(by0 - 2)} {f(bx1 - bx0 + 4)} {f(by1 - by0 + 4)}" '
             'role="img" aria-labelledby="cb-title">'
             '<title id="cb-title">The carrier board, assembled part by part</title>'
             f'<g class="cb-bare"><path class="bp-fill" d="{B["board"]["fill"]}"/><path class="bp-line" d="{B["board"]["lines"]}"/>'
             f'<path class="cb-copper" d="{B["copper"]}"/><path class="cb-silk" d="{B["silk"]}"/></g>'
             + ''.join(comps) + '</svg>')
steps_li = ''.join(f'<li data-step="{i}"><b>{st["title"]}</b>: {st["text"]}</li>' for i, st in enumerate(B['steps']))

parts_list = [
    ('Ring', 'the bezel. It screws onto the can\'s thread and holds the screen in.'),
    ('Display', 'Waveshare\'s ESP32-S3 board with the 1.75-inch AMOLED. Bought.'),
    ('Carrier board', 'mine, version 1, above.'),
    ('Can', 'the body, sized to drop into a 52 mm gauge pod: 51.8 mm across, 42.5 mm deep with the cover on.'),
    ('M3 heat-set inserts, three', 'melted into the can\'s bosses.'),
    ('Cover', 'closes the back.'),
    ('M3 bolts, three', 'through the cover into the inserts.'),
]
li = ''.join(f'<li><b>{t}</b>: {d}</li>' for t, d in parts_list)

astro = f'''---
/* The gauge pod, v16, as an exploded isometric half section. Generated by
   scripts/pod-blueprint/emit.py from Keith's STLs (via make.py): do not edit
   by hand. "Take it apart" slides each part along the axis (the order is set
   by transition delays in global.css, .pod); the script below swaps the
   section-plane bolt and insert between two drawing orders as they clear.
   When the drawing first scrolls into view a scan line prints it across the
   sheet, the hatching fades in, and it comes apart once by itself. */
---

<figure class="pod">
  <div class="pod__sheet">
    {svg}
    {board_svg}
    <span class="pod__scan" aria-hidden="true"></span>
    <div class="pod__card" id="pod-card" role="dialog" aria-labelledby="pod-card-h" hidden>
      <h4 id="pod-card-h">The display</h4>
      <p class="pod__card-what">Waveshare's ESP32-S3 board with a 1.75-inch round AMOLED, 466 × 466, driven by a CO5300.</p>
      <p class="pod__card-why">Why I chose it:</p>
      <ul>
        <li>AMOLED, for true blacks at night.</li>
        <li>About 48 mm across, the size that works best in a 52 mm gauge pod.</li>
        <li>A QSPI interface to the panel.</li>
        <li>Wi-Fi and Bluetooth LE on the ESP32-S3 itself.</li>
      </ul>
      <button class="pod__card-close" type="button">Close</button>
    </div>
  </div>
  <div class="pod__bar">
    <button class="pod__toggle" type="button" aria-pressed="false" hidden>Take it apart</button>
    <button class="pod__back" type="button" hidden>Back to the pod</button>
    <button class="pod__again" type="button" hidden>Assemble it again</button>
    <p class="pod__hint" hidden>Select the screen or the carrier board for a closer look.</p>
  </div>
  <ol class="pod__steps" hidden>{steps_li}</ol>
  <figcaption>
    <ol class="pod__parts">{li}</ol>
    <p>Drawn from the version 16 CAD files: an isometric half section with the near half cut away, fasteners and
    boards left whole as a drafter would. Bought parts are drawn fainter. Where the boards sit inside the can is
    approximate.</p>
  </figcaption>
</figure>

<script>
  const fig = document.querySelector<HTMLElement>('.pod');
  const btn = fig?.querySelector<HTMLButtonElement>('.pod__toggle');
  const layer = fig?.querySelector<SVGGElement>('.bp-parts');
  if (fig && btn && layer) {{
    btn.hidden = false;
    const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
    const together = {json.dumps(ORDER_TOGETHER)};
    const apart = {json.dumps(ORDER_APART)};
    const byName = new Map<string, Element>();
    layer.querySelectorAll('[data-part]').forEach((g) => byName.set(g.getAttribute('data-part')!, g));
    let timers: number[] = [];
    const order = (names: string[]) => names.forEach((n) => layer.appendChild(byName.get(n)!));
    // Move one part to where it belongs in `names`, leaving the others alone.
    const place = (part: string, names: string[]) => {{
      const next = names.slice(names.indexOf(part) + 1).map((n) => byName.get(n)!)[0];
      layer.insertBefore(byName.get(part)!, next ?? null);
    }};
    const set = (isApart: boolean) => {{
      timers.forEach(clearTimeout);
      timers = [];
      fig.classList.toggle('is-apart', isApart);
      btn.setAttribute('aria-pressed', String(isApart));
      btn.textContent = isApart ? 'Put it back together' : 'Take it apart';
      if (still) return order(isApart ? apart : together);
      // Section-plane bolt and insert: behind the cover and can once clear of them,
      // in front again once seated. Times match the delays in global.css.
      const steps: [string, number][] = isApart
        ? [['bolt_plane', 600], ['insert_plane', 1100]]
        : [['insert_plane', 1650], ['bolt_plane', 2100]];
      for (const [part, ms] of steps) {{
        timers.push(window.setTimeout(() => place(part, isApart ? apart : together), ms));
      }}
    }};
    let touched = false;
    btn.addEventListener('click', () => {{ touched = true; set(!fig.classList.contains('is-apart')); }});

    // The screen: a card beside it.
    const sheet = fig.querySelector<HTMLElement>('.pod__sheet')!;
    const card = fig.querySelector<HTMLElement>('.pod__card')!;
    const hint = fig.querySelector<HTMLElement>('.pod__hint')!;
    hint.hidden = false;
    const display = byName.get('display') as SVGGElement;
    const carrier = byName.get('carrier') as SVGGElement;
    const closeCard = (focusBack = true) => {{
      if (card.hidden) return;
      card.hidden = true;
      if (focusBack) display.focus();
    }};
    const openCard = () => {{
      touched = true;
      const s = sheet.getBoundingClientRect();
      const r = display.getBoundingClientRect();
      card.hidden = false;
      const wide = s.width > 560;
      if (wide) {{
        const right = r.right - s.left + 12;
        const left = right + card.offsetWidth > s.width ? Math.max(8, r.left - s.left - card.offsetWidth - 12) : right;
        card.style.left = `${{left}}px`;
        card.style.top = `${{Math.max(8, Math.min(r.top - s.top, s.height - card.offsetHeight - 8))}}px`;
      }} else {{
        card.style.left = '';
        card.style.top = '';
      }}
      card.querySelector<HTMLButtonElement>('.pod__card-close')!.focus();
    }};
    const activate = (el: Element, fn: () => void) => {{
      el.addEventListener('click', (e) => {{ e.stopPropagation(); fn(); }});
      el.addEventListener('keydown', (e) => {{
        const k = (e as KeyboardEvent).key;
        if (k === 'Enter' || k === ' ') {{ e.preventDefault(); fn(); }}
      }});
    }};
    activate(display, openCard);
    card.querySelector('.pod__card-close')!.addEventListener('click', () => closeCard());
    card.addEventListener('click', (e) => e.stopPropagation());
    sheet.addEventListener('click', () => closeCard(false));
    fig.addEventListener('keydown', (e) => {{ if (e.key === 'Escape') {{ closeCard(); if (fig.classList.contains('is-board')) closeBoard(); }} }});

    // The carrier board: zoom in on it, then build it part by part.
    const podSvg = fig.querySelector<SVGSVGElement>('.pod__svg')!;
    const boardSvg = fig.querySelector<SVGSVGElement>('.pod__board')!;
    const back = fig.querySelector<HTMLButtonElement>('.pod__back')!;
    const again = fig.querySelector<HTMLButtonElement>('.pod__again')!;
    const stepsList = fig.querySelector<HTMLOListElement>('.pod__steps')!;
    const comps = Array.from(boardSvg.querySelectorAll<SVGGElement>('.cb-part'));
    const nSteps = stepsList.children.length;
    let boardTimers: number[] = [];
    const showStep = (i: number) => {{
      Array.from(stepsList.children).forEach((li, j) => li.classList.toggle('is-now', j === i));
      comps.forEach((c) => {{
        const st = Number(c.dataset.step);
        c.classList.toggle('is-placed', st <= i);
        c.classList.toggle('is-hot', st === i);
      }});
    }};
    const build = () => {{
      boardTimers.forEach(clearTimeout);
      boardTimers = [];
      if (still) {{ showStep(nSteps - 1); comps.forEach((c) => c.classList.remove('is-hot')); return; }}
      showStep(-1);
      boardSvg.classList.remove('is-printed');
      void boardSvg.getBoundingClientRect();
      boardSvg.classList.add('is-printed');
      for (let i = 0; i < nSteps; i++) boardTimers.push(window.setTimeout(() => showStep(i), 1500 + i * 1900));
      boardTimers.push(window.setTimeout(() => {{
        comps.forEach((c) => c.classList.remove('is-hot'));
        Array.from(stepsList.children).forEach((li) => li.classList.remove('is-now'));
      }}, 1500 + nSteps * 1900));
    }};
    const openBoard = () => {{
      touched = true;
      closeCard(false);
      timers.forEach(clearTimeout);
      const s = sheet.getBoundingClientRect();
      const r = carrier.getBoundingClientRect();
      podSvg.style.transformOrigin = `${{r.left + r.width / 2 - s.left}}px ${{r.top + r.height / 2 - s.top}}px`;
      fig.classList.add('is-board');
      btn.hidden = true; hint.hidden = true;
      back.hidden = false; again.hidden = false; stepsList.hidden = false;
      build();
      back.focus();
    }};
    const closeBoard = () => {{
      boardTimers.forEach(clearTimeout);
      fig.classList.remove('is-board');
      back.hidden = true; again.hidden = true; stepsList.hidden = true;
      btn.hidden = false; hint.hidden = false;
      carrier.focus();
    }};
    activate(carrier, openBoard);
    back.addEventListener('click', closeBoard);
    again.addEventListener('click', build);
    if (!still && 'IntersectionObserver' in window) {{
      fig.classList.add('is-waiting');
      const io = new IntersectionObserver((entries) => {{
        if (!entries.some((e) => e.isIntersecting)) return;
        io.disconnect();
        fig.classList.remove('is-waiting');
        fig.classList.add('is-drawing');
        window.setTimeout(() => {{ if (!touched) set(true); }}, 3400);
      }}, {{ threshold: 0.35 }});
      io.observe(fig);
    }}
  }}
</script>
'''
OUT.write_text(astro)
print('wrote', OUT, len(astro) // 1024, 'KB; sheet', f(X1 - X0), 'x', f(Y1 - Y0))
