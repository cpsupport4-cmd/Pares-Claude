#!/usr/bin/env python3
"""
Pares Social Media Content Generator
3-Day Framework: Monday Hunger | Cravings Wednesday | Gimik Friday

Usage:
  python main.py                              # auto-detect today's slot
  python main.py --slot monday               # force a specific slot
  python main.py --slot friday --special "Extra Beefy Pack"
"""
import argparse
import json
import shutil
from pathlib import Path

from utils.helpers import get_current_slot, get_iso_week, get_manila_time
from agents.manager import create_brief
from agents.designer import select_asset
from agents.copywriter import write_caption

BASE = Path(__file__).parent
ASSETS_DIR = BASE / 'assets'
OUTPUT_DIR = BASE / 'output'


def run(slot: str, friday_special: str = None):
    now = get_manila_time()
    week = get_iso_week()

    print(f"\n{'='*55}")
    print(f"  PARES CONTENT GENERATOR")
    print(f"  {slot.upper()} | {now.year}-W{week:02d}")
    print(f"{'='*55}\n")

    # --- Step 1: Manager creates the creative brief ---
    print("[ 1/3 ] Manager creating brief...")
    brief = create_brief(slot, friday_special)
    print(f"        Goal: {brief['strategic_goal']}")

    # --- Step 2: Designer scores and selects the best asset ---
    print("[ 2/3 ] Designer scoring assets...")
    asset = select_asset(brief, ASSETS_DIR)
    print(f"        Selected : {asset['filename']} (score: {asset['score']}/10)")
    print(f"        Reason   : {asset['reasoning']}")

    # --- Step 3: Copywriter writes caption + hashtags ---
    print("[ 3/3 ] Copywriter writing caption...")
    copy = write_caption(brief, asset)
    print(f"        Check    : {copy['banned_phrase_check']}")

    # --- Assemble output package ---
    out = OUTPUT_DIR / f"{now.year}-W{week:02d}-{slot}"
    out.mkdir(parents=True, exist_ok=True)

    src = Path(asset['full_path'])
    dst = out / f"selected_asset{src.suffix}"
    shutil.copy2(src, dst)

    (out / 'caption.txt').write_text(copy['caption'], encoding='utf-8')
    (out / 'hashtags.txt').write_text(copy['hashtags_string'], encoding='utf-8')
    (out / 'post.txt').write_text(
        copy['caption'] + '\n\n.\n.\n.\n\n' + copy['hashtags_string'],
        encoding='utf-8',
    )

    package = {
        'generated_at_pht': now.isoformat(),
        'iso_week': f"{now.year}-W{week:02d}",
        'slot': slot,
        'brief': brief,
        'selected_asset': {
            k: asset[k]
            for k in ('filename', 'score', 'reasoning', 'visual_description')
        },
        'copy': copy,
    }
    (out / 'post_package.json').write_text(
        json.dumps(package, indent=2, ensure_ascii=False), encoding='utf-8'
    )

    # --- Print summary ---
    print(f"\n{'='*55}")
    print(f"  POST READY — Drop at {brief['drop_time']} PHT")
    print(f"\n  CAPTION:\n")
    for line in copy['caption'].split('\n'):
        print(f"    {line}")
    print(f"\n  HASHTAGS ({len(copy['hashtags'])}):")
    print(f"    {copy['hashtags_string'][:70]}...")
    print(f"\n  OVERLAY  : {copy['overlay_text']}")
    print(f"  STATUS   : {copy['banned_phrase_check']}")
    print(f"  OUTPUT   : {out}")
    print(f"{'='*55}\n")

    return package


def main():
    parser = argparse.ArgumentParser(description='Pares Social Media Content Generator')
    parser.add_argument(
        '--slot',
        choices=['monday', 'wednesday', 'friday'],
        help='Force a specific slot (default: auto-detect from today)',
    )
    parser.add_argument(
        '--special',
        default=None,
        help='Friday Special name (used for the Friday slot only)',
    )
    args = parser.parse_args()

    slot = args.slot
    if not slot:
        slot = get_current_slot()
        if not slot:
            print("Today is not a posting day (Mon/Wed/Fri). Use --slot to force a slot.")
            return

    run(slot, friday_special=args.special)


if __name__ == '__main__':
    main()
