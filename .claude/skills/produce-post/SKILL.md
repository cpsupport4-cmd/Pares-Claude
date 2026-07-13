---
name: produce-post
description: Generate a complete post package for one slot (monday / wednesday / friday). Runs Manager → Designer → Copywriter → Design in sequence. Outputs caption, hashtags, files, 3 editable Canva AI drafts, and 2 fresh local HTML poster designs. Run when user says "produce post <slot>" or "generate <slot> post".
---

# produce-post

Generates a ready-to-post Instagram package for one of the 3 content slots. Claude runs all roles in sequence using local files and Canva MCP — no separate API key needed.

**Agent flow:**
1. **Manager** — loads `config/strategy.json` + `config/brand.json`, defines the brief
2. **Designer** — reads assets from `assets/<slot>/`, scores images with vision, picks the best
3. **Copywriter** — writes caption + hashtags, runs banned-phrase check, writes output files
4. **Design** — always produces BOTH visual outputs: (a) 3 editable Canva AI drafts using the brand kit + slot prompt, and (b) 2 fresh local HTML poster designs rendered to PNG

## Required tools

`Read`, `Write`, `Glob`, `Bash` (asset copy + `node screenshot.js` for HTML→PNG via Puppeteer), Canva MCP: `generate-design`, `create-design-from-candidate`, `move-item-to-folder`

## Inputs

- **slot** (required): `monday` | `wednesday` | `friday`
- **special** (optional, friday only): Friday Special name to weave into copy
- **week** (optional): ISO week override e.g. `2026-W25` — defaults to current Manila week

---

## Steps

### 1. Load configs [Manager]

Read both config files:
- `config/strategy.json` → extract the entry for the given slot
- `config/brand.json` → extract `restaurant`, `voice`, `banned_phrases`, `hashtags`, `canva`

From the slot entry extract: `id`, `name`, `drop_time_pht`, `assets_folder`, `visual_requirements`, `visual_scoring_rubric`, `copy_anchor`, `mandatory_cta`, `canva_prompt`.

From brand extract: `canva.brand_kit_id`, `canva.destination_folder_id`, `canva.draft_count`.

### 2. Compute run metadata [Manager]

- Manila time = UTC+8. Derive current year and ISO week number.
- Week string: `{year}-W{week:02d}` (e.g. `2026-W24`)
- Output folder: `output/{week_string}-{slot}/`
- Asset folder: `assets/{slot.assets_folder}/`

### 3. Score assets [Designer]

Use `Glob` to list files in `assets/{assets_folder}/` with extensions `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`.

- **Images found:** Use `Read` to view each image. Score 1–10 against the slot's `visual_scoring_rubric`. Write a 2–3 sentence visual description of the best one.
- **Only video(s) found (e.g. .mp4):** Select the video as the asset. Note it's a video — vision scoring not applicable. Use the filename as context for the visual description.
- **No files at all:** FAIL — `"No assets in assets/{assets_folder}/. Add a photo or video there before running /produce-post {slot}."`

Select the highest-scoring asset (or the only one available). Keep individual scores internal.

### 4. Write caption [Copywriter]

Build the caption in this exact order:

```
{line 1: sensory hook}
{line 2: optional second hook line}

{mandatory_cta exactly as written in strategy.json}
{restaurant.address} · Open {restaurant.operating_hours}
```

Rules:
- Hook references the selected asset's visual description
- Use the slot's `copy_anchor` as a starting point
- Filipino-English mix encouraged; short punchy sentences
- For friday slot with `special`, weave the special name in naturally
- Do NOT paraphrase the mandatory CTA — use exact string from strategy.json

**Banned-phrase check:** Scan caption (case-insensitive) against all entries in `brand.banned_phrases`. Any match → revise immediately, never ask the user. Record `"PASS"` or `"FAIL: '<phrase>'"`.

**Overlay text:** One UPPERCASE phrase (max 4 words) for the user to optionally add on the design in Canva.

### 5. Build hashtags [Copywriter]

Get the Manila ISO week number. Apply rotation formula to each pool:

```
start = (iso_week * 7) % len(pool)
selected = pool[start : start + take]
if len(selected) < take:
    selected += pool[: take - len(selected)]   # wrap around
```

Pull in this order — total = 15:

| Source | Key in brand.json | Take |
|--------|-------------------|------|
| Brand anchors | `hashtags.brand_anchors` | 4 (no rotation) |
| Food general | `hashtags.food_general` | 5 (rotated) |
| Local | `hashtags.local` | 2 (rotated) |
| Slot-specific | `hashtags.by_slot.{slot}` | 4 (rotated) |

Join all 15 with single spaces.

### 6. Write output files [Copywriter]

Create `output/{week_string}-{slot}/` if it doesn't exist.

Write:
- `caption.txt` — caption text only
- `hashtags.txt` — 15 hashtags, space-separated
- `post.txt` — IG-ready paste: `{caption}\n\n.\n.\n.\n\n{hashtags_string}`
- `post_package.json` — full audit record (schema below — write an initial version now, update with Canva data after Step 7)

Copy selected asset to output folder using Bash:
```bash
cp "assets/{assets_folder}/{filename}" "output/{week_string}-{slot}/selected_asset.{ext}"
```
If Bash cp fails on Windows, use `Copy-Item` via PowerShell.

### 7. Generate designs [Design]

**Always produce BOTH visual outputs** — Canva AI drafts (Part A) and fresh local HTML posters (Part B). This is the standard; do not skip either unless the user explicitly says so.

> **Optional fresh photo (Gemini):** A fresh photographic hero can be generated with `node generate-<slot>-*.js` (Gemini image gen) into `assets/<slot>/`. This currently requires a billing-enabled Gemini key — the free tier returns `429 RESOURCE_EXHAUSTED, limit: 0`. If it succeeds, use that photo as the asset; if it's quota-blocked, note it in `concept_note` and proceed with Parts A + B below.

---

#### Part A — Canva AI drafts

Create 3 editable Canva design variants for this post.

**Note on local assets:** Local files cannot be uploaded to Canva via URL. Generate designs without the asset — Canva's AI will create food-relevant visuals. The user swaps in their actual photo/video when they open the design in Canva.

**7a. Build the design prompt:**

Start with the slot's `canva_prompt` from `config/strategy.json`. Append:
- The generated overlay text: `"Text overlay: {overlay_text}"`
- The caption first line: `"Caption: {first line of caption}"`
- If friday + special: `"Feature: {special name}"`

Example combined prompt:
`"Pares restaurant Instagram food post, Clark Freeport Zone Pampanga. Filipino beef pares — rich brown broth... Text overlay: START THE WEEK RIGHT. Caption: Hot broth. Melt-in-your-mouth beef."`

**7b. Call `generate-design`:**

```
design_type: "instagram_post"
brand_kit_id: {brand.canva.brand_kit_id}
query: {combined prompt from 7a}
user_intent: "Generate 3 Pares restaurant Instagram post drafts for {slot} slot, week {week_string}"
```

**7c. Materialize 3 candidates:**

From the `generate-design` response, take the first 3 candidate IDs. For each:

1. Call `create-design-from-candidate`:
   ```
   job_id: {job_id from generate-design response}
   candidate_id: {candidate_id}
   user_intent: "Create editable Pares {slot} draft v{n} for {week_string}"
   ```
2. Capture the returned `design_id` and `edit_url`
3. Call `move-item-to-folder`:
   ```
   item_id: {design_id}
   to_folder_id: {brand.canva.destination_folder_id}
   user_intent: "Move Pares {slot} draft to Original Pares folder"
   ```

If `generate-design` returns fewer than 3 candidates, materialize however many are available.

**7d. Update `post_package.json`:**

Add the `canva_designs` array to the already-written `post_package.json`:

```json
"canva_designs": [
  { "index": 0, "design_id": "...", "edit_url": "...", "is_primary": true },
  { "index": 1, "design_id": "...", "edit_url": "..." },
  { "index": 2, "design_id": "...", "edit_url": "..." }
]
```

---

#### Part B — Fresh HTML posters

Build **2 fresh, on-brand HTML poster designs** into the output folder, then render them to PNG.

**7e. Write two `design-{n}.html` files** (1080×1350) using the Pares dark/warm/gold visual system:
- **design-1** — centered warm-gradient hero: kicker rule, emoji row, big two-line headline (white + gold accent), sub-copy (first two caption lines), red pill CTA (exact `mandatory_cta`), footer with `PARES.` wordmark + address + hours.
- **design-2** — asymmetric top "photo band" (radial-gradient stand-in + bokeh dots) with a red "Filling up fast"-style FOMO badge, headline anchored bottom-left, same sub-copy / CTA / footer.
- Reuse the prior week's `output/*-{slot}/design-*.html` as the template; swap in the new headline (from `overlay_text`), sub-copy, and any special. Keep palette: bg `#0e0805`, gold `#ffb13b`/`#ffd27a`, red CTA `#ce1126→#e4561c`.

**7f. Render to PNG** — write a `screenshot.js` (Puppeteer, headless, viewport 1080×1350, `deviceScaleFactor: 1`) that screenshots each `design-{n}.html` to `design-{n}.png`.

> **Ask before rendering:** Per user preference, ALWAYS confirm before running the Puppeteer HTML→PNG conversion. If the user declines, keep the `.html` files and set each `png` to `null` in the package.

**7g. Set the selected asset:** if PNGs were rendered, `cp design-1.png selected_asset.png` and point `asset.output_path` at it. If not rendered, leave `output_path: null` and set `asset.source_path` to `design-1.html`.

**7h. Update `post_package.json`** with an `html_designs` array:

```json
"html_designs": [
  { "index": 0, "html": "design-1.html", "png": "design-1.png", "style": "...", "is_primary": true },
  { "index": 1, "html": "design-2.html", "png": "design-2.png", "style": "..." }
]
```

(Set `"png": null` for any design not rendered.)

### 8. Report to user

```
═══════════════════════════════════════════════════
  POST READY — {Slot Name}
  Drop at {drop_time_pht} PHT · {week_string}
═══════════════════════════════════════════════════

  ASSET    : {filename}  ({score}/10 or "video")
  OVERLAY  : {overlay_text}

  CAPTION:

    {caption lines, indented}

  HASHTAGS ({count}):
    {first 70 chars}...

  CANVA DRAFTS (open in Canva, add your photo/video, adjust text):
    v1 (primary): {edit_url_0}
    v2           : {edit_url_1}
    v3           : {edit_url_2}

  HTML POSTERS ({png or html}):
    design-1 (primary): {design-1 path}
    design-2           : {design-2 path}

  STATUS   : {banned_phrase_check}
  OUTPUT   : output/{week_string}-{slot}/
═══════════════════════════════════════════════════
```

---

## post_package.json schema

```json
{
  "generated_at_pht": "2026-06-08T11:00:00+08:00",
  "iso_week": "2026-W24",
  "slot": "monday",
  "slot_id": "01-mon-hunger",
  "drop_time_pht": "11:00",
  "asset": {
    "source_path": "assets/monday-hunger/filename.mp4",
    "output_path": "output/2026-W24-monday/selected_asset.mp4",
    "score": "9 or N/A for video",
    "reasoning": "one sentence",
    "visual_description": "2-3 sentences"
  },
  "caption": "full caption with real newlines",
  "overlay_text": "START THE WEEK RIGHT",
  "hashtags": ["#Pares", "#ParesPH"],
  "hashtags_string": "#Pares #ParesPH ...",
  "banned_phrase_check": "PASS",
  "canva_designs": [
    { "index": 0, "design_id": "DAHL...", "edit_url": "https://canva.com/design/...", "is_primary": true },
    { "index": 1, "design_id": "DAHL...", "edit_url": "https://canva.com/design/..." },
    { "index": 2, "design_id": "DAHL...", "edit_url": "https://canva.com/design/..." }
  ],
  "html_designs": [
    { "index": 0, "html": "design-1.html", "png": "design-1.png", "style": "...", "is_primary": true },
    { "index": 1, "html": "design-2.html", "png": "design-2.png", "style": "..." }
  ]
}
```

---

## Failure modes

| Failure | Action |
|---------|--------|
| Gemini fresh-photo gen quota-blocked (429, limit 0) | Note in `concept_note`; still produce Canva + HTML designs (Parts A + B) |
| No assets in folder | Not fatal — Parts A + B generate visuals without a sourced photo; note "generated" asset source |
| Banned phrase in caption | Auto-revise until PASS — never ask user |
| Config file missing | FAIL — tell user to check `config/` |
| Image unreadable | Skip, warn user, continue with others |
| `generate-design` returns 0 candidates | Warn user, skip Canva step, rest of output still written |
| `generate-design` returns fewer than 3 | Materialize however many exist, note count in report |
| `create-design-from-candidate` fails | Log which variant failed, continue with the rest |
| `move-item-to-folder` fails | Design still usable — note it's not in the folder, report the edit URL |
