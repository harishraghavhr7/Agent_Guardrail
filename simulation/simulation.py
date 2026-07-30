from app.database.database import Base, engine

from simulation.report import SimulationReport
from simulation.runner import SimulationRunner
from simulation.scenarios import get_scenarios


def main():
    """
    Entry point for the Action Guardrail Simulation Harness.
    """

    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)

    print("\nStarting Action Guardrail Simulation...\n")

    # Load all predefined scenarios
    scenarios = get_scenarios()

    # Execute the scenarios
    runner = SimulationRunner()
    results = runner.run(scenarios)

    # Generate console and JSON report
    report = SimulationReport()
    report.generate(results)


if __name__ == "__main__":
    main()