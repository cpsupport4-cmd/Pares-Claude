# Pares Social Media Content Generator

Local Python multi-agent pipeline for Pares restaurant's 3-Day Content Framework.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

## Drop assets

Put photos/videos in the matching folder before running:

| Slot | Folder | What goes here |
|------|--------|----------------|
| Monday 11:00 AM | `assets/monday-hunger/` | Steaming bowls, combo plates |
| Wednesday 10:30 AM | `assets/wednesday-cravings/` | Food close-ups, BTS kitchen shots |
| Friday 5:00 PM | `assets/friday-gimik/` | Crowd, barkada, full tables |

Supported formats: `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`

## Run

```bash
# Auto-detect today's slot (runs only on Mon/Wed/Fri)
python main.py

# Force a specific slot any day
python main.py --slot monday
python main.py --slot wednesday
python main.py --slot friday

# Friday with a named special
python main.py --slot friday --special "Extra Beefy Pack"
```

## Output

Each run creates a folder: `output/YYYY-WNN-SLOT/`

| File | Contents |
|------|----------|
| `selected_asset.jpg` | Copy of the chosen photo |
| `caption.txt` | Main caption only |
| `hashtags.txt` | 15 hashtags, space-separated |
| `post.txt` | IG-ready: caption + `...` separator + hashtags |
| `post_package.json` | Full audit log (brief, scores, all outputs) |

## Agents

| Agent | Model | Role |
|-------|-------|------|
| Manager | claude-haiku-4-5 | Creates the creative brief from strategy.json |
| Designer | claude-haiku-4-5 + vision | Scores every image, picks the best |
| Copywriter | claude-sonnet-4-6 | Writes caption, CTA, overlay, hashtags |

## Config

- `config/strategy.json` — 3-slot rules (goals, CTAs, visual rubrics, drop times)
- `config/brand.json` — voice, address, banned phrases, hashtag pools

Update `brand.json → restaurant.instagram_handle` with the real IG handle before posting.
