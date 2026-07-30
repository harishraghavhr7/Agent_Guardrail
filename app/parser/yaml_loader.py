from pathlib import Path
import yaml


class YAMLLoader:

    @staticmethod
    def load(file_path: str):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(file_path)

        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)