# UI spec: decoder norms and Standard SAE consistency

Written before any site code, on 2026-12-01.

## Audience and job

A reader from the paper's area (sparse autoencoders, feature consistency) who gives the page two minutes. The job: see what the paper reported, see whether holding the Standard SAE's decoder columns at unit norm changed its consistency on our 6 data draws, inspect one draw's training traces, and export that draw as a checked record.

## Research object and direction

The object is a training trace: GT-MCC, the match between learned decoder columns and the true dictionary, logged every 100 steps over 30,000 steps for two arms trained on the same draw. The Standard SAE rises to a peak and then slides down; the extension asked whether that slide comes from decoder norms growing. The page is built around that one shape.

- Character: paired, exact, unhurried.
- World: a bench notebook on plain graph paper, two inks. The released control is drawn in graphite; the arm we added is drawn in a vermilion pencil.
- Moment: the trace chart for the selected draw. It is the only rich element on the page.
- Signature: peak-to-final drop brackets. Each trace carries a thin bracket from its peak down to its final value, so two declines of the same size read as two brackets of the same height. Used in the chart only.

## Type pairing

- Optima for headings and labels (fallbacks Candara, Segoe UI, system sans), weights 400 and 500.
- Charter for running text (fallbacks Bitstream Charter, Sitka Text, Cambria, serif), 400.
- SF Mono for seeds, steps and figures (fallbacks ui-monospace, Menlo, monospace), with tabular figures.
- System stacks only: no font download, which keeps the page fast and self-contained.
- Scale: 13, 14, 16, 20, 25, 32 and 40 px in rem, so 200% and 250% text scale every size. Headings 1.15 line height, body 1.6, measure capped at 68ch.

## Palette with contrast

One graphite ramp, one accent. Ratios from `python3 -m prt contrast website/palette.json`.

| Role | Light | Dark |
|---|---|---|
| Page | #f4f4f2 | #161819 |
| Raised panel | #ffffff | #1f2224 |
| Primary text | #1d1f22 (15.0 on page) | #ecebe7 (14.9 on page) |
| Secondary text, control trace | #474c53 (7.9 on page) | #b8bcc2 (9.3 on page) |
| Muted text | #5c6168 (5.7 on page) | #9ca1a8 (6.9 on page) |
| Accent trace and markers | #ff5338 (3.2 on panel, lines only) | #ff5338 (5.0 on panel) |
| Accent as text | #b02a13 (6.6 on panel) | #ff7a63 (6.3 on panel) |

The accent appears only on the unit-norm trace, its bracket, its legend key and the selected draw marker. It never sits on the page colour in light mode, where it would fall under 3 to 1. Hairlines are primary text at 10% opacity.

## Spacing

A 4 px grid: 4, 8, 12, 16, 24, 32, 48 and 64. Panels pad 24, page edges 24 on phones and 32 above 48rem, 48 between sections. Radii: controls 8, panels 12.

## Layout archetype

```
| title row: study name                                   source link |
| question (h1)                      | case bench panel (white)       |
| what the paper reported (h2)       | draw picker: 6 seeds           |
| what we measured (h2), control     | trace chart with brackets      |
|                                    | readout, Play, Export          |
| disclosures, one column of 68ch: paper and method, reproduction,   |
| extension, validation, limits and unrun, application, evidence     |
| footer                                                              |
```

Split first screen at 64rem and wider: text 5 of 12 columns, bench 7 of 12. Below 64rem everything stacks in reading order, text first. The bench opens on data seed 1002, the draw whose change is closest to the 6-draw mean; the rail shows all 6 with their changes so the choice is visible.

## Signature visualisation

One SVG line chart, drawn from the logged history of the selected draw: x is training step (0 to 30,000), y is GT-MCC averaged over the 5 training seeds. Graphite for the released control, vermilion for the unit-norm arm, a two-item key in HTML above the chart (labels at the line ends would leave about 116 px of plot on a 390 px phone), a muted grid with mono tick labels, a dot at each peak and a bracket from each peak to the final value. The chart has a text alternative: a caption that names the draw, the two arms and the change for that draw. No per-step table is shown, because every number in text comes from claims.json; the full series goes into the export.

## Control states

- Draw picker: a radio group of 6 options. Rest, hover (panel step), focus (3 px outline), checked (accent marker and primary text), all at least 44 px tall.
- Play training: user-started, draws both traces step by step over about 6 s, then stops. The button toggles to Pause; a status line reads playing, paused or done. Hidden tabs pause it. Under reduced motion the button is hidden and the full traces are drawn at once.
- Export: downloads one JSON record for the selected draw with provenance; disabled only while data is loading.
- Disclosures: native details and summary, 44 px rows.
- Loading: status line with aria-busy. Error: a plain sentence and a Retry button.

## Motion

Only the user-started trace playback. No entrance animation, no hover movement, colour changes only on hover.

## Copy tone

Plain sentences, sentence case, no exclamation marks, no trailing periods on labels and buttons. Every number in text is taken from claims.json through data.json and keeps its denominator. Each claim sits under a heading that names its own setting: the paper's Figure 1, our development draw, or our 6-draw extension.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: decided the one-accent rule, quiet chrome, weights 400 and 500, sentence-case labels and a chart with one highlighted series and muted mono labels.
2. The /ui skill's design-lead method: decided the token plan with one signature, and steering away from the cream, high-contrast serif and terracotta default look, which a vermilion accent could drift toward, so the page stays on neutral graphite.
3. The paper's Figure 1, GT-MCC over training steps for the two SAE types: decided the chart's axes, so a reader who knows the figure reads ours at once.
4. The site starter's base.css: decided the stacking grids, the 44 px control floor and the scroll region rules that hold at 200% and 250% text.
5. The WCAG 2.2 thresholds as checked by `prt contrast` (4.5 to 1 for text, 3 to 1 for lines and controls): decided that the vermilion stays off the light page colour and gets a darker text shade.
