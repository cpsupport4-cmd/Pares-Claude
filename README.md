# Pares Social Media Content Generator

Local Claude Code skill pipeline for Pares restaurant's 3-Day Content Framework.
No API key needed — runs entirely within your Claude Code session.

## Setup

1. Open this folder in Claude Code
2. Drop photos into the matching assets folder (see below)
3. Run a skill

## Drop assets

| Slot | Folder | What to put here |
|------|--------|-----------------|
| Monday 11:00 AM | `assets/monday-hunger/` | Steaming bowls, combo plates |
| Wednesday 10:30 AM | `assets/wednesday-cravings/` | Food close-ups, BTS kitchen shots |
| Friday 5:00 PM | `assets/friday-gimik/` | Crowd, barkada groups, full tables |

Supported formats: `.jpg`, `.jpeg`, `.png`, `.webp`, `.gif`

## Skills

```
/produce-post monday
/produce-post wednesday
/produce-post friday
/produce-post friday --special "Extra Beefy Pack"
/weekly-status
```

## Output

Each run creates `output/YYYY-WNN-SLOT/` with:

| File | Contents |
|------|----------|
| `selected_asset.jpg` | Copy of the chosen photo |
| `caption.txt` | Caption only |
| `hashtags.txt` | 15 hashtags, space-separated |
| `post.txt` | IG-ready paste (caption + `...` + hashtags) |
| `post_package.json` | Full audit log |

## Config

- `config/strategy.json` — slot rules, CTAs, drop times, visual rubrics
- `config/brand.json` — voice, address, banned phrases, hashtag pools
