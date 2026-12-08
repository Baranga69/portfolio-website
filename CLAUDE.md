# Project context

Personal portfolio site for Keith Baranga (GitHub: @Baranga69), Senior Mobile
Engineer in Nairobi, Kenya. The site supports applications for **global remote
Android engineering roles**. Its audience is a hiring manager in another
timezone who has sixty seconds and no chance to talk to Keith first.

Building as of 2026-12-08 (Astro 7.3.2, Node 24). One page, one self-hosted
font file, no third-party requests at all. The only JavaScript is a ~2KB
script for the carrier board's 3D view; model-viewer (~1MB with three.js) and
the 1.1MB GLB load only when someone clicks "View the board in 3D".

## Design direction — the layer stack (since 2026-12-08)

Keith moved the site off the dictionary/lexicon device on 2026-12-08, once the
hardware builds (gauge + daughterboard + companion app, tracked robot + its
apps) overtook Kamusi as the lead story. He chose the **layer stack** over a
technical-drawing frame, an instrument-cluster/dark Commerin look, and keeping
the lexicon.

The argument the site makes: he builds Android apps *and the hardware they talk
to*. Five layers, top to bottom — **App, Link, Firmware, Board, Body** — are a
real physical order, which is what licenses drawing them as a stack.

- **The one bold idea** is the hero: an exploded stack of five plates, each
  marked with its layer's convention (inset screen, broken line, code lines,
  traces + vias, CAD section hatching). Each plate links to the builds that
  touch it. Motion: exactly one moment — the stack starts assembled and comes
  apart on load. `prefers-reduced-motion` is respected.
- **The stack glyph** beside every build is the index: filled cobalt plates =
  layers he did work on. Each write-up is a `<dl>` keyed by layer, so the
  structure encodes the content. Builds that do not sit on the stack (Longtail,
  Reddit fine-tuning) go in "Off the stack" without a glyph — do not force them.
- **Palette:** drawing-office. `--paper #ECEEEA`, `--plate #F8F9F6`,
  `--ink #1C2226`, `--graphite #4E575C`, `--rule #BCC2BE`, one cobalt
  `--accent #2443B8`. Cobalt means "work done here" or "this is a link". No
  cream-and-terracotta, no black-and-acid.
- **Type:** Archivo only, self-hosted variable with `wdth`. Width is the
  hierarchy: 125% for names, 112% for titles, 100% for reading, 82% for
  metadata. No all-caps labels, no monospace, no middle-dot meta strings, no
  `→` on links.
- **Gauge visuals are real renders** (`GaugeScreens`, from the simulator, which
  runs the board's code), shown as discs. **Robot visuals are Keith's CAD
  renders** (`RobotRenders`, sent 2026-12-08, in `src/assets/robot/`), kept on
  their own dark ground; the caption says photos of the build are to follow.
- **Performance is part of the brief:** no JS on load except the tiny 3D-view
  trigger (keep it that way: anything heavy loads on interaction), one 90KB font (from @fontsource-variable/archivo@5.3.1, installed by the `prebuild` script so the lockfile stays untouched).

## Facts — get these right

- Current role: Senior Mobile Engineer at Tappi (tappi.app). Previously GT Bank
  Kenya, then Enigma Consultancy.
- **Target roles (updated 2026-12-08):** Android engineering, now aimed at
  connected-hardware, automotive and embedded-adjacent teams as well. The site
  leads with "Android apps, and the hardware they talk to".
- At Tappi he built **Tappi: Caller ID & Expenses** (exact store title) —
  `app.tappi.aicontactmanager`, 4.4 stars. Built from the ground up. MVVM with
  Hilt, Compose, local SQLite as the system of record with versioned migrations.
  Transaction parsing/classification by regex, heuristics and rules; payment
  reconciliation across multiple sources. He owned the UI/UX. Lead entry.
- **Local-first here is a privacy decision, not just a network one** — user
  transactions are processed and held on the handset deliberately. Say it that
  way round; it is the stronger and truer claim.
- He also built the app's **chat assistant** solo, and the architecture matters
  — get this right, it is the strongest thing on the page. DeepSeek is a
  **router, not a processor**: the orchestration layer gives it the question and
  the app's tool definitions, and asks only *which tool to run*. The tool then
  executes locally against the on-device SQLite, and the app renders the result
  as a chart. **The model never receives any financial figure.**
  Two consequences, both worth stating plainly: raw data never leaves the
  handset, and the model cannot hallucinate a number because it is never given
  one. That is elimination by architecture, not mitigation — do not soften it
  into "anonymised" or "privacy-preserving", which would be weaker and wrong.
- **Testing:** unit tests cover essentially every feature; CI runs them on every
  build. Stated on the page. He also mentioned builds failing on compiler/build
  errors — that is what a compiler does, not a quality gate, and it is
  deliberately NOT on the page; saying it would read as naive for a senior. It
  is unresolved whether his CI "thresholds" are real coverage gates that block a
  merge. Ask before claiming one.
- **Android vitals, deliberately NOT published** (from Keith, 2026-09-11):
  crash rate 1.82%, ANR 1.25%, 96.15% crash-free users, 97.07% crash-free
  sessions. Google's bad-behaviour thresholds are 1.09% and 0.47%, so both are
  over — 1.7x and 2.7x. Industry target for crash-free sessions is ~99.5%.
  Putting these on a page that links the store listing would invite exactly the
  question he cannot answer well yet. If he ever has a baseline showing
  improvement, a trajectory sense would be worth adding; absolute figures are
  not. There is also a real tension to resolve: the page claims on-device
  parsing and classification, and a 2.7x ANR rate points at main-thread
  database/IO work.
- **Scale: ~10,000 installs, ~2,000 DAU** (Keith confirmed 2026-09-14; the CV of
  the same date says 2,000, superseding the 1,000 he gave on 09-11). The older
  "~15,000 active users" from the July CV is dead — it exceeded the install base,
  and the page links the store listing where a reader sees the badge. Keep this
  figure identical on the site and the CV; they were out of step once already.
- Tappi tenure: Junior (Sep 2022) → Mid-level (Sep 2023) → Senior (Oct 2025).
  Shipped four Play Store apps: Tappi, MTN Thryve, MTN GoDigital, PBP Agent.
  Also built Tappi Link. Career start was Enigma, July 2021 — five years total.
- Kamusi 2.0, the gauge and the robot are **personal** projects, not employer work.
- Core stack: Kotlin, Java, Dart, Jetpack Compose, Flutter, Firebase, CI/CD,
  MVVM + Hilt, Retrofit/OkHttp, SQLite. Depth in fintech, payments integrations,
  offline-first architecture.
- **Native iOS is a CV skills claim with no experience bullet behind it.** The CV
  lists Swift, Objective-C and Cocoa pods, but every iOS-adjacent thing he has
  actually shipped went through Flutter. The site says "runs on Android and iOS
  alike" about the Flutter tooling and stops there — do not upgrade that into a
  claim of native iOS delivery unless he confirms he has shipped one.
- **GT Bank Kenya** (Mar–Sep 2022): banking systems with a team in Nigeria,
  paperless automated account creation, and he led the regional money transfer
  service across GTBank's African subsidiaries.
- **Enigma Consultancy** (Jul–Dec 2021): led a custom Java CRM, 5x increase in
  customer interaction, deployed to 30+ handheld field devices on Firestore.
- Education: Applied Computer Technology, USIU-Africa. Concentration in
  distributed systems; **minor in Japanese**; coursework included embedded
  real-time systems. Speaks English, **Swahili** and Japanese — the Swahili is
  what makes Kamusi his to build rather than a project about someone else's
  language.
- **Telemetri is removed from the site** at Keith's request (2026-12-08). Do
  not bring it back, and never mention Damoov.
- **Digital gauge** — verified from `Baranga69/gauge-display` (private) on
  2026-12-08. Waveshare ESP32-S3 board with a 1.75" 466×466 round AMOLED
  (CO5300); ESP-IDF 6.1 + LVGL 9.6; 25 swipeable screens; BLE link with passkey
  pairing/bonding, protocol unit-tested in Kotlin (`app/protocol`) and C
  (`display/src/link`). Android companion app (Kotlin, Compose) with a
  background service that auto-starts when the display is in range; feeds
  music, OsmAnd navigation, heading, tilt, calls, clock, brightness; builds the
  display's C UI with the NDK for live previews. Rendering work: per-frame CPU
  down 2–6×, boost screen 16 → 49–62 fps, horizon 12 → 27–29 fps
  (`docs/rendering-performance.md`). Commerin dotted-wordmark intro screen.
  **Engine data (Link ECU over CAN) and the on-board IMU are NOT connected yet**
  — engine data and G-force are still simulated, hence the "on the bench"
  status. The daughterboard is the gauge carrier board below. Screen renders on the site come from
  `docs/screens/` in that repo.
- **Gauge carrier board** — Keith's first PCB (Keith, 2026-12-08). 46 mm round,
  4-layer, fits behind the gauge on its three brass standoffs. Version 1 did
  everything he designed it to do with **no bodge wires or rework** (Keith,
  2026-12-08; he only soldered on the header and pins to the display); two
  weeks from no PCB experience; bring-up
  tests and checklist done, passing data on the bench; not yet in the car.
  From the schematic + BOM (`ESP32-Auto-PCB_v36`): 12 V in through a 1812L110
  resettable fuse, SMBJ24CA TVS, SS34 Schottky (reverse polarity); LMR16010
  buck → 5 V (22 µH SRN5040, R1 56.2k / R2 10k feedback, SS36 catch diode);
  SN65HVD230 CAN transceiver with PESD1CAN ESD and 120 Ω termination behind a
  0 Ω link (R4 AC1206JR-130RL is 0 Ω); illumination line via R5/D5 into a PC817
  optocoupler → ILL_OUT; JST S5B-XH harness (12V, CANH, CANL, GND, ILL);
  8-pin header to the Waveshare board (5V, GND, 3V3, …, CAN_TX, CAN_RX,
  ILL_OUT); TP1–3. Fusion 360, SnapEDA footprints, made at PCBWay. Assets:
  `src/assets/pcb/` (layout, schematic), `public/pcb/` (full schematic,
  `carrier-assembly.glb`: his colour STL of the carrier — per-face colours
  decoded from the Materialise attribute bytes, one material per colour, the
  green soldermask recoloured to the real board's purple — posed under
  Waveshare's ESP32-S3-Touch-AMOLED-1.75 STL, rotated so the mounting holes
  and 8-pin header line up; the gap between boards is approximate). Keith
  confirmed (2026-12-08) R4 is the 0 Ω termination link and the optocoupler
  input is the **dash dimmer**. The still is his photo of the assembled v1
  board in its PCBWay panel (`src/assets/pcb/photo.jpg`).
- **Tracked robot ("Ripsaw")** — verified from `Baranga69/robot-controller`
  (private) on 2026-12-08. Android app (Kotlin, Compose) builds its controls
  from a manifest the robot sends; BLE primary link (GATT, newline-delimited
  JSON, MTU 247), Wi-Fi WebSocket fallback + OTA. ESP32-CAM bridge (BLE/Wi-Fi,
  servos, lamp) talks to an Arduino Nano (tracks, arm motor, LEDs, battery,
  watchdog) over UART 38400 with a binary framing tested against garbage and
  all single-bit flips. Link loss stops the tracks within ~0.5 s and flashes
  hazards. Hardware: DRV8833 #1 tracks, #2 arm motor; MP1584 bucks at 5 V
  (logic) and 6 V (MG90S bucket/claw servos); duty capped from pack voltage
  for 6 V N20s on 8.4 V. **Per HANDOFF.md (2026-11-23) nothing had run on the
  real robot yet** — the site claims tests against a simulated robot only. Arm,
  bucket and claw are not fitted yet. Power: 2S2P pack of 4× 13350 cells with
  BMS + USB-C charger. Body (from Keith's CAD renders, 2026-12-08):
  Ripsaw-style hull, roof rack, camera dome, four-light bar, printed grouser
  track links pinned together, drive sprocket, road wheels on sprung swing
  arms. **Road-wheel suspension** (Keith, 2026-12-08): after trying 3D-printing
  filament, metal rods and matchsticks, it is made from pen springs and nails.
  The pen spring sits over the nail's shaft and the nail is the shock tower; its
  head captures the spring. Filament and matchsticks had no head, so the spring
  slid off. Why metal rods failed is not stated — do not invent it. Which CAD tool made the renders is not confirmed — do not name one.
  Wiring diagram published at `public/robot-wiring-v3.pdf` (identical to the
  repo's `hardware/wiring_v3.pdf`).
- **Mazda Verisa parts**: coolant reservoir cap, washer tank cap, right-hand
  door sail garnish mirrored from the left, modelled in Fusion 360 for the A1.
- **Commerin** is Keith's engineering/electronics brand (Commerin Limited).
- **TelematicsApp-Android** — a fork of Damoov's open-source Zenroad app, NOT
  Keith's own work. Never present it as his.
- **Kamusi 2.0** — Swahili-first dictionary. **Verified from the repo
  2026-12-08** (the old site said Kotlin + SQLite/FTS; that was wrong): monorepo
  with a Flutter mobile app, FastAPI + SQLAlchemy over one PostgreSQL database
  (public and admin routers separated, visibility enforced server-side), and a
  Next.js admin panel for review. ~3,800 lexemes ingested from Wiktionary via
  wiktextract; ~500 AI-drafted Swahili definitions generated offline, hidden
  until approved. Motivation: English speakers have a good dictionary in every
  app store; Swahili has no genuinely ubiquitous one.
- **Longtail** — boat simulator built on one mechanic: thrust and steering are
  the same input, so you cannot turn without accelerating. Three prototypes:
  2D top-down, Three.js 3D, multi-engine variant.
- **Reddit fine-tuning** — QLoRA on open-weight models. r/changemyview is the
  useful corpus because the delta system labels which arguments actually moved
  someone.

## Open tasks

1. **Robot first drive**: once it has run on the hardware, say so; until then
   the site claims only simulated-robot testing.
2. **Photos/video** of the gauge in hand, the daughterboard and the built robot
   (the robot currently shows CAD renders).
3. Whether to make `gauge-display` / `robot-controller` public so they can be
   linked.
4. **Kamusi case study** (noun classes, Bantu morphology in the schema). Ask first.

## Working style

Keith is a senior engineer — skip the explanations of what Astro is. Ask before
inventing biographical or technical detail; several facts above exist because an
earlier draft got them wrong and had to be corrected.
