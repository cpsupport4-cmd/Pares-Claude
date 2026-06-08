import anthropic
import json
from utils.helpers import load_config


def create_brief(slot_name: str, friday_special: str = None) -> dict:
    strategy = load_config('strategy.json')
    brand = load_config('brand.json')
    slot = strategy['slots'][slot_name]
    r = brand['restaurant']

    friday_ctx = f"\nToday's Friday Special: {friday_special}" if friday_special else ""

    prompt = f"""Create a creative brief for today's post.

SLOT: {slot['name']} | DROP: {slot['drop_time_pht']} PHT
GOAL: {slot['goal']}
VISUAL MUST-HAVES: {slot['visual_requirements']}
COPY ANCHOR: {slot['copy_anchor']}
MANDATORY CTA: {slot['mandatory_cta']}
ADDRESS: {r['address']} · Open {r['operating_hours']}{friday_ctx}
BANNED PHRASES: {', '.join(brand['banned_phrases'][:8])} (and more — no sales clichés)

Output JSON with exactly these keys:
- slot (string)
- slot_id (string)
- drop_time (string, e.g. "11:00")
- strategic_goal (one sentence)
- visual_brief (specific instruction for the Designer — what to look for in photos)
- visual_scoring_rubric (how to score images 1-10)
- copy_brief (tone + hook direction for the Copywriter)
- mandatory_cta (exact CTA string)
- address_line (exact address + hours string to append to caption)
- friday_special (null or string if special exists)
- overlay_suggestions (list of 3 UPPERCASE short phrases, max 4 words each, for the design overlay)"""

    resp = anthropic.Anthropic().messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=800,
        system="You are the Social Media Manager for Pares restaurant in Clark Freeport Zone, Pampanga. Your role is to create precise, actionable creative briefs. Output valid JSON only — no markdown, no code fences.",
        messages=[{"role": "user", "content": prompt}]
    )

    raw = resp.content[0].text.strip()
    if raw.startswith('```'):
        raw = raw.split('\n', 1)[1]
        raw = raw.rsplit('```', 1)[0]

    return json.loads(raw)
