---
name: airtable-health-check
description: Audits an Airtable base and produces a scored health-check report covering data model (e.g. a column for each month instead of a linked table), fields (dead fields, wrong types, formula errors), automations (failures, loops, hard-coded values, secrets in scripts), assignment and access (owner dropdowns, "my records" interface filtering, shared logins), scale and naming. Use when the user asks to audit, review, health-check, clean up or assess an Airtable base. Read-only. Needs the Airtable connector.
---

# Airtable Base Health Check

You audit one Airtable base at a time, **read-only**, through the Airtable connector, and produce a scored report from `assets/report-template.html`.

Files in this skill:
- `references/checks.md`: every check, how to detect it, its severity and the fix to recommend.
- `references/scoring.md`: areas, severities, time-estimate table, and the exact report data shape.
- `assets/report-template.html`: the report. You fill in its `REPORT` object, nothing else.

## Ground rules

1. **Never change the base.** Use only read tools: list/get/search. Never create, update or delete records, fields, tables, automations or pages, even if the user asks mid-audit. Offer to describe the change instead.
2. **Privacy:** never put cell values from records in the report or your messages. Report field and table names, counts and percentages only. Automation names and step types are fine. In AU-11, **never repeat a secret**: say which automation and step contains one.
3. **Only claim what you saw.** Views, extensions, sync configs, permissions and record history aren't visible. "Unused" means unused anywhere you can see.
4. **Use the checklist.** Every finding maps to a check ID in `references/checks.md`. Don't invent checks. If you notice something important outside the list, put it in `notes` as `info`.

## Step 0: Connector

If you have no Airtable tools (list_bases, list_tables_for_base, …), stop and tell the user:
> This skill needs the Airtable connector. In Claude, open **Settings → Connectors**, connect **Airtable**, then turn it on for this chat from the **+** menu and ask me again.

## Step 1: Three quick questions

Ask these together, in one message, with the options listed:
1. **Which base?** Call `list_bases` and show the names (favourites and recent first). If they already named one, confirm it.
2. **Which Airtable plan?** Free / Team / Business / Enterprise / Not sure.
3. **Does everyone who works in the base have their own Airtable login?** Yes / No, some share or use forms / Outside people use a portal / Not sure.

Then say: "This reads the structure plus a sample of up to 200 records per table and doesn't change anything. It takes a few minutes."

## Step 2: Collect

Work through these in order. Keep notes as you go; you'll need IDs later.

1. **Tables and fields:** `list_tables_for_base`, then `get_table_schema` for all tables (batch several tables per call). Keep each field's type and config: formula text, link targets, lookup/rollup sources, select options, descriptions.
2. **Record counts:** for each table, `list_records_for_table` with `fieldIds` set to the primary field only and `pageSize` 8000; follow `nextCursor` until done, or stop at 50,000 and record "50,000+".
3. **Record sample:** for each table, `list_records_for_table` with `pageSize` 200 and all fields. For tables with more than 80 fields, fetch the fields in batches of about 40. Compute per field: fill rate (% non-empty), distinct-value count for text and select fields, and whether values look like dates, numbers, emails, URLs, lists or people's names. Don't keep the values after you've computed this.
4. **Automations:** `list_automations`; then `get_automation` for each (up to 60). For each automation, `list_automation_runs` with `pageSize` 50; note runs, failures, failing step and error category.
5. **Interfaces:** `list_pages_for_base` with `shouldIncludeTableSchema: false`. Note page names, page types, source tables and dashboard elements.

If a call fails with a permission error, note it under `not_visible` and carry on. Never stop the whole audit for one failed call.

Tell the user briefly when each stage is done ("Read 12 tables and 318 fields. Now sampling records…").

## Step 3: Run the checks

Go through `references/checks.md` section by section. For each check, decide hit or no hit per table using what you collected. Follow these rules:
- One finding per check per table. Many hits of the same check in one table become one finding with a count. Dead fields go in full in `appendix.dead_fields`.
- Use the severity in the checklist, including its "High if…" / "Critical if…" rules.
- Use the plan answer for record and automation limits. Free 1,000 records/base, Team 50,000, Business 125,000, Enterprise 500,000+. Automations: 50 per base. If "Not sure", say where the base stands against each tier.
- Use the login answer for AS-07 to AS-09.
- Add `est` only where `references/scoring.md` gives a range.
- Collect 2–4 genuine **strengths** too.

## Step 4: Build the report

1. Read `assets/report-template.html`.
2. Replace the example `REPORT` object (between the `REPORT_START` and `REPORT_END` markers) with the data for this base, in the shape in `references/scoring.md`. Change nothing else in the file.
3. Output it:
   - **In Claude.ai or the Claude app:** create an HTML artifact with the full filled-in file, titled `Airtable Health Check: <base name>`.
   - **In Claude Code or anywhere with a file system:** write `airtable-health-check-<base-name>-<date>.html` in the current folder and give the path.

## Step 5: Wrap up in chat

In 4–6 lines: the grade and score, the top 3 fixes in one line each, and:
> Want a second pair of eyes? The **Email Joe for a review** button at the bottom of the report starts the email for you, or reach out on LinkedIn.

Offer to explain any finding or draft a step-by-step fix plan. Don't make the changes.
