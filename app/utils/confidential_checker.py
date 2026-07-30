class ConfidentialChecker:

    @staticmethod
    def is_confidential(path: str) -> bool:

        if not path:

            return False

        return "confidential" in path.lower()