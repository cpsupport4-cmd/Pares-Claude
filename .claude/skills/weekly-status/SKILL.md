---
name: weekly-status
description: Read-only dashboard showing which of the 3 slots have been generated this week. Run when user says "weekly status", "what's generated", or "what's ready".
---

# weekly-status

Shows a quick table of the current week's 3 content slots and their generation state. Read-only — never writes anything.

## Required tools

`Glob`, `Read` — no writes, no MCPs, no Bash.

## Inputs

- **week** (optional): ISO week override e.g. `2026-W25` — defaults to current Manila week

## Steps

1. Determine current Manila date (UTC+8) and ISO week string (`{year}-W{week:02d}`)
2. For each slot (`monday`, `wednesday`, `friday`):
   - Use `Glob` to check if `output/{week_string}-{slot}/post_package.json` exists
   - If yes (`generated`): `Read` the JSON to get `drop_time_pht`, `asset.filename`, `asset.score`, `banned_phrase_check`
   - If no (`missing`): state = missing
3. Determine today's Manila day of week — is it a posting day?
4. If today is a posting day, identify which slot and whether it's generated

## Output format

Print verbatim — do not summarize or add commentary.

```
Weekly status — {week_string}
Today: {Weekday} {YYYY-MM-DD} PHT

| Slot               | Drop (PHT) | State     | Asset                      | Check |
|--------------------|------------|-----------|----------------------------|-------|
| Monday Hunger      | 11:00      | generated | pares_bowl.jpg (9/10)      | PASS  |
| Cravings Wednesday | 10:30      | missing   | —                          | —     |
| Gimik Friday       | 17:00      | missing   | —                          | —     |

Generated: 1/3 · Missing: 2/3

TODAY'S NUDGE: Cravings Wednesday has no post yet. Drop is 10:30 PHT.
Run '/produce-post wednesday' to generate it.
```

**Nudge rules:**
- If today is Mon/Wed/Fri and that slot is `missing` → show the nudge with the slot name and drop time
- If today is Mon/Wed/Fri and that slot is `generated` → replace nudge with: `TODAY: {Slot Name} is ready. Drop at {time} PHT.`
- If today is Tue/Thu/Sat/Sun → omit the nudge line entirely

## Failure modes

| Failure | Action |
|---------|--------|
| `output/` folder doesn't exist | All 3 slots show `missing` — still print the table |
| JSON exists but is malformed | Mark that slot as `generated (unreadable)` |
