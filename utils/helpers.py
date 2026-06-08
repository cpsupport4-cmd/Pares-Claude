from datetime import datetime
from pathlib import Path
import base64, json, pytz


def get_manila_time():
    return datetime.now(pytz.timezone('Asia/Manila'))


def get_iso_week():
    return get_manila_time().isocalendar()[1]


def get_current_slot():
    day = get_manila_time().weekday()  # 0=Mon, 2=Wed, 4=Fri
    return {0: 'monday', 2: 'wednesday', 4: 'friday'}.get(day)


def load_config(filename):
    path = Path(__file__).parent.parent / 'config' / filename
    return json.loads(path.read_text(encoding='utf-8'))


def encode_image_base64(image_path: Path) -> str:
    return base64.standard_b64encode(image_path.read_bytes()).decode('utf-8')


def get_image_media_type(path: Path) -> str:
    return {
        '.jpg': 'image/jpeg',
        '.jpeg': 'image/jpeg',
        '.png': 'image/png',
        '.webp': 'image/webp',
        '.gif': 'image/gif',
    }.get(path.suffix.lower(), 'image/jpeg')


def rotate_hashtags(pool: list, take: int, iso_week: int) -> list:
    n = len(pool)
    start = (iso_week * 7) % n
    selected = pool[start:start + take]
    if len(selected) < take:
        selected += pool[:take - len(selected)]
    return selected
