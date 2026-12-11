# AI Feature P&L — UPI Consumer Payments Portfolio

A portfolio prototype that shows a product manager deciding whether an AI help feature
on a **failed or pending UPI payment screen** is worth what it costs.

> **Synthetic, illustrative.** All data is synthetic, generated from
> `config/assumptions.yaml` with a fixed seed. Nothing here is real or company data.

The full 2-minute tour (funnel first) is written in Phase 10. Until then, the pipeline
is a skeleton:

```bash
python3 run.py all     # regenerate + run SQL + workbook + simulate + experiment + sizing + tests
python3 -m pytest      # checks and reconciliation
```

See `AGENTS.md` for the rules, stack and layout, and `docs/adr/` for decision records.
