# llm-spend-tracker-lite

**Know what your LLM APIs are costing you — in one command, zero dependencies.**

Every team running on OpenAI / Anthropic / DeepSeek / Gemini APIs eventually gets
the same surprise: a bill that doubled and nobody knows which model did it.
This tool answers that in 2 minutes from any usage CSV.

```bash
python3 llm_spend_tracker_lite.py --csv usage.csv --budget 200
```

```
LLM spend: $72.50 / budget $200.00

By provider:
  openai               $     39.25  (54.1%)
  anthropic            $     30.85  (42.6%)
  ...

Top models:
  gpt-4o               $     37.30
  claude-opus          $     22.75
```

## What it does

- **Aggregates spend** by provider and by model from any CSV
  (provider exports or your own sheet — tolerant of column-name variants
  and `$`/comma-formatted numbers)
- **Budget alert**: pass `--budget` and it exits with code `1` when you're
  over — drop it into cron or CI and get a passive spend alarm
- **`--json`** for machine-readable output
- **Pure Python stdlib** — no pip install, works on Python 3.8+, runs anywhere

## CSV format

Only one column is required: `cost`. Recognized (case-insensitive) headers:
`provider, model, date, cost, currency, tokens_in, tokens_out, project` —
extra columns are ignored, missing provider/model default to `unknown`.
A `sample_usage.csv` is included so you can test-drive it immediately.

## Exit codes

| code | meaning |
|------|---------|
| 0    | ok (under budget or no budget given) |
| 1    | over budget — wire this into your alerting |
| 2    | bad args / unreadable file |

## Cron example

```cron
0 9 * * 1 python3 /opt/llm_spend_tracker_lite.py --csv /opt/usage.csv --budget 200 || echo "LLM spend over budget" | mail -s "ALERT" you@team.com
```

---

## Need more?

The **Pro edition — [LLM Spend Tracker ($19)](https://qiliang.gumroad.com/l/ninyd)** — adds:

- Multi-currency conversion (CNY / EUR / JPY … → USD)
- Per-project / per-app breakdown
- Month filtering and month-over-month trends
- Markdown & JSON reports, provider-name normalization (claude→anthropic, gpt→openai)

More zero-dependency CLI tools → <https://qiliang.gumroad.com>

## License

MIT — see [LICENSE](LICENSE).
