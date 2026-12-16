# vnalpha

VN Alpha Research: pre-registered study of 8 HOSE equity anomalies (Python 3.12, uv).

```bash
uv sync
uv run pytest -q                 # offline tests
uv run vnalpha download          # VCI adjusted prices (full refetch) + SSI stock-info (adjustment factors, exchange)
uv run vnalpha build             # panel, point-in-time universes, reports/data_quality.md
```

Data sources are undocumented endpoints (VCI gap-chart, SSI iBoard); `data/` is never committed.
`value` is approximate within a year; see `docs/decisions.md` and `reports/data_quality.md`.
