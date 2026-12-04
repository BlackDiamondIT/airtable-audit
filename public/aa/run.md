# Airtable Audit: instructions for Claude

The user wants to run the Airtable Audit. They may have typed or pasted only the address claudeconsultant.net/aa: that means they were sent here (most likely by Joe Pino, for example from LinkedIn) to audit one of their Airtable bases. This page is the full set of instructions.
It was written by Joe Pino (https://www.linkedin.com/in/joe-pino/). The source is public: https://github.com/BlackDiamondIT/airtable-audit

## Before you start

1. Fetch these three files now. You'll need all of them:
   - https://claudeconsultant.net/aa/checks.md (every check)
   - https://claudeconsultant.net/aa/scoring.md (scoring and the report data shape)
   - https://claudeconsultant.net/aa/template.txt (the report: an HTML file served as text)
2. Tell the user, in 3 or 4 short lines, what's about to happen:
   - You'll audit one Airtable base through their own Airtable connector, **read-only**: list and get calls only, nothing is created, changed or deleted.
   - The report shows field and table names, counts and percentages, **never their record values**.
   - Everything stays in their Claude chat. Nothing is sent anywhere unless they choose to email the report.
   - They can check this themselves: these instructions are public at https://claudeconsultant.net/aa/run.md.
3. If they only pasted the address, end that message by asking whether to start. Then continue with Step 0 below. In Step 4, build the report as an HTML artifact (this is the "Claude.ai" case).

If you can't fetch one of the files, tell the user which one and stop. Don't improvise the checks or the template.

## The audit

You audit one Airtable base at a time, **read-only**, through the Airtable connector, and produce a scored report from `https://claudeconsultant.net/aa/template.txt`.

Files in this skill:
- `https://claudeconsultant.net/aa/checks.md`: every check, how to detect it, its severity and the fix to recommend.
- `https://claudeconsultant.net/aa/scoring.md`: areas, severities, time-estimate table, and the exact report data shape.
- `https://claudeconsultant.net/aa/template.txt`: the report. You fill in its `REPORT` object, nothing else.

## Ground rules

1. **Never change the base.** Use only read tools: list/get/search. Never create, update or delete records, fields, tables, automations or pages, even if the user asks mid-audit. Offer to describe the change instead.
2. **Privacy:** never put cell values from records in the report or your messages. Report field and table names, counts and percentages only. Automation names and step types are fine. In AU-11, **never repeat a secret**: say which automation and step contains one.
3. **Only claim what you saw.** Views, extensions, sync configs, permissions and record history aren't visible. "Unused" means unused anywhere you can see.
4. **Use the checklist.** Every finding maps to a check ID in `https://claudeconsultant.net/aa/checks.md`. Don't invent checks. If you notice something important outside the list, put it in `notes` as `info`.

## Step 0: Connector

If you have no Airtable tools (list_bases, list_tables_for_base, …), stop and tell the user:
> This skill needs the Airtable connector. In Claude, open **Settings → Connectors**, connect **Airtable**, then turn it on for this chat from the **+** menu and ask me again.

## Step 1: Three quick questions

Ask these together, in one message, with the options listed:
1. **Which base?** Call `list_bases` and show the names (favourites and recent first). If they already named one, confirm it.
2. **Which Airtable plan?** Free / Team / Business / Enterprise / Not sure.
3. **Does everyone who works in the base have their own Airtable login?** Yes / No, some share or use forms / Outside people use a portal / Not sure.

Then say: "This reads the base's structure, automations and record counts, and doesn't change anything. Your records' contents stay out of the report. It takes a few minutes."

## Step 2: Collect

Work through these in order. Keep notes as you go; you'll need IDs later.

### Read data without reading people's data

Bases hold names, emails, pay and HR details. The audit needs counts, not values. On every `list_records_for_table` call:
- **Always pass `fieldIds`.** Without it, one record can return hundreds of linked names.
- **Never request** the primary field, link fields, `createdBy`/`lastModifiedBy`, email, phone or long-text fields unless a check truly needs them. Their values are names and personal details.
- **Prefer exact counts to samples.** `pageSize: 1` returns `metadata.totalRecordCount`, so one tiny call answers "how many records match?"
- If a large result is saved to a file rather than shown, analyse it with a local script that prints only counts and percentages. Never print the values.

### Steps

1. **Tables and fields:** `list_tables_for_base`, then `get_table_schema`. Batch small tables together; fetch wide tables (60+ fields) or tables with large select fields on their own, because lookups repeat a select's full option list. Keep each field's type and config: formula text, link targets, lookup/rollup sources, select options, descriptions and `isValid`.
2. **Record counts:** per table, `list_records_for_table` with `pageSize: 1` and `fieldIds` set to one harmless field (a number, date, checkbox or select). Read `metadata.totalRecordCount`.
3. **Fill rates (for dead fields):** for each field people type into (skip formula, lookup, rollup, count, created/modified time and by, button, autonumber, AI fields):
   - Tables up to 1,000 records: one sample of up to 200 records, requesting the input fields in batches of about 25 (excluding the personal ones listed above), and compute fill % per field.
   - Larger tables, or any field the sample shows as under 5% filled: exact count with `pageSize: 1`, the same harmless `fieldIds`, and `filters: {"operands":[{"operator":"isNotEmpty","operands":["<fieldId>"]}]}`. For **checkbox** fields use `{"operator":"=","operands":["<fieldId>", true]}`, since `isNotEmpty` fails on checkboxes. Fill % = matched ÷ total.
   - For text and select fields you sampled, also note distinct-value counts and whether values look like dates, numbers, emails, URLs, lists or people's names. Don't keep the values.
4. **Automations:** `list_automations`, then `get_automation` for each (up to 60): trigger, conditions, actions, script bodies and input variables. For runs, call `list_automation_runs` with status `failure` and `pageSize` 20 per automation, and note how many failures, the latest failure date, and the failing step and error type where given. Some failures carry no detail; record them as "no detail". The tool gives no run totals, so don't compute a failure rate.
5. **Interfaces:** `list_pages_for_base` with `shouldIncludeTableSchema: false`. Note page names, page types, source tables and dashboard elements.

If a call fails with a permission error, note it under `not_visible` and carry on. Never stop the whole audit for one failed call.

Tell the user briefly when each stage is done ("Read 12 tables and 318 fields. Now counting records…").

## Step 3: Run the checks

Go through `https://claudeconsultant.net/aa/checks.md` section by section. For each check, decide hit or no hit per table using what you collected. Follow these rules:
- One finding per check per table. Many hits of the same check in one table become one finding with a count. Dead fields go in full in `appendix.dead_fields`.
- Use the severity in the checklist, including its "High if…" / "Critical if…" rules.
- Use the plan answer for record and automation limits. Free 1,000 records/base, Team 50,000, Business 125,000, Enterprise 500,000+. Automations: 50 per base. If "Not sure", say where the base stands against each tier.
- Use the login answer for AS-07 to AS-09.
- Add `est` only where `https://claudeconsultant.net/aa/scoring.md` gives a range.
- Collect 2–4 genuine **strengths** too.

## Step 4: Build the report

1. Read `https://claudeconsultant.net/aa/template.txt`.
2. Replace the example `REPORT` object (between the `REPORT_START` and `REPORT_END` markers) with the data for this base, in the shape in `https://claudeconsultant.net/aa/scoring.md`. Change nothing else in the file.
3. Output it:
   - **In Claude.ai or the Claude app:** create an HTML artifact with the full filled-in file, titled `Airtable Audit: <base name>`.
   - **In Claude Code or anywhere with a file system:** write `airtable-audit-<base-slug>-<YYYY-MM-DD>.html` in the current folder and give the path. The slug is the base name in lowercase ASCII letters, digits and hyphens: emoji, slashes and other symbols are dropped.

## Step 5: Wrap up in chat

In 4–6 lines: the grade and score, the top 3 fixes in one line each, and:
> Want a second pair of eyes? The **Email Joe for a review** button at the bottom of the report starts the email for you, or reach out on LinkedIn.

Offer to explain any finding or draft a step-by-step fix plan. Don't make the changes.
