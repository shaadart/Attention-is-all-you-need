---
name: Attention Is All You Need Studio
description: The album's screen studio, dressed as one setup program stuck at 34%.
colors:
  setup-blue: "#1630C8"
  setup-blue-hi: "#2442F0"
  setup-navy: "#0C1A86"
  setup-night: "#070C3F"
  ink: "#FFFFFF"
  ink-tint: "#C3CCFF"
  ink-faint: "#8D9CF2"
  hairline: "rgba(255, 255, 255, 0.34)"
  stage-black: "#000000"
  act1-ice: "#A9D6E5"
  act1-white: "#F4F7F7"
  act1-red: "#A8483F"
  act1-night: "#0F1A24"
  act2-magenta: "#FF2E93"
  act2-amber: "#FFB000"
  act2-cyan: "#19D3E6"
  act2-ash: "#8C8F91"
  act2-black: "#07080C"
  act3-teal: "#5E8F8A"
  act3-grey: "#8A9094"
  act3-paper: "#F2EFE4"
  act3-lamp: "#F0B46A"
  act3-ply: "#C9A877"
  act3-green: "#3CFF8A"
  act3-led-red: "#FF2A1E"
typography:
  display:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "clamp(3.4rem, min(8.6vw, 14.5vh), 8.4rem)"
    fontWeight: 500
    lineHeight: 0.92
    letterSpacing: "-0.02em"
    fontVariation: "\"opsz\" 96"
  headline:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "clamp(2.4rem, 4.6vw, 4rem)"
    fontWeight: 500
    lineHeight: 1
  title:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "28px"
    fontWeight: 500
    lineHeight: 1.05
    fontVariation: "\"opsz\" 48"
  lead:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "clamp(1.35rem, 1.9vw, 1.75rem)"
    fontWeight: 400
    lineHeight: 1.28
    fontVariation: "\"opsz\" 28"
  brand:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "17px"
    fontWeight: 600
    letterSpacing: "0.03em"
  body:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.5
    fontFeature: "\"tnum\" 1"
  label:
    fontFamily: "EB Garamond, Garamond, serif"
    fontSize: "13px"
    fontWeight: 600
    lineHeight: 1.2
  data:
    fontFamily: "IBM Plex Mono, ui-monospace, Menlo, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  none: "0px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "12px"
  lg: "18px"
  xl: "22px"
  section: "72px"
components:
  button:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "6px 12px"
  button-active:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.setup-blue}"
    rounded: "{rounded.none}"
    padding: "6px 12px"
  button-active-hover:
    backgroundColor: "{colors.ink-tint}"
    textColor: "{colors.setup-blue}"
  input:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    typography: "{typography.data}"
    rounded: "{rounded.none}"
    padding: "6px 12px"
  dialog:
    backgroundColor: "{colors.setup-blue}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
  dialog-titlebar:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.setup-blue}"
    typography: "{typography.label}"
    padding: "5px 12px"
  panel-card:
    backgroundColor: "{colors.setup-blue}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0 16px 16px"
  list-row-selected:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.setup-blue}"
    padding: "6px 8px"
  studio-bar:
    backgroundColor: "{colors.setup-blue}"
    textColor: "{colors.ink}"
    padding: "10px 18px"
  transport-dock:
    backgroundColor: "{colors.setup-navy}"
    textColor: "{colors.ink}"
    padding: "8px 18px"
  studio-tag:
    backgroundColor: "transparent"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "2px 8px"
---

# Design System: Attention Is All You Need Studio

## Overview

**Creative North Star: "The Setup Program"**

The studio presents the album as one installation that never finishes. Every studio surface sits on a drenched Klein-blue field that grades from bright blue at the top to deep navy at the bottom. White is the only ink. Work happens inside dialogs: a 2px white frame, an inverted white title bar with blue text, square corners, and a segmented block progress bar that stops at 34%. The acts behave as wizard steps and the screens as components in a Select Components list. A white hairline graph of acts and screens runs behind the hub.

The system governs the hub (`UI/index.html`) and the chrome around every stage: the top bar, transport dock, controls, and panels below the stage (`UI/shared/theme.css`). It does not govern what is inside the stage. Stage content uses the three act palettes from `Models/_spec.json`. The in-story prop screens (Dovecote, CCTV monitor wall, boot sequence, ops terminal/wall screen) keep a period-OS costume inside their stage on purpose, because those props exist inside the film's world.

The surface is calm and exact. Display type is a high-contrast Didone with grace, prose is set in a hyperlegible sans, and a hyperlegible mono carries only real data. Motion is stepped to the album's 128 BPM pulse. Nothing eases in for decoration.

**Key Characteristics:**
- One Klein-blue field, graded top to bottom, with white as the only ink.
- Dialog chrome: a white frame, an inverted title bar, square corners, and a soft ambient lift.
- Selection and active state are an inverted white row. Act colour never fills a control.
- EB Garamond roman for titles, EB Garamond for prose, IBM Plex Mono for data only.
- Stepped motion on the 128 BPM beat. The progress bar is the only moment that animates on load.

## Colors

The palette is a single saturated blue family with white ink. The act colours stay inside the stage.

### Primary
- **Klein Plates** (setup-blue): the field, dialog and panel-card surfaces, the top of the hub gradient, and the text colour on every inverted white surface.
- **Klein Plates, Lit** (setup-blue-hi): the top stop of the studio bar's vertical gradient only.

### Neutral
- **Installer Navy** (setup-navy): the bottom of the hub gradient, the hub page background, the transport dock, list wells inside dialogs, `pre` blocks, and the scrollbar track.
- **Stage Night** (setup-night): the surround around each stage on screen pages. It is dark enough to judge footage against.
- **Stage Black** (stage-black): the stage viewport itself and the whole page in capture mode.
- **White Ink** (ink): all primary text, 1px control borders, dialog frames, title bars, selected rows, progress blocks, and graph edges.
- **Blue-Tinted Ink** (ink-tint): secondary text, field labels, footers, and graph labels at rest. It is a tint of the blue, not a grey.
- **Faint Blue Ink** (ink-faint): the scrollbar thumb, the comment colour in code, and the bevel on `kbd` key caps.
- **Hairline** (hairline): 1px dividers, the description-pane border, key/value rules, and the outline around the stage viewport.

### Act palettes (stage content only)
- **Act I, Training Data:** act1-ice, act1-white, act1-red, act1-night.
- **Act II, Attention Is All You Need:** act2-magenta, act2-amber, act2-cyan, act2-ash, act2-black.
- **Act III, Yours Truly, AI:** act3-teal, act3-grey, act3-paper, act3-lamp, act3-ply, act3-green, act3-led-red.

These mirror `Models/_spec.json` (as the `--t1-*`, `--t2-*`, `--t3-*` custom properties) and are canonical for anything inside a stage. In the chrome they appear in two places only: the square swatch on a `.studio-tag` (act1-ice, act2-magenta, act3-teal), and the small dye squares in the hub's fact line.

### Named Rules
**The One Ink Rule.** White is the only ink on the field. Secondary text uses the blue tint (ink-tint), never a neutral grey.

**The Stage Boundary Rule.** Act colour belongs inside the stage. The chrome shows an act only through the 8px swatch on its studio tag.

## Typography

**Display Font:** EB Garamond (with Garamond, serif)
**Body Font:** EB Garamond (with system-ui, sans-serif)
**Label/Mono Font:** IBM Plex Mono (with ui-monospace, Menlo, monospace)

**Character:** A high-contrast Didone gives the album its sense of grace and importance. A hyperlegible sans and mono keep every fact readable at a glance. All three faces are self-hosted in `UI/shared/fonts/` so the studio works over `file://`.

### Hierarchy
- **Display** (500, clamp(3.4rem, min(8.6vw, 14.5vh), 8.4rem), 0.92): the hub title only, set roman. Its second line uses weight 400 and a 0.42em indent. At 560px and below, it drops to clamp(2.5rem, 13vw, 3.4rem) with no indent.
- **Headline** (500, clamp(2.4rem, 4.6vw, 4rem), 1): section titles on the hub, such as Read Me.
- **Title** (500, 28px, 1.05): the act name at the head of a dialog step.
- **Lead** (400, clamp(1.35rem, 1.9vw, 1.75rem), 1.28): the one-sentence act summary under the hub title.
- **Brand** (600, 17px, letter-spacing 0.03em): the studio wordmark in the top bar.
- **Body** (400, 15px, 1.5): prose and descriptions. Measure 62ch at most. Tabular figures are on globally.
- **Label** (500–600, 12–13px): buttons, dialog title bars, panel headings, field keys, and tags. Sentence case, with no tracking and no uppercase.
- **Data** (mono, 12–15px): timecode, resolutions, file names, URLs, key values, percentages, and step counts.

### Named Rules
**The Data Mono Rule.** The mono face is only for numbers, file names, URLs, and keys. Prose and labels never use it.

**The Roman Title Rule.** Garamond headings are set roman. EB Garamond italic is for titles only, never for tokens (fix prompt 2.4).

## Layout

The hub's first viewport is a two-column grid: the title spans the top, the intro and footer line sit lower left, and the setup dialog (up to 620px wide) is anchored lower right. Columns are separated by a 4vw gap, with 5vw side padding and a minimum height of max(100svh, 780px). The node graph fills the field behind everything as an absolute SVG layer. Below the first viewport, the Read Me section uses two equal columns (gap 48px 5vw, max-width 1500px).

Screen pages stack four parts: the studio bar, the transport dock, the stage shell, and the studio panels. The stage viewport is 4:3 at up to 1152px, with 16:9 and 2.39:1 variants at up to 1280px. Studio panels sit in a grid capped at 1360px with 18px gaps. Key/value facts use an auto-fit grid with 170px minimum columns.

Spacing follows the scale tokens. 18px is the house gutter for bars, docks, and panel gaps. Dialog interiors use 12–20px padding.

**Breakpoints:** at 1100px and below, the hub collapses to one column, the dialog follows the intro (max 680px), and the graph fades to 0.55. At 560px and below, side gutters are 16px and the graph becomes an inline 190px band between the title and the intro. Graph labels then show only for the lit act. List rows drop the size column under the name, and URL rows stack.

**Capture mode** (`?capture=1`) removes all chrome. The stage fills 100vw × 100vh on black with no outline and no shadow. Every frame is footage first.

## Elevation & Depth

Depth comes from colour first: the field grades from blue to navy, and dialogs sit on it as blue panels framed in white. Floating surfaces add one soft, ambient black lift underneath. There are no glows, no coloured shadows, and no stacked elevation levels.

### Shadow Vocabulary
- **Dialog lift** (`box-shadow: 0 22px 60px rgba(0, 0, 0, 0.42)`): the hub's setup dialog.
- **Panel lift** (`box-shadow: 0 10px 28px rgba(0, 0, 0, 0.4)`): panel cards below the stage.
- **Stage lift** (`box-shadow: 0 18px 48px rgba(0, 0, 0, 0.6)`): the stage viewport, together with a 1px hairline outline set 6px out.
- **Key cap** (`box-shadow: inset -1px -1px 0 #8D9CF2`): the bevel on `kbd` only.

### Named Rules
**The Framed-Not-Floating Rule.** A surface reads as a dialog because of its white frame and inverted title bar. The shadow only settles it onto the field and is never the main cue.

## Shapes

Every corner is square (0px): controls, dialogs, tags, pills, list wells, swatches, and the stage. Borders do the structural work. Controls and panel cards use a 1px white border, the setup dialog uses a 2px white border, and dividers use a 1px hairline. Graph edges are 1px white lines at 0.5 opacity (0.95 when lit), and cross-act relations are dotted (`1 4`). Screen nodes are solid 5px-radius dots. Act hubs are 11px rings in blue fill with a 1.5px tinted stroke. The checkbox in a list row is a 13px square drawn in CSS.

**The Square Corner Rule.** Nothing in the studio has a radius.

## Components

### Buttons
- **Shape:** square (0px), 1px white border.
- **Default:** transparent fill, white text, label type (13px/500), 6px 12px padding. Wizard navigation reads `< Back` and `Next >` as text.
- **Hover / Active press:** white wash at 14% on hover and 24% while pressed. Focus uses the global dotted ring.
- **Active (primary action, current mode):** inverted, with a white fill and blue text. On hover the fill shifts to ink-tint. This is the only emphasised button state, and it never takes an act colour.
- **Disabled:** 42% opacity with a transparent fill.

### Chips (studio tag and audio pill)
- **Studio tag:** a 1px white border, 12px/500 white text, and a leading 8px square swatch. The swatch is white by default, or act1-ice, act2-magenta, or act3-teal for the screen's act. This is the only chrome element that carries act colour.
- **Audio pill:** a 1px hairline border with ink-tint text. When `live`, the border and text turn white. When `synth` (the WebAudio fallback), the border is dashed in ink-tint.

### Cards / Containers
- **Panel card:** square corners, an Klein Plates fill, and a 1px white border. Its `h3` is a full-bleed inverted title bar (white fill, blue 13px/600 sans text, 5px 16px padding). Padding is 0 16px 16px, with the panel lift.
- **Setup dialog:** a 2px white frame, an Klein Plates fill, and an inverted title bar carrying the title and a mono step count. The body holds a title-sized step name, a mono fact line, a navy list well, a hairline description pane, and the segmented progress bar. The foot has a hairline top border and holds the wizard buttons, with the dialog lift.
- **Key/value fact:** a hairline top rule, a 12px ink-tint key, and a 15px white mono value.

### Inputs / Fields
- **Style:** the same frame as buttons (1px white, square, transparent), with the mono face for typed values. Select options are drawn on navy. Range inputs use white as the accent colour.
- **Focus:** the global ring, `1px dotted` white with a 2px offset.

### Navigation
- **Studio bar:** an installer title strip with a vertical gradient from setup-blue-hi to setup-blue, a 1px navy bottom border, 13px text, and 10px 18px padding. The Garamond wordmark sits left, followed by tint-coloured context text and the studio tag, with controls on the right. Everything wraps on narrow screens.
- **Transport dock:** a navy strip below the bar with a 1px hairline bottom border. It holds the transport buttons, a flexible scrub range (240px basis), a mono timecode readout, and the audio pill.

### Component List (signature)
A navy well framed in 1px white, holding full-width rows. Each row has three columns: a 13px CSS-drawn checkbox, the name, and a mono resolution (size) column. Hover adds a 10% white wash. The selected row (`aria-selected`) inverts to a white fill with blue text, the house selection state. In-story props are marked inline in italic sans at 0.8 opacity.

### Segmented Progress Bar (signature)
A 1px white frame, 22px tall with 3px inner padding, split into 20 equal blocks separated by 3px gaps. Blocks fill solid white one at a time, one per beat at 128 BPM (468.75ms per block), and stop at 7 of 20, which reads as 34%. The fill is stepped and never eased. Under reduced motion it renders filled at once.

### Node Graph (signature)
An SVG of the 3 act hubs, the 9 screens, and their edges behind the hub, in white 1px lines. Stepping to an act lights its nodes, edges, and labels from tint to white with a 0.3s state transition. Hovering a node selects its row in the list, and hovering a row lights its node. A selected node gets a 6px white halo at 25% opacity.

### Cursor Heartbeat
A solid block cursor (0.56em × 0.96em, current colour) that blinks with `steps(1)` every 0.9375s, which is two beats at 128 BPM. It stops blinking under reduced motion.

## Do's and Don'ts

### Do:
- **Do** use the inverted white row (white fill, Klein Plates text) for every selected, active, or current state.
- **Do** keep secondary text in Blue-Tinted Ink (#C3CCFF) and dividers in Hairline (rgba(255, 255, 255, 0.34)).
- **Do** frame dialogs and panels with a white border and an inverted title bar, with square corners throughout.
- **Do** time motion to the album's pulse: stepped fills and the 0.9375s `steps(1)` blink. Remove the motion under `prefers-reduced-motion`.
- **Do** keep act palettes inside the stage, and let in-story prop interiors (Dovecote, CCTV wall, boot sequence, ops terminal) keep their period-OS costume.
- **Do** keep capture mode chrome-free: stage only, black surround, no outline or shadow.

### Don't:
- **Don't** fill a button, row, or bar with an act colour. In the chrome, act colour appears only on the studio tag swatch.
- **Don't** use neutral grey for text on the field.
- **Don't** round any corner.
- **Don't** set prose or labels in the mono face. Mono is for numbers, file names, URLs, and keys.
- **Don't** apply this system's chrome to the inside of an in-story prop screen.
- **Don't** use the retired AIAYN typefaces from `Fonts/dist/` anywhere in `UI/`.
