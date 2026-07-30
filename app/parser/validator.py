from app.models import Policy


class PolicyValidator:

    @staticmethod
    def validate(data):

        if "rules" not in data:
            raise Exception("Missing rules")

        policies = []

        for rule in data["rules"]:
            policies.append(
                Policy(**rule)
            )

        return policies