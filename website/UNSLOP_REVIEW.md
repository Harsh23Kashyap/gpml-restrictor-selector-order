# Unslop review

Checklist: the signs list from Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at as images, 3 of 3 allowed: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png, from the second QA run.

## Signs found and fixed

- Chart (components): the 43 sparse and 36 dense graphs with rate 0 stacked into a column taller than its row and ran into the row above; the right tick label was clipped and the axis title overlapped the caption. Fixed: stack spacing now fits the row, a text label gives the count at 0, the right margin is wider and the axis title sits on its own line.
- Chart at enlarged text (type): SVG labels do not grow with the root font size, so at 200% the mean labels were too small to read. Fixed: an HTML legend under the chart repeats both condition means and the open graph in page text, which does scale.
- Hyphenation (type): the saved-row path broke as "progress.j-sonl" in the evidence list. Fixed: no automatic hyphens in monospace ids, table cells or definition values.

## Signs checked and not present

- Surfaces and color: no gradients, glows, blobs or glass; one accent (ledger ochre) used only for the walk one order drops, the discordant tally cells and the dots of graphs with changed answers.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, tabular figures for every count and rate.
- Icons: none; no emoji.
- Copy: no greetings, exclamation marks or hype words; every count carries its denominator.
- Components: no pills or badges; one chart; panels share one padding and radius.
- Landing: no badge above the headline; one primary action on the first screen.
- Motion: no load animation; the only motion is the user-started, finite step-through.

## Template look

The page does not use the default cream, serif and terracotta look: the ground is a grey-green statement paper, the headings a condensed sans, and the signature is the walk strip drawn from the paper's own account and transfer ids.

## After the fixes

QA rerun after the fixes: 42 passed, 0 failed (qa/qa-report.json). The first report, with 5 failures, is kept in qa/history/. The screenshots were not opened again after the fixes, so the chart and legend changes were checked by the QA run only, not by eye.
