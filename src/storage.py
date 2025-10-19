import os
import json
from typing import Dict, List

META_FILE = "episodes.json"

def _meta_path(dir_: str) -> str:
    return os.path.join(dir_, META_FILE)


def save_episode_metadata(dir_: str, meta: Dict):
    os.makedirs(dir_, exist_ok=True)
    path = _meta_path(dir_)
    data: List[Dict] = []
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = []
    data.insert(0, meta)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def list_episodes(dir_: str) -> List[Dict]:
    path = _meta_path(dir_)
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []
