# Science Chart Craft — source-value data charts with verifiable mapping

A Skill for the Playground task **科研数据图表生成与编辑** (creating and editing
scientific data figures). It turns a real source table into a publication-grade
chart whose every glyph can be traced back to a source value, and proves the
mapping by reading the geometry back out of the rendered SVG.

The failure this skill exists to prevent: a figure that *looks* right but whose
bar heights, point positions, colours, sector angles or error-bar lengths do not
correspond to the source numbers.

## What it does

1. **Data → glyph mapping** — the agent writes a `chart spec` (a JSON contract,
   see `references/chart-spec.md`) with every value's source locator (file /
   table / row / column). `chartgen.py` renders it and writes a
   `*.glyphs.json` audit trail mapping each value to its SVG geometry.
2. **Journal style profiles** — `references/styles/{nature,ieee,plos,default}.json`
   encode fonts, line widths, colours, panel layout and margins as reusable
   config, not one-off tweaks.
3. **Read-back verification** — `verify_svg.py` re-measures glyph geometry from
   the SVG itself, re-derives the pixel→value calibration from the SVG's own
   tick marks, and checks bar heights, point positions, error-bar extents,
   heatmap colours, pie angles, editable-text presence and font-size ranges.
   A figure that fails read-back must not be delivered.
4. **Editable vector + compliant export** — outputs SVG (text kept as `<text>`,
   never outlined), vector PDF (`pdf.fonttype=42`, selectable text) and 300 dpi
   PNG, with per-format export status recorded.

Supported chart types: `bar`, `grouped_bar`, `line`, `scatter`, `heatmap`,
`pie`, `box` (multi-series where the type allows).

## Layout

```
SKILL.md                       # agent-facing workflow (start here)
README.md                      # this file
CASE-STUDY.md                  # what a "correct" chart is checked against
scripts/
  chartgen.py                  # spec + style -> SVG/PDF/PNG + glyphs.json + render_report.json
  verify_svg.py                # read-back verification of the rendered SVG
  init_result.py               # contract-shaped result.json scaffold (floor deliverable)
  check_result.py              # result.json vs. case output_contract validation
  smoke_test.py                # end-to-end self-check on the bundled examples
references/
  chart-spec.md                # spec format, value rules, chart-type decision table
  journal-profiles.md          # profile selection and what each key controls
  exceptions.md                # failure/exception matrix (detection, disposition, recording)
  styles/{nature,ieee,plos,default}.json
examples/transformer-benchmark/ # worked example on real published data (arXiv:1706.03762)
demo/                          # two extra example specs (scatter, heatmap)
GITHUB_URL.txt
```

## Requirements

- Python 3.9+ with `matplotlib` (>= 3.7) and `numpy`; stdlib otherwise.
- No network access needed; scripts run in place (all paths are absolute under
  `/skills/weekly-skill/...` at runtime).
- Fonts: chartgen filters the style profile's font fallback chain against the
  installed fonts and records what was missing in `render_report.json`
  (`fonts_requested_but_missing`). CJK labels need a CJK font installed; check
  the render report when glyphs might be boxes.

## Quick start (the full chain)

```
python scripts/chartgen.py --spec examples/transformer-benchmark/spec.json \
    --style references/styles/nature.json --outdir out/
python scripts/verify_svg.py --svg out/transformer_wmt_bleu.svg \
    --glyphs out/transformer_wmt_bleu.glyphs.json \
    --style references/styles/nature.json
python scripts/smoke_test.py      # run chartgen+verify on every bundled example
```

Contract handling (run at case start / end):

```
python scripts/init_result.py --case /input/case.json --work /app/work --output /app/output
python scripts/check_result.py --case /input/case.json --result /app/output/result.json
```

`init_result.py` mirrors the case's `output_contract` whether it is a dict, a
list, or absent (absent → a default contract), so every contract field is
present at top level from the very first write.

## Method

The core idea is **compile, then verify against the compiled output**: the spec
is a semantic description with no pixel coordinates; `chartgen.py` is the
deterministic compiler; `verify_svg.py` is the independent reader that measures
the result and compares against the source values. The agent's scientific
judgement is exercised at two points only — extracting the data table and
writing the spec (Step 1), and inspecting the rendering for what automation
cannot see (Step 4: collisions, legend placement, readability).

## Limitations

- This skill does **not** choose statistical methods or judge whether a
  significance calculation is correct (that is the data-analysis direction's
  responsibility). It renders whatever values/error meanings the source states
  and checks the *mapping*, not the statistics.
- Missing source cells become `null`, never 0 and never interpolated.
- Pie charts are only for shares that sum to a whole; bar charts must not use a
  truncated y-axis (start at 0) unless the truncation is stated in `notes`.
- `verify_svg.py` reads the SVG geometry; it requires matplotlib's deterministic
  SVG output (which chartgen.py guarantees).

## Maintenance / self-check

Run `python scripts/smoke_test.py` after any change — it renders and verifies
every bundled example and fails on any regression. See
`examples/transformer-benchmark/run.md` for the expected example outputs.
