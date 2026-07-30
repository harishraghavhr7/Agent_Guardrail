from pathlib import Path

from app.parser.yaml_loader import YAMLLoader
from app.parser.validator import PolicyValidator


class PolicyService:
    def __init__(self):
        base_dir = Path(__file__).resolve().parents[1]
        self.file = base_dir / "policies" / "policies.yaml"
        self.last_modified = 0
        self.load()

    def load(self):
        self.last_modified = self.file.stat().st_mtime
        data = YAMLLoader.load(self.file)
        self.version = data["version"]
        self.policies = PolicyValidator.validate(data)

    def get_all(self):
        current = self.file.stat().st_mtime
        if current != self.last_modified:
            self.load()
        return self.policies