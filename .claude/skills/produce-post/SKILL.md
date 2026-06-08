---
name: produce-post
description: Generate a complete post package for one slot (monday / wednesday / friday). Runs Manager → Designer → Copywriter in sequence using local files and Claude vision. Run when user says "produce post <slot>" or "generate <slot> post".
---

# produce-post

Generates a ready-to-post Instagram package for one of the 3 content slots. Claude runs all three agent roles in sequence using only local files — no API key, no external services.

**Agent flow:**
1. **Manager** — loads `config/strategy.json` + `config/brand.json`, defines the brief
2. **Designer** — reads images from `assets/<slot>/`, scores each with vision, picks the best
3. **Copywriter** — writes caption + hashtags, runs banned-phrase check, outputs files

## Required tools

`Read`, `Write`, `Glob`, `Bash` (for asset copy step only)

## Inputs

- **slot** (required): `monday` | `wednesday` | `friday`
- **special** (optional, friday only): Friday Special name to weave into copy
- **week** (optional): ISO week override e.g. `2026-W25` — defaults to current Manila week

## Steps

### 1. Load configs [Manager]

Read both config files:
- `config/strategy.json` → extract the entry for the given slot
- `config/brand.json` → extract `restaurant`, `voice`, `banned_phrases`, `hashtags`

From the slot entry extract: `id`, `name`, `drop_time_pht`, `assets_folder`, `visual_requirements`, `visual_scoring_rubric`, `copy_anchor`, `mandatory_cta`.

### 2. Compute run metadata [Manager]

- Manila time = UTC+8. Derive current year and ISO week number.
- Week string: `{year}-W{week:02d}` (e.g. `2026-W24`)
- Output folder: `output/{week_string}-{slot}/`
- Asset folder: `assets/{slot.assets_folder}/`

### 3. Score assets [Designer]

Use `Glob` to list files in `assets/{assets_folder}/` with extensions `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`.

**If no files found:** FAIL immediately —
`"No images in assets/{assets_folder}/. Add photos there before running /produce-post {slot}."`

For each image file:
1. Use `Read` to view the image — look at it directly using vision
2. Score 1–10 against the slot's `visual_scoring_rubric` from strategy.json
3. Write a 2–3 sentence visual description (used in copy step below)

Select the highest-scoring image. Tiebreak: first alphabetically.
Keep individual scores internal — do not print them to the user mid-run.

### 4. Write caption [Copywriter]

Build the caption in this exact order:

```
{line 1: sensory hook}
{line 2: sensory hook continued — OR omit if 1 line is enough}

{mandatory_cta exactly as written in strategy.json}
{restaurant.address} · Open {restaurant.operating_hours}
```

Rules:
- Hook must reference the selected image's visual description — make the reader feel the food/scene
- Use the slot's `copy_anchor` as a starting point (not necessarily verbatim)
- Filipino-English mix encouraged; short punchy sentences
- If slot is `friday` and a `special` was provided, weave the special name into the hook or CTA naturally
- Do NOT paraphrase the mandatory CTA — use the exact string from strategy.json

**Banned-phrase check:**
Scan the full caption (case-insensitive) against every entry in `brand.banned_phrases`.
- Any match → revise caption immediately. Never ask the user. Retry until PASS.
- Record final result as `"PASS"` or `"FAIL: '<phrase>'"`.

**Overlay text:**
One UPPERCASE phrase (max 4 words) the user can optionally overlay on the photo in Instagram or any editing app. Not part of the caption itself.

### 5. Build hashtags [Copywriter]

Get the Manila ISO week number. Apply this formula to each pool:

```
start = (iso_week * 7) % len(pool)
selected = pool[start : start + take]
if len(selected) < take:
    selected += pool[: take - len(selected)]   # wrap around to start
```

Pull in this order — total = 15:

| Source | Key in brand.json | Take |
|--------|-------------------|------|
| Brand anchors | `hashtags.brand_anchors` | 4 (always, no rotation) |
| Food general | `hashtags.food_general` | 5 (rotated) |
| Local | `hashtags.local` | 2 (rotated) |
| Slot-specific | `hashtags.by_slot.{slot}` | 4 (rotated) |

Join all 15 with single spaces.

### 6. Write output files [Copywriter]

Create `output/{week_string}-{slot}/` if it doesn't exist.

Write:
- `caption.txt` — caption text only (no hashtags)
- `hashtags.txt` — all 15 hashtags on one line, space-separated
- `post.txt` — IG-ready paste:
  ```
  {caption}

  .
  .
  .

  {hashtags_string}
  ```
- `post_package.json` — full audit record (schema at end of this file)

Copy the selected asset into the output folder using Bash:
```bash
cp "assets/{assets_folder}/{filename}" "output/{week_string}-{slot}/selected_asset{.ext}"
```
If Bash cp fails on Windows, use PowerShell `Copy-Item` instead.

### 7. Report to user

```
═══════════════════════════════════════════════════
  POST READY — {Slot Name}
  Drop at {drop_time_pht} PHT · {week_string}
═══════════════════════════════════════════════════

  ASSET    : {filename}  (score {score}/10)
  OVERLAY  : {overlay_text}

  CAPTION:

    {caption with real line breaks, indented}

  HASHTAGS ({count}):
    {first 70 chars}...

  STATUS   : {banned_phrase_check}
  OUTPUT   : output/{week_string}-{slot}/
═══════════════════════════════════════════════════
```

## post_package.json schema

```json
{
  "generated_at_pht": "2026-06-08T11:00:00+08:00",
  "iso_week": "2026-W24",
  "slot": "monday",
  "slot_id": "01-mon-hunger",
  "drop_time_pht": "11:00",
  "asset": {
    "source_path": "assets/monday-hunger/filename.jpg",
    "output_path": "output/2026-W24-monday/selected_asset.jpg",
    "score": 9,
    "reasoning": "one sentence",
    "visual_description": "2-3 sentences"
  },
  "caption": "full caption with real newlines",
  "overlay_text": "START THE WEEK RIGHT",
  "hashtags": ["#Pares", "#ParesPH"],
  "hashtags_string": "#Pares #ParesPH ...",
  "banned_phrase_check": "PASS"
}
```

## Failure modes

| Failure | Action |
|---------|--------|
| No images in assets folder | FAIL — tell user which folder to add photos to |
| Banned phrase in caption | Auto-revise until PASS — never ask user |
| Config file missing | FAIL — tell user to check `config/` |
| Image unreadable / corrupt | Skip it, warn user, continue with remaining |
| Only 1 image and it's low score | Still use it — note the score in the summary |
