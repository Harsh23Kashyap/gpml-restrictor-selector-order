# UI spec: order of TRAIL and ALL SHORTEST in GQL path matching

## Audience and job

A database researcher, or a student reading the GQL and SQL/PGQ pattern matching paper, who wants to know in two minutes what the paper showed about restrictors and selectors, how far our own evaluator reproduced its worked examples, and what our extension measured. The page's single job: let them pick one of the random graphs we ran, see how many two-segment tuples changed answer when the restrictor and selector swap order, compare it with a second graph and export that comparison with provenance.

## Direction

- Product: an independent reading and extension of one database theory paper, with a bench over the graphs we ran.
- Character: exact, procedural, a little dry.
- World: the paper's own running example, a bank's transfer graph of accounts and transfers. Its material is a transfer statement: account ids in a fixed column, transfer ids beside them, amounts in tabular figures.
- Not this: no node-link hairball, no glowing graph art. A path in GQL is a sequence, so it is drawn as a sequence.

## Type pairing

- Headings and labels: Avenir Next Condensed (system stack falls back to Avenir Next, then Helvetica Neue). Weight 500 and 600 only, sentence case.
- Text: Charter (falls back to Iowan Old Style, Georgia).
- Account ids, transfer ids and figures: Menlo with tabular figures.
- Scale 1.25 from 16px: 13, 16, 20, 25, 32, 40.

## Palette with contrast

Light: page #f4f6f3 (grey-green statement paper), panel #ffffff, ink #1f2523, muted #4b5450, accent mark #bb7700 (ledger ochre, for marks and lines), accent text #7f5000, chart line #79827e. Dark: page #161a19, panel #1f2423, ink #e4e9e6, muted #a8b1ad, accent #d99a2b, accent text #e7b45a, line #7f8985. Every pair is declared in palette.json; the lowest is the light accent mark on page at 3.36 to 1, used for non-text marks only (needs 3.0). Text pairs are 6.34 to 1 or higher.

The accent is spent in one place: the walk that one evaluation order keeps and the other drops, and the discordant cells of the selected graph. Everything else is ink and grey.

## Spacing

4px base, steps 4, 8, 12, 16, 24, 32, 48. Sections separated by 48, groups inside by 16, rows by 8. One panel padding of 24 (16 on phones).

## Layout archetype

Transfer ledger split. First screen: left column holds the question, what the paper showed, our finding with its denominator and the control result; right column holds one saved graph's tuple tally with the action "Open this graph on the bench". Below: the paper half and our half side by side under headings that name their setting (the paper's Figure 1 graph; our 6-node random graphs). Then the graph bench (one application view), then the one measured chart, then closed disclosures for methods, reproduction, limits, evidence, sources and licenses. All columns stack below 60rem and under enlarged text.

## Signature visualisation

Walk strip: a path binding is drawn as a row of account stops joined by transfer links labelled with their transfer id. In the paper half, the two ALL SHORTEST TRAIL bindings for Dave to Aretha to Mike sit above the shorter walk that only a shortest-first order would pick; that walk's repeated transfer is drawn as a doubled link and the walk is inked in ochre. On the bench, the selected graph's eligible two-segment tuples are a tally of cells, with the discordant cells filled in ochre. Cells are counts, not positions.

## Control states

Buttons and selects: 44px minimum, 1px ink hairline, panel fill; hover darkens the fill one step; focus is a 3px ink outline offset 2px; pressed state on toggles shown by fill and aria-pressed; disabled at 50% ink with no pointer. The condition switch is two radio buttons. Loading shows a status line with aria-busy; failure shows an explained error and a Retry button.

## Motion

One user-started step-through on the bench: "Step through graphs with changed answers" moves the selection through the graphs in the chosen condition that have at least one discordant tuple, one per 900ms, then stops. Pause and Reset sit beside it; a hidden tab pauses it. Under reduced motion the Play control is hidden and the Previous and Next buttons do the same job by hand. No load animation.

## Copy tone

Plain sentences, numbers with denominators, setting named in every heading. The inconclusive result is stated as inconclusive. The Section 5.2 difference sits in the study half and is framed as a difference in how we read Figure 1.

## Data rule

Headline numbers come from claims.json through data.json. Per-graph counts come from results/extension/progress.jsonl, which the separate validator passed; build/project_data.py refuses to build if a validated input hash changed, and build/check_projection.py compares every projected field back to its source. Walk strips come from results/logs/baseline-run1.json.

## References and the decision each informed

1. The paper's Figure 1 (accounts, owners and transfers): the world, and the decision to reuse its own ids (a1 to a6, t1 to t8) rather than invent labels.
2. Printed bank transfer statements: fixed id column, tabular figures and a quiet grey-green ground instead of a white app canvas.
3. Line diagrams on metro platform signs (stops on one straight line, joined by a single stroke): the walk strip, since a path is read in order.
4. One-dimensional dot strips from Tufte's work on small data: the single chart, 49 dots per condition on one rate axis with the mean marked, instead of bars that hide the many zero-rate graphs.
5. Unslop signs list (Damir Sokolovsky, CC BY 4.0): the review pass after the screenshots, and the rule of one accent used in one place.
