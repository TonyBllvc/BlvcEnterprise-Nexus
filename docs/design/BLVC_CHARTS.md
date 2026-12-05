# BLVC Charts — custom visualization library

No Recharts package installation. Build an internal, independently tested chart library, with a documented feature capability matrix. Target broad chart capabilities needed by the platform, delivered progressively; do not block the product by attempting to clone every third-party implementation in the first stage.

## Chart families

Cartesian: line, area, bar (vertical/horizontal/stacked), composed.
Polar: radar, pie/donut and radial.
Statistical: scatter, histogram, box plot, heatmap and distribution plots.
Financial/time-series: odds movement, time series and candlestick-style displays where relevant and correctly labelled.
Specialized: calibration/reliability, probability distributions, model comparison, team performance and matchup charts.

## Core engine responsibilities

Data normalization, domains, scales, coordinate transforms, tick/label layout, responsive sizing, axis/grid rendering, legends, tooltips, crosshair, annotations, reference lines, range brush, zoom/pan, series visibility, keyboard accessibility and deterministic formatting.

## Rendering

Use SVG for ordinary interactive/data-sized charts. Add Canvas rendering for high-point-count data where benchmarks show a meaningful advantage. Keep a common chart configuration/data API where possible. Handle device pixel ratio and resize cleanly.

## Capability matrix and staged delivery

1. Core scales/layout/SVG and line/area/bar.
2. Composed charts, tooltips, legends, multiple axes and responsive behaviour.
3. Statistical/polar charts and specialized calibration/market charts.
4. Zoom, brush, annotations, synchronized views and keyboard accessibility.
5. Canvas rendering, large-data performance and advanced animation.

Every capability has tests and a status in the capability register. Do not report a chart type as implemented until it exists and tests pass.

## Design integration

Consume central theme tokens and BLVC Motion. Do not hard-code brand colours. Provide chart loading, no-data, stale-data and degraded-source states. Always identify data periods, units, market and source where relevant.
