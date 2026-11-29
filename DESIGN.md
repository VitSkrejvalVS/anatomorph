---
name: Anatomorf
description: Clinical lightbox anatomy workbench — crisp specimen clarity anchored by a deep surgical cobalt-slate rail and hairline typographic precision.
colors:
  rail-slate: "#132232"
  rail-slate-elevated: "#1C3147"
  rail-ink: "#EAF0F6"
  rail-muted: "#93A7BC"
  prussian-cobalt: "#1754A0"
  prussian-cobalt-hover: "#0E3C76"
  alabaster-ground: "#F3F5F7"
  lightbox-white: "#FFFFFF"
  ink-primary: "#0F1D2B"
  ink-secondary: "#4A5E73"
  rule-hairline: "#D4DCE4"
  feedback-correct: "#1B7A4B"
  feedback-incorrect: "#C0292B"
  feedback-hint: "#B4690E"
  system-skeletal: "#C9B68B"
  system-organs: "#8E2944"
  system-arteries: "#C83232"
  system-brain: "#6B46A3"
  system-muscles: "#B65038"
  system-nerves: "#C89412"
  system-veins: "#1F63B0"
  system-lymphatic: "#2B7A54"
typography:
  display:
    fontFamily: "'Albert Sans', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "1.75rem"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  headline:
    fontFamily: "'Albert Sans', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 600
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  latin:
    fontFamily: "'Source Serif 4', Georgia, serif"
    fontSize: "1rem"
    fontWeight: 500
    lineHeight: 1.35
    letterSpacing: "0em"
  body:
    fontFamily: "'Albert Sans', -apple-system, BlinkMacSystemFont, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.55
    letterSpacing: "0em"
  data:
    fontFamily: "'JetBrains Mono', ui-monospace, SFMono-Regular, monospace"
    fontSize: "0.75rem"
    fontWeight: 500
    lineHeight: 1.2
    letterSpacing: "0em"
rounded:
  xs: "4px"
  sm: "8px"
  md: "12px"
  pill: "9999px"
spacing:
  xs: "4px"
  sm: "8px"
  md: "16px"
  lg: "24px"
  xl: "32px"
components:
  button-primary:
    backgroundColor: "{colors.prussian-cobalt}"
    textColor: "{colors.lightbox-white}"
    rounded: "{rounded.sm}"
    padding: "10px 18px"
  button-primary-hover:
    backgroundColor: "{colors.prussian-cobalt-hover}"
  button-secondary:
    backgroundColor: "{colors.lightbox-white}"
    textColor: "{colors.ink-primary}"
    rounded: "{rounded.sm}"
    padding: "9px 14px"
  perspective-chip:
    backgroundColor: "{colors.alabaster-ground}"
    textColor: "{colors.ink-secondary}"
    rounded: "{rounded.pill}"
    padding: "6px 12px"
  perspective-chip-active:
    backgroundColor: "{colors.rail-slate}"
    textColor: "{colors.lightbox-white}"
---

# Design System: Anatomorf

## Overview

**Creative North Star: "The Clinical Lightbox Workbench"**

Anatomorf treats human anatomy study with the quiet precision of a medical lightbox and modern European anatomical monograph. Rather than trapping anatomy behind a generic grid of white dashboard cards, the interactive vector specimen plate occupies the center of the workspace from the first viewport. A committed deep surgical cobalt-slate rail (`#132232`) anchors navigation and system selection, freeing the optical alabaster and pure specimen-white lightbox (`#F3F5F7` / `#FFFFFF`) to let natural anatomical hues—ivory bone, carmine arteries, ultramarine veins, gold nerves—read at full contrast.

The system explicitly rejects three category ruts: generic grey-and-white bento grids with icon-plus-title-plus-progress-bar cards, dark-mode cyber-neon wireframes, and vintage cream-paper-and-terracotta editorial clichés. Depth is conveyed by tonal contrast and crisp 1px architectural hairlines rather than drop shadows or frosted glass.

**Key Characteristics:**
- Specimen-first three-pane workbench on iPad/desktop: committed dark rail left, interactive HTML5/CoreGraphics vector canvas center, hairline clinical inspector or live quiz dock right.
- Zero card-grid clutter: systems live as an indexed hairline ledger with real mastery progress bars and instant canvas switching.
- Functional typographic triad: crisp humanist sans for Czech UI, italic serif strictly for Latin *Terminologia Anatomica*, and tabular monospace strictly for measurements (`2.4×`, `83 %`, `477`).
- Non-color-only quiz feedback combining semantic fill, solid/dashed stroke patterns, and crisp drawn vector icons.

## Colors

A committed cool clinical palette anchored by deep cobalt-slate chrome and a neutral optical lightbox so anatomical specimen colors remain undistorted.

### Primary
- **Prussian Cobalt** (`#1754A0`): Primary action buttons (Start Quiz, Next Question, Active Focus Rings). High-contrast clinical blue (≥ 7.2:1 against white).
- **Prussian Cobalt Deep** (`#0E3C76`): Hover and pressed state for primary controls.

### Secondary
- **Surgical Cobalt-Slate** (`#132232`): Persistent left navigation rail and active perspective pills; frames the bright specimen canvas without competing with anatomical colors.
- **Surgical Slate Elevated** (`#1C3147`): Hover and active row tint inside the dark navigation rail.

### Neutral
- **Optical Alabaster** (`#F3F5F7`): Secondary panel ground and toolbar surface.
- **Lightbox White** (`#FFFFFF`): Pure specimen canvas stage and active inspector ground.
- **Ink Primary** (`#0F1D2B`): Headings, primary Czech terms, and active labels (≥ 15:1 on white).
- **Ink Secondary** (`#4A5E73`): Secondary descriptions, region metadata, and inactive controls (≥ 6.1:1 on white).
- **Hairline Rule** (`#D4DCE4`): 1px structural dividers separating rail, lightbox, and inspector panes.

### Named Rules
**The Specimen First Rule.** Anatomical system hues (ivory, carmine, cobalt, amethyst, sienna, ochre, viridian, burgundy) appear ONLY on the interactive specimen plate and 8px system index indicators—never as decorative card borders or full-width gradients.
**The Feedback Separation Rule.** Quiz correctness colors (Clinical Emerald `#1B7A4B`, Arterial Crimson `#C0292B`, Amber Hint `#B4690E`) are reserved strictly for answer evaluation and are always paired with checkmark/cross icons and solid vs. dashed strokes.

## Typography

**Display & UI Font:** Albert Sans (with `-apple-system, BlinkMacSystemFont, sans-serif` fallback)
**Latin Nomenclature Font:** Source Serif 4 Italic (with `Georgia, serif` fallback)
**Measurement & Tabular Font:** JetBrains Mono (with `ui-monospace, SFMono-Regular, monospace` fallback)

**Character:** Clinical humanist geometry paired with scholarly Latin italics and crisp tabular figures so bilingual Czech/Latin terms separate instantaneously in peripheral vision.

### Hierarchy
- **Display** (700, `1.75rem`, line-height `1.15`, tracking `-0.025em`): Active quiz target prompt and primary specimen heading.
- **Headline** (600, `1.25rem`, line-height `1.25`, tracking `-0.015em`): Inspector section headings and panel titles.
- **Latin Nomenclature** (500 italic, `1rem`, line-height `1.35`): *Terminologia Anatomica* names paired directly beneath Czech terms.
- **Body** (400, `0.9375rem`, line-height `1.55`, max 68ch): Czech anatomical descriptions, function, and location notes.
- **Data / Measurement** (500, `0.75rem`, `font-variant-numeric: tabular-nums`): Zoom ratios (`1.8×`), accuracy percentages (`88 %`), level/XP counters, and structure counts.

### Named Rules
**The Bilingual Separation Rule.** Every Czech structure name is set upright in Albert Sans; its Latin *Terminologia Anatomica* counterpart immediately follows in Source Serif 4 italic. Never swap these voices or wrap headings in decorative eyebrows.

## Layout

Three-column adaptive workbench (`240px` committed rail · `1fr` interactive specimen lightbox · `356px` contextual inspector/quiz dock) separated strictly by `1px solid #D4DCE4` rules. On narrow/phone viewports, collapses cleanly into a top compact prompt header, full-bleed interactive canvas, bottom perspective bar, and expandable drawer. Spacing follows an 8px base rhythm (`8px` tight control clusters, `16px` pane padding, `24px` section separation, more space above headings than below).

## Elevation & Depth

Flat architectural layering. Depth comes from luminance separation (`#132232` rail → `#F3F5F7` toolbar → `#FFFFFF` specimen lightbox) and `1px` hairline dividers—never stacked drop shadows. Floating canvas controls (zoom cluster, hover specimen callout) use a crisp `1px solid #D4DCE4` border with a tight ambient shadow (`0 4px 14px rgba(15, 29, 43, 0.08)`).

### Named Rules
**The Single-Elevation Rule.** Never combine a soft drop shadow with a colored border on a content container. Panes use hairline rules; floating canvas overlays use a subtle shadow and crisp border only over the active specimen canvas.

## Shapes

Controlled precision geometry: `8px` radius for primary/secondary buttons and inputs, `12px` maximum radius for floating canvas tool clusters, `9999px` pill radius strictly for compact perspective/layer/filter chips. Structural workbench panes meet edge-to-edge at `0px` with `1px` dividers.

## Components

### Buttons
- **Shape:** Gently curved edges (`8px` radius).
- **Primary:** Prussian Cobalt (`#1754A0`) fill, white label, `10px 18px` padding, 600 weight.
- **Hover / Focus:** Shifts to `#0E3C76` (`140ms cubic-bezier(0.22, 1, 0.36, 1)`); `2px` offset Prussian Cobalt focus ring.
- **Secondary:** Lightbox White (`#FFFFFF`) fill, `1px solid #D4DCE4` hairline border, Ink Primary label.

### Perspective Chips
- **Style:** Pill (`9999px`), `6px 12px` padding, `12px` 600-weight label.
- **State:** Inactive uses Optical Alabaster (`#F3F5F7`) with Ink Secondary text; active commits to Surgical Cobalt-Slate (`#132232`) with white text.

### System Index Rows (Replaces Module Bento Cards)
- **Style:** Full-bleed horizontal rows inside the dark `#132232` rail with an `8px` anatomical hue dot, Czech name, tabular structure count, and a `2px` hairline mastery bar along the bottom edge.
- **State:** Hover elevates to `#1C3147`; active shows crisp left `3px` white indicator bar and bright white typography.

### Specimen Lightbox Canvas (Signature Component)
High-DPI HTML5 `<canvas>` (and CoreGraphics `Canvas` on iOS/iPadOS) rendering multi-curve vector paths, compound `evenOdd` holes, subtle anatomical context silhouettes, live zoom/pan with focal preservation, hover callout tags, leader-line study labels, and fair geometric hit-testing (`isPointInPath` / wide `isPointInStroke`).

## Do's and Don'ts

### Do:
- **Do** keep the interactive specimen canvas visible and manipulable from the very first viewport.
- **Do** use tabular monospace numerals (`JetBrains Mono`) for all zoom factors, accuracy metrics, and catalog counts.
- **Do** pair every quiz answer state with both semantic color AND a crisp SVG icon + solid/dashed stroke distinction.

### Don't:
- **Don't** place kickers or uppercase eyebrows above section headings.
- **Don't** render 8 identical rounded white cards with icon + title + subtitle + progress bar as the landing screen.
- **Don't** tint the specimen lightbox background with dark neon or warm parchment hues that distort anatomical organ and vessel colors.
