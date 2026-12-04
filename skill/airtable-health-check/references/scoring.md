# Scoring, estimates and the report data

## Areas and weights

| Area key | Area | Checks | Weight |
|---|---|---|---|
| `data_model` | Data model | DM-xx | 30% |
| `fields` | Fields | FD-xx | 20% |
| `automations` | Automations | AU-xx | 25% |
| `assignment` | Assignment & access | AS-xx | 10% |
| `scale` | Scale & performance | SP-xx | 10% |
| `hygiene` | Reporting, interfaces & hygiene | RI-xx, HY-xx | 5% |

## Severity

| Severity key | Meaning | Points off its area |
|---|---|---|
| `critical` | Breaks things or loses data now, or will soon | 15 |
| `high` | Costs real time or money every week, or blocks reporting | 8 |
| `medium` | Debt that slows building and confuses users | 3 |
| `low` | Tidiness and conventions | 1 |
| `info` | Advice only. Shown in the report, never scored | 0 |

You do **not** compute scores. The report template computes them from the findings you list, using these rules:
- Each area starts at 100, with a floor of 0.
- A check counts at most 3 times per table. Further findings of the same check in the same table are shown but not scored.
- Overall = weighted average. Grades: A 90+, B 75–89, C 60–74, D 40–59, F under 40.

So: list **one finding per check per table**. When a check applies to the base as a whole (e.g. AS-04, AU-08, HY-03), make one finding with `table` set to `"Base-wide"` and name the tables in `where`. When a check hits many fields in one table (e.g. 30 dead fields), make **one** finding that names the count and puts the full list in the appendix.

## Rough time-lost estimates

Only on `high` and `critical` findings. Always use these ranges, never invent your own. The template labels them "rough estimate".

| Check(s) | Estimate to show |
|---|---|
| DM-01, DM-02 (repeated columns or field groups) | 2–6 hrs/month (manual reporting, adding columns each period) |
| DM-05 (same data in two places) | 1–4 hrs/month (reconciling copies) |
| DM-07 (split tables of the same thing) | 2–5 hrs/month (duplicate upkeep, merged reporting) |
| FD-01 high variant (15+ dead fields in a table) | 1–2 hrs/month (confusion, slower building) |
| FD-08 (formula/lookup errors) | 1–3 hrs/month (wrong numbers, manual checks) |
| AU-01 (failing automations, failures in the last 30 days) | 1–2 hrs per 10 failed runs, plus work that silently didn't happen. `null` when every failure is older |
| AS-01 high variant (dropdown owner + interfaces) | 1–3 hrs/month (manual filtering per person) |
| AU-05, AU-11, AS-07, SP-01 | No time estimate. Show the risk instead: `null` hours, and say the risk in `detail` |

## Report data (what you fill in)

Fill the `REPORT` object in `assets/report-template.html` with exactly this shape. Keep every string plain text: no HTML, no cell values from the user's records.

```json
{
  "base": {
    "name": "Ops Hub",
    "audited_at": "2026-12-05",
    "plan": "Team",
    "own_logins": "Yes",
    "tables": 12,
    "fields": 318,
    "records_counted": 14250,
    "automations": 23,
    "interface_pages": 7,
    "sample_size": 200
  },
  "verdict": "A solid base with two structural issues that will make reporting harder every month.",
  "strengths": [
    "Every table has a readable primary field.",
    "All 23 automations ran without failures in their recent history."
  ],
  "top_fixes": [
    { "id": "DM-01", "table": "Clients", "why": "Monthly revenue lives in 12 columns, so every new year means new fields and no trend reporting." }
  ],
  "findings": [
    {
      "id": "DM-01",
      "area": "data_model",
      "severity": "high",
      "title": "Revenue stored in a column per month",
      "table": "Clients",
      "where": "Jan Revenue … Dec Revenue (12 fields)",
      "detail": "12 currency fields differ only by month name.",
      "fix": "Create a Monthly Revenue table linked to Clients (Client, Month, Amount) and use rollups for totals.",
      "est": "2–6 hrs/month"
    }
  ],
  "notes": [
    { "id": "AS-09", "text": "Interface pages filter to the current user. That hides records but isn't security: make those people interface-only collaborators." }
  ],
  "appendix": {
    "dead_fields": [ { "table": "Clients", "field": "Old Status", "fill_pct": 0 } ],
    "automation_runs": [ { "name": "New lead → Slack", "runs": "n/a", "failures": 0, "last_error": "" } ],
    "record_counts": [ { "table": "Clients", "records": "1,204" } ],
    "not_visible": [ "Views and their filters", "Extensions", "Sync configurations", "Collaborator permissions", "Record history" ]
  }
}
```

Rules:
- `top_fixes`: up to 5, picked from `findings`, most important first: severity, then how many people or processes it touches, then how cheap the fix is. `why` is one sentence in business terms.
- `strengths`: 2–4 real positives. Every base gets some. Be specific.
- `notes` holds `info` items (AS-08, AS-09 and similar). Don't repeat them in `findings`.
- Severity keys are lowercase: `critical`, `high`, `medium`, `low`.
- Area keys must match the table above, or the finding won't be scored.
- `automation_runs[].runs` is `"n/a"` unless you actually counted all runs: the runs tool gives no totals. `failures` is the number of failed runs found; `last_error` is the error type and date, never record data.
