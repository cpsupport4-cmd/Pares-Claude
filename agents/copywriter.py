import anthropic
import json
from utils.helpers import load_config, get_iso_week, rotate_hashtags


def write_caption(brief: dict, asset: dict) -> dict:
    brand = load_config('brand.json')
    iso_week = get_iso_week()
    h = brand['hashtags']

    hashtags = (
        h['brand_anchors']
        + rotate_hashtags(h['food_general'], h['rotation']['food_general'], iso_week)
        + rotate_hashtags(h['local'], h['rotation']['local'], iso_week)
        + rotate_hashtags(h['by_slot'][brief['slot']], h['rotation']['slot'], iso_week)
    )

    banned_list = ', '.join(f'"{p}"' for p in brand['banned_phrases'])

    resp = anthropic.Anthropic().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=600,
        system=f"""You are the Copywriter for Pares restaurant social media.
Write punchy, appetite-triggering Instagram captions in a warm Filipino-English voice.
Sensory language (heat, steam, texture, smell) is preferred. Short punchy sentences.
NEVER USE any of these banned phrases: {banned_list}.
Max 2 lines of main copy, then CTA on its own line, then address line.
Output valid JSON only — no markdown, no code fences.""",
        messages=[{
            "role": "user",
            "content": f"""Write the Instagram caption for today's post.

COPY BRIEF: {brief['copy_brief']}
STRATEGIC GOAL: {brief['strategic_goal']}
MANDATORY CTA: {brief['mandatory_cta']}
ADDRESS LINE: {brief['address_line']}
FRIDAY SPECIAL: {brief.get('friday_special') or 'N/A'}

SELECTED PHOTO DESCRIPTION:
{asset['visual_description']}

OVERLAY SUGGESTIONS (for the design, not the caption body):
{', '.join(brief['overlay_suggestions'])}

Output JSON with exactly these keys:
- caption: full caption text with actual newlines as \\n between lines
- caption_lines: list of individual lines
- overlay_text: chosen overlay for the design (UPPERCASE, max 4 words)
- banned_phrase_check: "PASS" or "FAIL: <offending phrase>"
- tone_notes: one sentence on the emotional hook used""",
        }],
    )

    raw = resp.content[0].text.strip()
    if raw.startswith('```'):
        raw = raw.split('\n', 1)[1]
        raw = raw.rsplit('```', 1)[0]

    result = json.loads(raw)
    result['hashtags'] = hashtags
    result['hashtags_string'] = ' '.join(hashtags)

    # Hard banned-phrase check (overrides model's self-check)
    caption_lower = result['caption'].lower()
    for phrase in brand['banned_phrases']:
        if phrase.lower() in caption_lower:
            result['banned_phrase_check'] = f"FAIL: '{phrase}'"
            break

    return result
