"""Generate src/components/BenchSketch.astro: the workbench line sketch under the
hero intro. Every stroked element gets pathLength="1" so CSS can draw it with a
dash offset; groups carry --d (start time) and elements --k (order within the
group), so the scene builds itself back to front. Run:
    python3 scripts/make-bench-sketch.py
Classes: o = outline ink, a = purple accent, f = paper fill (occludes what is
behind it), r = light ray, dot = filled dot (fades rather than draws)."""

groups = []
def g(delay, items): groups.append((delay, items))

# 1. floor, desk, legs, under-desk drawers
g(0.2, [
    '<path class="o" d="M0 402 H640"/>',
    '<rect class="o" x="90" y="250" width="540" height="9" rx="1"/>',
    '<rect x="104" y="259" width="10" height="143"/>',
    '<rect x="606" y="259" width="10" height="143"/>',
    '<rect x="520" y="259" width="86" height="72"/>',
    '<path d="M520 295 H606"/>', '<path d="M556 276 H570"/>', '<path d="M556 312 H570"/>',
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
dr += ['<circle cx="248" cy="104" r="13"/>', '<circle cx="248" cy="104" r="4"/>',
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
mon += ['<circle class="a" cx="431" cy="165" r="19"/>',
        '<path class="a" d="M418 158 H430 L436 152 H444 M420 170 H428 L434 176 H442 M431 146 V184"/>']
g(1.4, mon)
# 5. the 3D printer at the back right: a bed-slinger with spool on top
g(1.8, [
    '<rect class="o" x="488" y="232" width="132" height="18" rx="3"/>',
    '<rect x="496" y="224" width="108" height="6" rx="1"/>',
    '<rect class="o" x="494" y="98" width="12" height="134" rx="1"/>',
    '<rect x="506" y="174" width="110" height="8" rx="1"/>',
    '<rect class="o" x="560" y="162" width="22" height="30" rx="3"/>',
    '<path d="M571 192 V199"/>',
    '<rect class="a" x="530" y="212" width="28" height="12" rx="3"/>',
    '<circle class="o" cx="514" cy="80" r="17"/>', '<circle cx="514" cy="80" r="6"/>',
    '<path d="M500 98 V90"/>',
    '<path class="a" d="M524 94 C548 112 584 124 572 162"/>',
])
# 6. rework station: soldering iron + hot-air combo, iron in its spiral stand
g(2.2, [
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
])
# 7. bench power supply with leads to a board on the desk
g(2.6, [
    '<rect class="o" x="220" y="208" width="62" height="42" rx="3"/>',
    '<rect x="226" y="214" width="22" height="11" rx="1"/>', '<rect x="254" y="214" width="22" height="11" rx="1"/>',
    '<path class="a" d="M230 219 h14 M258 219 h14"/>',
    '<circle cx="237" cy="235" r="5"/>', '<circle cx="265" cy="235" r="5"/>',
    '<circle cx="230" cy="245" r="2"/>', '<circle cx="272" cy="245" r="2"/>',
    '<path d="M230 247 C230 268 250 268 254 248"/>',
    '<path class="a" d="M272 247 C274 264 262 262 266 248"/>',
    '<rect class="o" x="248" y="244" width="34" height="6" rx="1"/>',
])
# 8. clutter: keyboard, mouse, mug, box and cable under the bench
g(3.0, [
    '<rect x="330" y="243" width="98" height="7" rx="2"/>', '<path d="M336 246 H422"/>',
    '<rect x="436" y="244" width="10" height="6" rx="3"/>',
    '<rect class="o" x="452" y="228" width="16" height="22" rx="2"/>',
    '<path d="M468 233 C476 233 476 245 468 245"/>',
    '<path d="M457 222 c-3 -4 3 -6 0 -10 M463 222 c-3 -4 3 -6 0 -10"/>',
    '<rect x="132" y="350" width="72" height="52" rx="2"/>', '<path d="M132 362 H204 M160 350 L150 340 M176 350 L188 340"/>',
    '<path d="M114 300 C150 310 140 360 230 380 C280 392 300 400 330 401"/>',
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
    '<rect class="o f" x="350" y="284" width="64" height="54" rx="12"/>',
    '<path d="M360 300 H404"/>',
    '<rect x="378" y="338" width="8" height="34" rx="1"/>',
    '<path d="M382 372 L344 392 M382 372 L420 392 M382 372 V394"/>',
    '<circle cx="344" cy="396" r="4"/>', '<circle cx="420" cy="396" r="4"/>', '<circle cx="382" cy="398" r="4"/>',
])

out = []
for d, items in groups:
    out.append(f'  <g style="--d:{d}s">')
    for k, el in enumerate(items):
        tag = el.replace('<', '', 1)
        name = tag.split(' ', 1)[0]
        extra = f' style="--k:{k}"'
        if 'class="dot"' not in el:
            extra = ' pathLength="1"' + extra
        out.append('    <' + name + extra + ' ' + tag.split(' ', 1)[1])
    out.append('  </g>')

astro = f"""---
/* The workbench, drawn in lines: rework station (iron + hot air), bench power
   supply, parts drawers, the 3D printer at the back, two monitors, a studio
   light on a tripod, and Keith with his back to the room. Generated by
   scripts/make-bench-sketch.py; edit the script, not this file. The draw-in
   animation lives in global.css (.bench). */
---

<svg class="bench" viewBox="0 0 640 410" role="img" aria-label="Line sketch of my workbench: a soldering and hot-air rework station, a bench power supply, parts drawers on a shelf, a 3D printer at the back, two monitors, a studio light on a tripod, and me at the bench with my back turned">
{chr(10).join(out)}
</svg>
"""
open('src/components/BenchSketch.astro', 'w').write(astro)
print('wrote src/components/BenchSketch.astro', sum(len(i) for _, i in groups), 'elements')
