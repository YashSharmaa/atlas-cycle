# Examples

This directory contains example scripts demonstrating Atlas Cycle usage.

## Prerequisites

```bash
# Install atlas-cycle
pip install -e .

# Set your OpenAI API key
export OPENAI_API_KEY=your_key_here
```

## Examples

### Basic Optimization
Demonstrates the core discovery loop with a simple mathematical optimization problem.

```bash
python examples/basic_optimization.py
```

## Creating Your Own Examples

```python
from atlas_cycle import DiscoveryEngine

# Initialize engine
engine = DiscoveryEngine()

# Run discovery
result = engine.discover(
    objective="Your research objective here",
    domain="your_domain",
    max_iterations=10,
)

# Access results
print(result.discovery_report)
print(f"Best solution: {result.best_solution}")
```

See the [documentation](../docs/ARCHITECTURE.md) for more details on the API.
