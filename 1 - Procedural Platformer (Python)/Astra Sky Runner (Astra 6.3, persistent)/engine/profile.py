"""Local bests and options. IO failures never block a run."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass
class Profile:
    high_score: int = 0
    best_level: int = 1
    sensitivity: int = 100
    volume: int = 55
    fov: int = 74
    inverted: bool = False

    @classmethod
    def load(cls, path: Path):
        profile = cls()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                for key, low, high in (
                    ("high_score", 0, 999999999),
                    ("best_level", 1, 999999),
                    ("sensitivity", 20, 240),
                    ("volume", 0, 100),
                    ("fov", 60, 95),
                ):
                    value = data.get(key)
                    if type(value) is int:
                        setattr(profile, key, min(high, max(low, value)))
                profile.inverted = data.get("inverted") is True
        except (OSError, ValueError):
            pass
        return profile

    def save(self, path: Path) -> bool:
        try:
            temp = path.with_suffix(".json.tmp")
            temp.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")
            temp.replace(path)
            return True
        except OSError:
            return False
