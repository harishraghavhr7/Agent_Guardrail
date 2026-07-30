import json
from pathlib import Path


class SimulationReport:

    def generate(self, results: list[dict]):

        total = len(results)
        passed = sum(1 for r in results if r["passed"])
        failed = total - passed

        success_rate = (
            (passed / total) * 100
            if total > 0
            else 0
        )

        print()
        print("=" * 65)
        print("           ACTION GUARDRAIL VALIDATION REPORT")
        print("=" * 65)

        for result in results:

            status = "PASS" if result["passed"] else "FAIL"

            print()
            print(f"[{status}] {result['scenario']}")
            print("-" * 65)

            print(f"Expected Decision : {result['expected']}")
            print(f"Actual Decision   : {result['actual']}")
            print(
                f"Tool Executed     : {'Yes' if result['executed'] else 'No'}"
            )
            print(
                f"Execution Time    : {result['execution_time_ms']} ms"
            )
            print(f"Message           : {result['message']}")

        print()
        print("=" * 65)
        print(f"Total Tests : {total}")
        print(f"Passed      : {passed}")
        print(f"Failed      : {failed}")
        print(f"Success     : {success_rate:.2f}%")
        print("=" * 65)

        self.save_json(
            results,
            total,
            passed,
            failed,
            success_rate,
        )

    def save_json(
        self,
        results,
        total,
        passed,
        failed,
        success_rate,
    ):

        report = {
            "summary": {
                "total": total,
                "passed": passed,
                "failed": failed,
                "success_rate": success_rate,
            },
            "results": results,
        }

        output_path = Path("simulation/results.json")

        output_path.parent.mkdir(
            exist_ok=True,
            parents=True,
        )

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=4,
            )

        print()
        print(f"JSON report saved to: {output_path.resolve()}")