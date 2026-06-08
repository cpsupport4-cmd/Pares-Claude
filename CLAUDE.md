# Pares — Social Media Content Pipeline

Read this before doing anything in this repo.

---

## Restaurant

**Pares** — Clark Center, Bertaphil III, Clark Freeport Zone, Pampanga
Open: 10:00 AM – 10:00 PM

---

## 3-Day Content Framework

Three posts per week. Full rules (goals, visual rubrics, CTAs) live in `config/strategy.json`.

| Slot | Day | Drop (PHT) | Visual | Copy anchor |
|------|-----|-----------|--------|-------------|
| Monday Hunger | MON | 11:00 | Steaming bowl close-up | "Start the week right" |
| Cravings Wednesday | WED | 10:30 | Food close-up or BTS kitchen | "Midweek craving" |
| Gimik Friday | FRI | 17:00 | Crowd / barkada / full tables | "Bring the barkada" |

---

## Voice

Warm, appetite-first, community-forward. Filipino-English mix OK. Never corporate, never salesy.
- 1–2 lines max of main copy
- Sensory language: heat, steam, texture, smell
- Short punchy sentences

### Banned phrases (never use)

best in town · limited time · order now · DM to reserve · book now · book a table ·
don't miss out · click the link · must try · level up · sarap guaranteed · number one ·
transform · life-changing

Full list in `config/brand.json → banned_phrases`.

---

## Pack Grupo (menu reference)

| Pack | Size | Price |
|------|------|-------|
| Pack Tatlo | 3 pax | ₱799 |
| Pack Anim | 6 pax | ₱2,399 |
| Pack Siyam | 9 pax | ₱1,599 |

Sets: A (Beef & Shrimp) · B (Beef & Lumpia) · C (Chicken & Beef)

---

## Skills

| Command | What it does |
|---------|-------------|
| `/produce-post monday` | Generate Monday Hunger post package |
| `/produce-post wednesday` | Generate Cravings Wednesday post package |
| `/produce-post friday` | Generate Gimik Friday post package |
| `/produce-post friday --special "Name"` | Friday with a named special |
| `/weekly-status` | Dashboard: which slots are generated this week |

---

## Asset folders

Drop raw photos here before running a skill:

| Slot | Folder |
|------|--------|
| Monday Hunger | `assets/monday-hunger/` |
| Cravings Wednesday | `assets/wednesday-cravings/` |
| Gimik Friday | `assets/friday-gimik/` |

Supported formats: `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`

---

## Output

Each run writes to `output/{year}-W{week}-{slot}/`:
- `caption.txt` — main copy only
- `hashtags.txt` — 15 hashtags, space-separated
- `post.txt` — IG-ready paste (caption + `...` separator + hashtags)
- `post_package.json` — full audit record
- `selected_asset.{ext}` — copy of the chosen photo
