from app.engine.conditions import CONDITIONS


class ConditionEvaluator:

    @staticmethod
    def evaluate(policy, tool_call):

        parameters = tool_call.parameters

        condition = policy.condition.model_dump(exclude_none=True)

        for key, expected in condition.items():

            evaluator = CONDITIONS.get(key)

            if evaluator is None:
                return False

            if not evaluator.evaluate(expected, parameters):
                return False

        return True