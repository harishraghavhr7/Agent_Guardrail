import time

from app.database.database import SessionLocal
from app.services.guardrail_service import GuardrailService


class SimulationRunner:

    def __init__(self):
        self.guardrail_service = GuardrailService()

    def run(self, scenarios):

        results = []

        with SessionLocal() as db:

            for scenario in scenarios:

                tool_call = scenario["tool_call"]

                expected = scenario["expected"]

                start = time.perf_counter()

                response = self.guardrail_service.evaluate(
                    db=db,
                    tool_call=tool_call,
                )

                execution_time = round(
                    (time.perf_counter() - start) * 1000,
                    2,
                )

                results.append(
                    {
                        "scenario": scenario["name"],
                        "expected": expected,
                        "actual": response.decision,
                        "executed": response.executed,
                        "passed": response.decision == expected,
                        "execution_time_ms": execution_time,
                        "message": response.message,
                    }
                )

        return results