# Unslop review

Checklist: unslop by Damir Sokolovsky (@heydamir), SKILL.md and references/signs.md, commit 620163e, CC BY 4.0. Credited in THIRD_PARTY_NOTICES.md.

## Direction

- Product: a study page that shows what the paper reported, whether a unit-norm decoder changed the Standard SAE's consistency on our 6 data draws, and a bench to inspect and export one draw.
- Character: paired, exact, unhurried.
- World: a bench notebook on graph paper with two inks, graphite for the released control and a vermilion pencil for the arm we added.
- Moment: the trace chart of the selected draw, the only place with colour.
- Signature: peak-to-final drop brackets on both traces, used in the chart only.

## Screenshots looked at

3 of the allowed 3, all from qa/screenshots/:

1. desktop-home.png from the first QA run.
2. tablet-text-200.png from the third run, tiled into 3 columns because the page is 8,295 px tall.
3. phone-text-250.png from the third run, tiled into 8 columns because the page is 22,965 px tall. Past about 16,400 px the capture repeats the top of the page; that matches Chrome's 16,384 px limit for one full-page capture, and the page has one header.

Layout claims after the fixes were checked with a scratch probe in Chrome at 5 sizes (1440, 1024 and 390 px at 100% text, 768 px at 200%, 390 px at 250%), not with more screenshots.

## Signs found and fixes

- Accent spread over the chrome. The first run used vermilion for a text link as well as the selection and the unit-norm trace. Links are now ink with a muted underline; vermilion stays on the unit-norm trace, its bracket and peak dot, its key swatch and the selected draw.
- Numbers broken across lines. At 200% and 250% text a draw's change wrapped mid-number ("+0.01" over "2"). The seed and the change no longer wrap, and the change has its own row. Probe: 0 of 6 options overflow at all 5 sizes.
- Uneven rows. The 6 draws sat as 5 and 1 on desktop. Container queries now give 1, 2, 3 or 6 columns. Probe: 6 on desktop, 3 at 1024 px and on a phone, 2 at tablet 200%, 1 at phone 250%.
- Empty band in the chart. The first run left a gap between the axis title and the top gridline. The y range is now 0.50 to 0.73 and the title sits on the plot's top edge.
- Chart labels colliding. At tablet 200% the "20,000" and "30,000" ticks overlapped and the "GT-MCC" title was clipped at the left edge. Ticks are now centred (the first starts at the axis) and the title starts at x 0. Probe: 0 overlaps at all 5 sizes.
- Labels squeezing the plot. Labels at the line ends would leave about 116 px of plot on a 390 px phone, so a two-item key sits above the chart instead.
- Flat hierarchy. In the paper half the h2 and the h3 had the same size. Section titles are now 25 px against 20 px for subheads.
- Cramped panel at 250% text. The phone padding rule came before the default rule in the stylesheet and lost, so the bench had 188 px of content width. Phone rules now come last and the bench runs edge to edge on phones: 310 px at 250%.
- Heading overflow and choppy breaks. In the first run the page was 496 px wide in a 390 px viewport at 250% text; the lead column, the h1, an h2 and a paragraph ran past the edge. The first-screen column is now minmax(0, 1fr), and headings hyphenate only words of 10 or more letters, so "decoder" and "features" no longer split.
- Layout shift. The first run's Lighthouse measured CLS 0.89 on mobile and 0.94 on desktop (performance 76). The main area now reserves the first screen and the loading line sits out of flow. Probe: CLS 0 at 1350 and 412 px; the third run's Lighthouse measured CLS 0 and performance 100 on both presets.

## Signs checked and not present

No hue gradients, glows, blobs or glass. No emoji or icon set. No uppercase tracked labels, no italic, headings at weight 400. No exclamation marks, hype words or greeting headline; buttons and labels carry no trailing period. One primary action (Export this draw) and one secondary (Play training). One measured chart with one accent series, a muted grid and mono ticks. Motion is only the user-started playback; hover changes colour and a press scales to 0.98.

Template check: with another product's name the page would not fit. The question, the draw picker, the two inks and the brackets belong to this study.

## Left as is

At 250% text on a phone the chart is 680 px wide inside a 310 px scroll region (named and focusable), so a reader scrolls sideways to see the later steps. The page itself does not scroll sideways.

## QA

Four full runs of `node qa.mjs` through the heavy lock; the first three reports are kept in qa/history/.

- Run 1: 36 passed, 5 failed (text squeezed at 200% and 250%, page overflow at phone 250%, Lighthouse CLS on both presets).
- Run 2: 39 passed, 2 failed (phone 250%: page 395 px wide, bench heading squeezed).
- Run 3: 41 passed, 0 failed. The tablet 200% and phone 250% screenshots of this run showed the broken numbers, colliding ticks and cramped bench above, so the fixes went in and QA ran again.
- Run 4, on the shipped build: 41 passed, 0 failed. Lighthouse (localhost lab) performance 100, accessibility 100 and CLS 0 on mobile and desktop; the export of data seed 1004 passed website/tools/check_export.py.

Not checked by QA: a spoken screen-reader session and a usability test with people.
