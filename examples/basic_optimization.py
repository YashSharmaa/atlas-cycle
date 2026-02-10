#!/usr/bin/env python
"""
Basic example: Mathematical optimization.

This example demonstrates the core discovery loop by finding
the minimum of a simple quadratic function.
"""

from atlas_cycle import DiscoveryEngine


def main() -> None:
    """Run basic optimization example."""
    print("Atlas Cycle - Basic Optimization Example")
    print("=" * 50)

    # Initialize engine
    print("\nInitializing discovery engine...")
    engine = DiscoveryEngine()

    # Define objective
    objective = "Find the value of x that minimizes f(x) = x^2 + 2x + 1"

    print(f"\nObjective: {objective}")
    print("\nRunning discovery...")

    # Run discovery with limited iterations for demo
    result = engine.discover(
        objective=objective,
        domain="mathematical optimization",
        evaluation_criteria={
            "metric": "function_value",
            "minimize": True,
        },
        max_iterations=5,
    )

    # Print results
    print("\n" + "=" * 50)
    print("RESULTS")
    print("=" * 50)
    print(f"\nTotal iterations: {result.iterations}")
    print(f"Total time: {result.total_time:.2f}s")

    if result.improvement is not None:
        print(f"Improvement: {result.improvement * 100:+.2f}%")

    if result.best_solution:
        print("\nBest solution found:")
        if result.best_solution.code:
            print(f"Code: {result.best_solution.code}")
        if result.best_solution.parameters:
            print(f"Parameters: {result.best_solution.parameters}")

    print("\n" + "=" * 50)
    print("DISCOVERY REPORT")
    print("=" * 50)
    print(result.discovery_report)


if __name__ == "__main__":
    main()
