import anthropic
import json
from pathlib import Path
from utils.helpers import encode_image_base64, get_image_media_type

SUPPORTED = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}
SLOT_FOLDERS = {
    'monday': 'monday-hunger',
    'wednesday': 'wednesday-cravings',
    'friday': 'friday-gimik',
}


def select_asset(brief: dict, assets_base: Path) -> dict:
    folder = assets_base / SLOT_FOLDERS[brief['slot']]
    candidates = [
        f for f in folder.iterdir()
        if f.suffix.lower() in SUPPORTED and f.is_file()
    ]

    if not candidates:
        raise FileNotFoundError(
            f"No images found in {folder}\n"
            f"Add photos to assets/{SLOT_FOLDERS[brief['slot']]}/ before running."
        )

    client = anthropic.Anthropic()
    scored = []

    for img in candidates:
        try:
            resp = client.messages.create(
                model="claude-haiku-4-5-20251001",
                max_tokens=300,
                system="You are a food photo analyst for Pares restaurant Instagram. Score photos for appetite appeal and slot-fit. Output valid JSON only — no markdown, no code fences.",
                messages=[{
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": get_image_media_type(img),
                                "data": encode_image_base64(img),
                            },
                        },
                        {
                            "type": "text",
                            "text": f"""Score this photo for today's Instagram post.

VISUAL BRIEF: {brief['visual_brief']}
SCORING RUBRIC: {brief['visual_scoring_rubric']}

Output JSON with exactly these keys:
- filename: "{img.name}"
- score: integer 1-10
- reasoning: one sentence explaining the score
- visual_description: 2-3 sentences describing the photo in detail for the Copywriter""",
                        },
                    ],
                }],
            )

            raw = resp.content[0].text.strip()
            if raw.startswith('```'):
                raw = raw.split('\n', 1)[1]
                raw = raw.rsplit('```', 1)[0]

            result = json.loads(raw)
            result['full_path'] = str(img)
            scored.append(result)

        except Exception as e:
            print(f"  Warning: skipped {img.name} — {e}")

    if not scored:
        raise RuntimeError(
            "Could not score any images. Check your ANTHROPIC_API_KEY and image file formats."
        )

    best = max(scored, key=lambda x: x['score'])
    best['all_scores'] = scored
    return best
