"""Generate src/assets/pcb-bg.svg: a seamless 640 px tile of faint PCB artwork
(45-degree traces, vias, SOIC/QFN footprints, 0603 pads, a header row) for the
page background. Traces that leave one edge re-enter at the same point on the
opposite edge, so the tile repeats without seams. Run: python3 scripts/make-pcb-background.py"""
import sys
S = 640
# Light tile by default; `--dark` writes the night-mode tile (pale ink, dark drill holes).
DARK = '--dark' in sys.argv
INK = '#E7E9E4' if DARK else '#1C2226'
HOLE = '#121418' if DARK else '#ECEEEA'
traces = [
    # three-trace bus wrapping left-right
    [(0, 96), (176, 96), (216, 136), (384, 136), (424, 96), (640, 96)],
    [(0, 110), (170, 110), (210, 150), (390, 150), (430, 110), (640, 110)],
    [(0, 124), (164, 124), (204, 164), (396, 164), (436, 124), (640, 124)],
    # vertical trace wrapping top-bottom
    [(300, 0), (300, 64), (316, 80), (316, 96)],
    [(316, 164), (316, 230), (346, 260), (346, 410), (300, 456), (300, 640)],
    # QFN fan-out
    [(158, 330), (100, 330), (60, 290), (60, 230)],
    [(158, 342), (90, 342), (40, 392), (40, 520), (70, 550)],
    [(196, 312), (196, 260), (236, 220), (280, 220)],
    [(214, 360), (262, 360), (290, 388), (290, 420)],
    # SOIC-8 to header and bus
    [(462, 262), (440, 262), (420, 242), (420, 190)],
    [(530, 274), (560, 274), (600, 314), (600, 470), (560, 510), (520, 510), (510, 520), (510, 552)],
    [(530, 286), (548, 286), (580, 318), (580, 450), (470, 450), (450, 470), (450, 552)],
    # short stubs to 0603 pads
    [(110, 470), (150, 470), (170, 490), (230, 490)],
    [(390, 330), (430, 330), (450, 350)],
    [(520, 40), (560, 40), (590, 70), (590, 96)],
]
vias = [(60, 230), (70, 550), (280, 220), (290, 420), (420, 190), (316, 96), (590, 96),
        (110, 470), (390, 330), (520, 40), (210, 600), (470, 380)]
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">',
       f'<g fill="none" stroke="{INK}" stroke-opacity=".06" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">']
for t in traces:
    out.append('<polyline points="' + ' '.join(f'{x},{y}' for x, y in t) + '"/>')
out.append('</g>')
g = f'<g fill="{INK}" fill-opacity=".05">'
out.append(g)
# vias: ring drawn as a thick stroke circle
for x, y in vias:
    out.append(f'<circle cx="{x}" cy="{y}" r="5" fill="none" stroke="{INK}" stroke-opacity=".08" stroke-width="3"/>')
# QFN 48 x 48 at (152..216, 304..368)
out.append(f'<rect x="160" y="312" width="48" height="48" rx="2" fill="none" stroke="{INK}" stroke-opacity=".07" stroke-width="1.5"/>')
out.append('<rect x="172" y="324" width="24" height="24" rx="1"/>')
for i in range(5):
    o = 318 + i * 9
    out += [f'<rect x="152" y="{o}" width="7" height="4"/>', f'<rect x="209" y="{o}" width="7" height="4"/>',
            f'<rect x="{166 + i * 9}" y="304" width="4" height="7"/>',
            f'<rect x="{166 + i * 9}" y="361" width="4" height="7"/>']
# SOIC-8 at (470..522, 252..300)
out.append(f'<rect x="470" y="250" width="52" height="52" rx="2" fill="none" stroke="{INK}" stroke-opacity=".07" stroke-width="1.5"/>')
out.append('<circle cx="478" cy="258" r="2"/>')
for i in range(4):
    y = 256 + i * 12
    out += [f'<rect x="456" y="{y}" width="12" height="6" rx="1"/>', f'<rect x="524" y="{y}" width="12" height="6" rx="1"/>']
# 0603 pad pairs
for x, y, rot in [(230, 484, 0), (450, 346, 90), (120, 180, 0), (380, 560, 0), (560, 180, 90), (250, 40, 0)]:
    tr = f' transform="rotate({rot} {x + 9} {y + 6})"' if rot else ''
    out.append(f'<g{tr}><rect x="{x}" y="{y}" width="7" height="12" rx="1"/><rect x="{x + 13}" y="{y}" width="7" height="12" rx="1"/></g>')
# header row, round pads with drill
for i in range(6):
    x = 420 + i * 22
    out.append(f'<circle cx="{x}" cy="566" r="8"/><circle cx="{x}" cy="566" r="3.5" fill="{HOLE}" fill-opacity="1"/>')
out.append(f'<rect x="408" y="554" width="134" height="24" rx="2" fill="none" stroke="{INK}" stroke-opacity=".06" stroke-width="1.2"/>')
out.append('</g></svg>')
name = 'src/assets/pcb-bg-dark.svg' if DARK else 'src/assets/pcb-bg.svg'
open(name, 'w').write('\n'.join(out))
print('wrote', name)
