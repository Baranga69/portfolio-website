"""Generate src/components/BenchSketch.astro: the workbench line sketch under the
hero intro. Every stroked element gets pathLength="1" so CSS can draw it with a
dash offset; groups carry --d (start time) and elements --k (order within the
group), so the scene builds itself back to front. Run:
    python3 scripts/make-bench-sketch.py
Classes: o = outline ink, a = purple accent, f = paper fill (occludes what is
behind it), r = light ray, dot = filled dot (fades rather than draws).
Groups given an href become links to the build they belong to (the monitors,
the printer, the rework station, the power supply). The cats breathe and flick
their tails (classes cat-breathe, cat-tail; motion in global.css)."""

groups = []
def g(delay, items, cls='', href=None, label=None):
    groups.append((delay, items, cls, href, label))

def first_x(el):
    """The first x coordinate in an element, to split a group left from right."""
    import re
    m = re.search(r'(?:\bx|\bcx)="([\d.]+)"|\bd="M\s*([\d.]+)', el)
    return float(m.group(1) or m.group(2))

# 1. floor, desk, legs, under-desk drawers
g(0.2, [
    '<path class="o" d="M0 402 H640"/>',
    '<rect class="o" x="90" y="250" width="540" height="9" rx="1"/>',
    '<rect x="104" y="259" width="10" height="143"/>',
    '<rect x="606" y="259" width="10" height="143"/>',
    '<rect x="520" y="259" width="86" height="72"/>',
    '<path d="M520 295 H606"/>', '<path d="M556 276 H570"/>', '<path d="M556 312 H570"/>',
    '<path d="M150 254 h60 M260 255 h90 M470 254 h40"/>',
    '<rect x="214" y="268" width="70" height="10" rx="2"/>',
    '<path d="M224 271 v4 M236 271 v4 M248 271 v4 M260 271 v4 M272 271 v4"/>',
    '<path class="a" d="M281 273 h3"/>',
])
# 2. wall shelf, brackets, pegboard with tools
peg = ['<rect class="o" x="312" y="16" width="150" height="94" rx="2"/>']
for row in range(6):
    for col in range(11):
        peg.append(f'<circle class="dot" cx="{322 + col * 13}" cy="{26 + row * 15}" r="1"/>')
peg += [
    '<path d="M330 30 L326 64 M338 30 L342 64 M326 64 L322 76 M342 64 L346 76"/>',            # pliers
    '<path d="M364 30 L360 58 M370 30 L374 58 M360 58 L366 70 L374 58"/>',                    # cutters
    '<path d="M396 28 V48 M392 48 H400 V78 H392 Z"/>',                                         # screwdriver
    '<circle cx="428" cy="46" r="13"/>', '<circle cx="428" cy="46" r="5"/>',                    # wire coil
    '<path class="a" d="M441 46 C450 60 446 76 452 92"/>',                                     # wire end
    '<path d="M334 26 v4 M366 26 v4 M396 24 v4 M428 30 v3"/>',                                 # hooks
    '<rect class="o" x="404" y="62" width="22" height="34" rx="3"/>',                          # multimeter
    '<rect x="408" y="66" width="14" height="8" rx="1"/>', '<circle cx="415" cy="84" r="5"/>',
    '<path d="M415 84 l3 -3"/>', '<path class="a" d="M410 96 C406 104 404 106 404 110 M420 96 C424 104 428 104 430 110"/>',
]
g(0.6, ['<rect class="o" x="100" y="118" width="200" height="5" rx="1"/>',
        '<path d="M122 123 V140 L138 123"/>', '<path d="M278 123 V140 L262 123"/>'] + peg)
# 3. parts drawers on the shelf, spools beside them
dr = ['<rect class="o" x="110" y="46" width="112" height="72" rx="2"/>']
for x in (132, 154, 176, 198): dr.append(f'<path d="M{x} 46 V118"/>')
for y in (60, 74, 88, 102): dr.append(f'<path d="M110 {y} H222"/>')
for c in range(5):
    for r in range(5):
        cx, cy = 121 + c * 22, 53 + r * 14
        dr.append(f'<path d="M{cx - 3} {cy + 2} H{cx + 3}"/>')
dr += ['<path class="o" d="M154 88 L150 96 V104 H180 V96 L176 88"/>',
       '<path d="M156 99 h4 l1 -2 l2 4 l2 -4 l1 2 h4 M166 101 h4 M172 98 v4 M175 98 v4"/>',
       '<rect x="115" y="62" width="6" height="3" rx=".5"/>', '<rect x="203" y="76" width="6" height="3" rx=".5"/>',
       '<circle cx="248" cy="104" r="13"/>', '<circle cx="248" cy="104" r="4"/>',
       '<circle class="o" cx="282" cy="102" r="15"/>', '<circle cx="282" cy="102" r="6"/>']
g(1.0, dr)
# 4. two monitors with work on screen
mon = []
for x0 in (286, 384):
    mon += [f'<rect class="o" x="{x0}" y="134" width="94" height="62" rx="3"/>',
            f'<rect x="{x0 + 5}" y="139" width="84" height="52" rx="1"/>',
            f'<rect x="{x0 + 45}" y="196" width="4" height="42"/>',
            f'<path d="M{x0 + 31} 250 L{x0 + 35} 238 H{x0 + 59} L{x0 + 63} 250"/>']
for i, w in enumerate((40, 56, 30, 48, 62, 26)):
    mon.append(f'<path d="M{297 + (i % 3) * 4} {147 + i * 7} h{w}"/>')
mon += ['<rect x="327" y="130" width="12" height="4" rx="2"/>', '<circle cx="333" cy="132" r=".8"/>',
        '<path class="a" d="M323 183 v6"/>',
        '<path d="M297 147 h-0 M301 182 h20 M326 182 h12"/>',
        '<path d="M333 238 C333 246 352 246 360 250"/>',
        '<circle cx="424" cy="160" r="2"/>', '<circle cx="438" cy="171" r="2"/>', '<circle cx="440" cy="157" r="1.5"/>',
        '<path d="M455 150 h20 M455 156 h14 M455 178 h18 M455 184 h10"/>',
        '<circle class="a" cx="431" cy="165" r="19"/>',
        '<path class="a" d="M418 158 H430 L436 152 H444 M420 170 H428 L434 176 H442 M431 146 V184"/>']
g(1.4, [m for m in mon if first_x(m) < 382], href='#tappi',
  label='The code on screen: Tappi, Caller ID and Expenses')
g(1.5, [m for m in mon if first_x(m) >= 382], href='#carrier',
  label='The board layout on screen: the gauge carrier board')
# 5. the 3D printer at the back right: a bed-slinger with spool on top
g(1.8, href='#parts', label='The 3D printer: printed replacement parts', items=[
    '<rect class="o" x="488" y="232" width="132" height="18" rx="3"/>',
    '<rect x="496" y="224" width="108" height="6" rx="1"/>',
    '<rect class="o" x="494" y="98" width="12" height="134" rx="1"/>',
    '<rect x="506" y="174" width="110" height="8" rx="1"/>',
    '<rect class="o" x="560" y="162" width="22" height="30" rx="3"/>',
    '<path d="M571 192 V199"/>',
    '<rect class="a" x="530" y="212" width="28" height="12" rx="3"/>',
    '<path d="M500 104 V228"/>', '<path d="M497 110 h6 M497 124 h6 M497 138 h6 M497 152 h6 M497 166 h6"/>',
    '<path d="M510 178 H612"/>', '<path d="M566 170 h10 M566 176 h10"/>',
    '<rect x="586" y="236" width="24" height="10" rx="1"/>', '<path class="a" d="M590 241 h10"/>',
    '<path d="M500 236 H580"/>',
    '<path d="M582 168 C606 140 566 92 506 102"/>',
    '<circle cx="498" cy="243" r="2"/>', '<circle cx="608" cy="227" r="1.5"/>',
    '<path d="M500 98 V92 L514 80"/>',
    '<path class="a" d="M524 94 C548 112 584 124 572 162"/>',
])
# the spool: an Easter egg, turning slowly once the sketch is finished
g(1.9, [
    '<circle class="o" cx="514" cy="80" r="17"/>', '<circle cx="514" cy="80" r="13"/>', '<circle cx="514" cy="80" r="5"/>',
    '<path d="M514 75 V67 M518.3 82.5 L525.3 86.5 M509.7 82.5 L502.7 86.5"/>',
    '<circle class="a" cx="514" cy="65" r="1.2"/>',
], cls='spool', href='#parts', label='The 3D printer: printed replacement parts')
# 6. rework station: soldering iron + hot-air combo, iron in its spiral stand
g(2.2, href='#carrier', label='The rework station: the gauge carrier board', items=[
    '<rect class="o" x="96" y="206" width="84" height="44" rx="3"/>',
    '<rect x="102" y="212" width="32" height="12" rx="1"/>', '<rect x="140" y="212" width="32" height="12" rx="1"/>',
    '<path class="a" d="M107 218 h8 M118 218 h10 M145 218 h10 M158 218 h8"/>',
    '<circle cx="114" cy="237" r="5"/>', '<circle cx="152" cy="237" r="5"/>',
    '<rect x="166" y="232" width="8" height="10" rx="1"/>',
    '<rect class="o" x="100" y="192" width="54" height="11" rx="5"/>',
    '<rect x="154" y="194" width="26" height="7" rx="2"/>', '<rect x="180" y="195" width="8" height="5" rx="1"/>',
    '<path d="M100 197 C84 197 84 230 96 232"/>',
    '<rect x="184" y="244" width="30" height="6" rx="3"/>',
    '<path d="M196 244 l7 -6 l-5 -2 l7 -6 l-5 -2 l7 -6 l-5 -2 l7 -6"/>',
    '<path d="M201 240 L205 214"/>',
    '<path class="o" d="M202 214 L206 190 L213 191 L210 215 Z"/>',
    '<path d="M209 190 C214 166 186 160 176 206"/>',
    '<circle class="a" cx="200" cy="243" r="2"/>',
    '<path d="M102 228 h4 M102 231 h4 M102 234 h4 M164 245 h10"/>',
    '<circle cx="128" cy="242" r="2"/>', '<circle cx="136" cy="242" r="2"/>', '<circle cx="144" cy="242" r="2"/>',
    '<path d="M108 198 h30 M108 201 h30"/>', '<path d="M187 196 l4 -2 M187 199 l4 2"/>',
    '<rect x="186" y="237" width="12" height="6" rx="1"/>', '<path class="a" d="M188 240 c2 -2 4 2 6 0 s3 -1 3 0"/>',
])
# 7. bench power supply with leads to a board on the desk
g(2.6, href='#gauge', label='The bench power supply: the digital gauge on the bench', items=[
    '<rect class="o" x="220" y="208" width="62" height="42" rx="3"/>',
    '<rect x="226" y="214" width="22" height="11" rx="1"/>', '<rect x="254" y="214" width="22" height="11" rx="1"/>',
    '<path class="a" d="M230 219 h14 M258 219 h14"/>',
    '<circle cx="237" cy="235" r="5"/>', '<circle cx="265" cy="235" r="5"/>',
    '<circle cx="230" cy="245" r="2"/>', '<circle cx="272" cy="245" r="2"/>',
    '<path d="M230 247 C230 268 250 268 254 248"/>',
    '<path class="a" d="M272 247 C274 264 262 262 266 248"/>',
    '<rect class="o" x="248" y="244" width="34" height="6" rx="1"/>',
    '<rect x="258" y="245" width="8" height="4"/>', '<circle cx="252" cy="247" r=".8"/>', '<circle cx="278" cy="247" r=".8"/>',
    '<path d="M244 245 h6 M224 211 h6 M234 211 h6 M244 211 h6 M254 211 h6 M264 211 h6"/>',
    '<path d="M235 235 l2 -3 M263 235 l3 2"/>',
    '<path d="M236 242 v4 M268 242 v4 M266 244 h4"/>',
])
# 8. clutter: keyboard, mouse, mug, box and cable under the bench
g(3.0, [
    '<rect x="330" y="243" width="98" height="7" rx="2"/>', '<path d="M336 246 H422"/>',
    '<rect x="436" y="244" width="10" height="6" rx="3"/>',
    '<rect class="o" x="452" y="228" width="16" height="22" rx="2"/>',
    '<path d="M468 233 C476 233 476 245 468 245"/>',
    '<path d="M457 222 c-3 -4 3 -6 0 -10 M463 222 c-3 -4 3 -6 0 -10"/>',
    '<rect x="132" y="350" width="72" height="52" rx="2"/>', '<path d="M132 362 H204"/>',
    '<path d="M240 278 C236 320 258 350 250 383 M259 393 C290 400 312 401 336 401"/>',
    '<circle cx="250" cy="392" r="9"/>', '<circle cx="250" cy="392" r="3"/>',
    '<rect x="424" y="372" width="78" height="30" rx="2"/>', '<path d="M424 382 H502 M452 372 V366 H474 V372"/>',
    '<path d="M300 249 L324 245 M300 249 L324 248"/>',
    '<circle cx="292" cy="248" r="1.2"/>', '<circle cx="288" cy="246" r="1.2"/>',
    '<circle cx="482" cy="242" r="8"/>', '<circle cx="482" cy="242" r="3"/>',
    '<rect x="116" y="34" width="30" height="12" rx="1"/>', '<rect x="150" y="38" width="26" height="8" rx="1"/>',
    '<rect class="a" x="290" y="127" width="10" height="10" rx="1" transform="rotate(-8 295 132)"/>',
    '<rect class="a" x="458" y="128" width="10" height="10" rx="1" transform="rotate(6 463 133)"/>',
    '<rect x="548" y="18" width="62" height="46" rx="1"/>',
    '<path d="M556 28 h30 M556 36 h44 M556 44 h22 M584 44 h16 M556 52 h38"/>',
    '<circle class="a" cx="579" cy="18" r="2.5"/>',
    '<path d="M333 238 C326 228 316 230 312 222 M431 238 C440 230 452 236 456 226"/>',
])
# 9. studio light on a tripod, lighting the bench
g(3.4, [
    '<path d="M44 302 L20 402 M44 302 L68 402 M44 302 V402"/>',
    '<path class="o" d="M44 302 V84"/>',
    '<path d="M44 84 L58 78"/>',
    '<path class="o" d="M28 38 L72 52 L72 104 L28 118 Z"/>',
    '<path d="M34 47 L66 57 L66 99 L34 109 Z"/>',
    '<path d="M50 52 V104 M34 78 L66 78"/>',
    '<circle cx="44" cy="150" r="3"/>', '<path d="M41 150 h-5"/>',
    '<path d="M47 90 C52 160 46 240 50 330 C52 370 70 390 88 402"/>',
    '<path class="r" d="M74 82 L118 186"/>', '<path class="r" d="M74 92 L150 190"/>',
    '<path class="r" d="M74 100 L196 200"/>',
])
# 10. me, back to the room, in the chair
g(3.8, [
    '<path class="o f" d="M352 300 C350 258 356 222 368 212 L396 212 C408 222 414 258 412 300 Z"/>',
    '<path d="M362 224 C344 232 340 244 350 250"/>', '<path d="M402 224 C420 232 424 244 414 250"/>',
    '<path d="M377 204 V212 M387 204 V212"/>',
    '<circle class="o f" cx="382" cy="190" r="15"/>',
    '<path class="o" d="M368 186 C370 171 395 170 397 186"/>',
    '<path d="M366 190 h-2 M398 190 h2"/>',
    '<path class="a" d="M366 196 C362 172 402 172 398 196"/>',
    '<rect class="a" x="362" y="190" width="5" height="10" rx="2"/>', '<rect class="a" x="397" y="190" width="5" height="10" rx="2"/>',
    '<path d="M372 230 C376 250 374 270 370 286 M394 232 C392 254 396 272 398 286"/>',
    '<path d="M414 250 C424 250 432 248 438 246"/>',
    '<rect class="o f" x="350" y="284" width="64" height="54" rx="12"/>',
    '<path d="M360 300 H404"/>',
    '<rect x="378" y="338" width="8" height="34" rx="1"/>',
    '<path d="M382 372 L344 392 M382 372 L420 392 M382 372 V394"/>',
    '<circle cx="344" cy="396" r="4"/>', '<circle cx="420" cy="396" r="4"/>', '<circle cx="382" cy="398" r="4"/>',
])

# 11. the cats (one in the box under the bench, one sitting by the drawers)
#     and the poster on the wall
g(4.4, [
    '<circle class="o f" cx="168" cy="341" r="10"/>',
    '<path class="o f" d="M160 336 L160 325 L166 332 Z"/>', '<path class="o f" d="M170 332 L176 325 L176 336 Z"/>',
    '<path d="M163 342 q2 1.5 4 0 M170 342 q2 1.5 4 0"/>',
    '<path d="M168 345 v1.5 M156 344 h-6 M156 347 l-5 2 M180 344 h6 M180 347 l5 2"/>',
], cls='cat-breathe')
g(4.5, [
    '<path class="o f" d="M156 350 c0 -4 7 -4 7 0 M173 350 c0 -4 7 -4 7 0"/>',
    '<path class="o f" d="M546 402 C538 382 542 362 556 354 C570 362 574 382 566 402 Z"/>',
    '<circle class="o f" cx="556" cy="346" r="9"/>',
    '<path class="o f" d="M548 342 L548 331 L554 338 Z"/>', '<path class="o f" d="M558 338 L564 331 L564 342 Z"/>',
    '<path d="M552 345 h1.5 M559 345 h1.5 M556 349 v1.5 M545 348 h-6 M567 348 h6"/>',
    '<path d="M552 392 v10 M560 392 v10"/>',
])
g(4.7, ['<path class="o" d="M566 400 C582 400 588 386 580 378"/>'], cls='cat-tail')
g(4.8, [
    '<rect class="o" x="470" y="14" width="70" height="44" rx="1"/>',
    '<circle class="a" cx="505" cy="14" r="2"/>',
    '<text class="t" x="478" y="30">Fur</text>',
    '<text class="t" x="478" y="42">friendly</text>',
    '<circle class="dot a-dot" cx="526" cy="47" r="3"/>',
    '<circle class="dot a-dot" cx="520" cy="41" r="1.6"/>', '<circle class="dot a-dot" cx="525" cy="39" r="1.6"/>',
    '<circle class="dot a-dot" cx="530" cy="40" r="1.6"/>', '<circle class="dot a-dot" cx="533" cy="45" r="1.6"/>',
])

out = []
for d, items, cls, href, label in groups:
    c = f' class="{cls}"' if cls else ''
    if href:
        out.append(f'  <a class="hot" href="{href}" aria-label="{label}"><title>{label}</title>')
    out.append(f'  <g{c} style="--d:{d}s">')
    for k, el in enumerate(items):
        tag = el.replace('<', '', 1)
        name = tag.split(' ', 1)[0]
        extra = f' style="--k:{k}"'
        if 'class="dot"' not in el and 'class="t"' not in el:
            extra = ' pathLength="1"' + extra
        out.append('    <' + name + extra + ' ' + tag.split(' ', 1)[1])
    out.append('  </g>')
    if href:
        out.append('  </a>')

astro = f"""---
/* The workbench, drawn in lines: rework station (iron + hot air), bench power
   supply, parts drawers, the 3D printer at the back, two monitors, a studio
   light on a tripod, Keith with his back to the room, his two cats, and a
   "Fur friendly" poster on the wall. Generated by
   scripts/make-bench-sketch.py; edit the script, not this file. The draw-in
   animation lives in global.css (.bench). */
---

<svg class="bench" viewBox="0 0 640 410" role="group" aria-label="Line sketch of my workbench: a soldering and hot-air rework station, a bench power supply, parts drawers on a shelf, a 3D printer at the back, two monitors, a studio light on a tripod, me at the bench with my back turned, my two cats, and a poster on the wall that says Fur friendly">
{chr(10).join(out)}
</svg>
"""
open('src/components/BenchSketch.astro', 'w').write(astro)
print('wrote src/components/BenchSketch.astro', sum(len(x[1]) for x in groups), 'elements')
