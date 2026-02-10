# Atlas Cycle

<p align="center">
  <img src="assets/logo.svg" alt="Atlas Cycle Logo" width="600"/>
</p>

<p align="center">
  <strong>Unified Autonomous Engine for End-to-End Scientific Discovery</strong>
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#installation">Installation</a> •
  <a href="#quick-start">Quick Start</a> •
  <a href="#architecture">Architecture</a> •
  <a href="#examples">Examples</a> •
  <a href="#documentation">Documentation</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/python-3.10%2B-blue" alt="Python 3.10+"/>
  <img src="https://img.shields.io/badge/license-MIT-green" alt="MIT License"/>
  <img src="https://img.shields.io/badge/status-alpha-orange" alt="Status: Alpha"/>
</p>

---

## Overview

**Atlas Cycle** is a framework that orchestrates hypothesis generation, experimental verification, and iterative evolution across computational and empirical scientific domains. It provides persistent memory and parallel optimization to enable long-horizon autonomous scientific discovery.

### Why Atlas Cycle?

Modern scientific discovery requires:
- **Hypothesis Generation** - Creative ideation from cross-disciplinary knowledge
- **Experimental Validation** - Rigorous testing through computation or physical experiments
- **Iterative Refinement** - Learning from outcomes to improve solutions
- **Long-Horizon Memory** - Maintaining context across extended research cycles

Atlas Cycle unifies these capabilities in a single, coherent framework.

## Features

### 🔬 Three-Subsystem Architecture

- **Generation**: Creates hypotheses and methodological plans through deep research and flow-based planning
- **Verification**: Refines solutions via graph-augmented Monte Carlo search
- **Evolution**: Learns from experiments and updates persistent memory structures

### 🧠 Foundational Capabilities

- **Deep Research**: Cross-disciplinary knowledge graph construction and multi-path reasoning
- **Solution Refinement**: Parallel experiment execution with iterative optimization
- **Long-Horizon Memory**: Strategy-Procedural (SPM), Task-Episodic (TEM), and Semantic-Knowledge (SKM) memory systems

### 🚀 Practical Features

- ✅ Production-grade Python implementation with full type hints
- ✅ OpenAI GPT-4 integration with pluggable LLM providers
- ✅ ChromaDB vector database for efficient similarity search
- ✅ Command-line interface with rich terminal output
- ✅ Comprehensive test suite with >80% coverage
- ✅ Cross-platform support (Linux, macOS, Windows)

## Installation

### Prerequisites

- Python 3.10 or higher
- OpenAI API key (or compatible provider)

### Install from Source

```bash
# Clone the repository
git clone https://github.com/atlas-cycle/atlas-cycle.git
cd atlas-cycle

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install package
pip install -e .

# Set up environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Install with Development Dependencies

```bash
pip install -e ".[dev]"
pre-commit install
```

## Quick Start

### Python API

```python
from atlas_cycle import DiscoveryEngine

# Initialize engine
engine = DiscoveryEngine()

# Run discovery
result = engine.discover(
    objective="Find the minimum of f(x) = x^2 + 2x + 1",
    domain="mathematical optimization",
    evaluation_criteria={"metric": "function_value", "minimize": True},
    max_iterations=10,
)

# Access results
print(result.discovery_report)
print(f"Best solution: {result.best_solution}")
print(f"Improvement: {result.improvement * 100:+.2f}%")
```

### Command Line Interface

```bash
# Run a discovery task
atlas-cycle run \\
  --objective "Optimize matrix multiplication algorithm" \\
  --domain "computer science" \\
  --max-iterations 20

# Run interactive demo
atlas-cycle demo optimization

# Check memory statistics
atlas-cycle memory stats

# Show configuration
atlas-cycle config show
```

## Architecture

Atlas Cycle follows a principled three-subsystem architecture:

```
┌─────────────────────────────────────────────────────────┐
│                    Discovery Loop                        │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌───────────────┐     ┌──────────────┐     ┌─────────┐ │
│  │  GENERATION   │────▶│ VERIFICATION │────▶│EVOLUTION│ │
│  │               │     │              │     │         │ │
│  │ • Hypotheses  │     │ • Experiments│     │ • Memory│ │
│  │ • Flow Graphs │     │ • Refinement │     │ • Learn │ │
│  │ • Deep Research│     │ • Evaluation │     │ • Update│ │
│  └───────┬───────┘     └──────┬───────┘     └────┬────┘ │
│          │                    │                   │      │
│          └────────────────────┴───────────────────┘      │
│                       Feedback Loop                       │
└─────────────────────────────────────────────────────────┘
```

### Core Components

#### Knowledge Structures
- **Knowledge Graph**: Heterogeneous graph with documents, concepts, methods, datasets
- **Flow Graph**: DAG for research task decomposition
- **Solution Graph**: Optimization graph supporting cross-branch learning

#### Memory Systems
- **SPM (Strategy-Procedural)**: Reusable reasoning patterns
- **TEM (Task-Episodic)**: Within-trajectory experiences
- **SKM (Semantic-Knowledge)**: Long-term cross-session insights

### Design Principles

1. **Modularity**: Clear separation between Generation, Verification, and Evolution
2. **Extensibility**: Pluggable LLM providers, evaluation functions, and memory backends
3. **Robustness**: Graceful degradation, retry logic, and error handling
4. **Observability**: Structured logging for debugging complex interactions

## Examples

### Mathematical Optimization

```python
from atlas_cycle import DiscoveryEngine

engine = DiscoveryEngine()

result = engine.discover(
    objective="Find x that minimizes f(x) = x^2 + 2x + 1",
    domain="mathematics",
    max_iterations=5,
)

print(result.discovery_report)
# Best solution will approximate x = -1 (theoretical minimum)
```

### Algorithm Design

```python
result = engine.discover(
    objective="Design an efficient sorting algorithm for partially sorted arrays",
    domain="computer science",
    evaluation_criteria={
        "metric": "time_complexity",
        "minimize": True,
    },
    max_iterations=15,
)

print(result.best_solution.code)
```

### Scientific Problem Solving

```python
result = engine.discover(
    objective="Determine optimal parameters for protein folding prediction",
    domain="computational biology",
    max_iterations=20,
)
```

See [`examples/`](examples/) directory for complete runnable examples.

## Documentation

- **[Architecture Guide](docs/ARCHITECTURE.md)** - Detailed system design
- **[Implementation Brief](docs/IMPLEMENTATION_BRIEF.md)** - Core concepts and algorithms
- **[API Documentation](docs/ARCHITECTURE.md#public-api-design)** - Python API reference
- **[CLI Reference](docs/ARCHITECTURE.md#cli-commands)** - Command-line usage
- **[Contributing Guide](CONTRIBUTING.md)** - Development setup and guidelines

## Configuration

Atlas Cycle uses YAML configuration files:

```yaml
# config.yaml
llm:
  provider: openai
  model: gpt-4
  temperature: 0.7

memory:
  enabled: true
  backend: chromadb
  persistence_path: ./chroma_db

search:
  algorithm: graph_augmented_mcts
  max_iterations: 50
  ucb_constant: 1.414
```

Or use environment variables:

```bash
export OPENAI_API_KEY=your_key
export ATLAS_CYCLE_CONFIG=./config.yaml
```

## Testing

```bash
# Run all tests
make test

# Run unit tests only
make test-unit

# Run with coverage
make test-coverage

# Run fast tests (skip slow/LLM tests)
make test-fast
```

## Roadmap

### v0.2 (Planned)
- [ ] Multi-modal support (images, documents)
- [ ] Distributed experiment execution
- [ ] Web-based visualization dashboard
- [ ] Pre-trained domain knowledge graphs
- [ ] Azure OpenAI and local model support

### v0.3 (Future)
- [ ] Active learning for experiment selection
- [ ] Explainability and interpretability features
- [ ] Multi-user collaboration
- [ ] Physical laboratory integration

## Performance

Atlas Cycle is designed for:
- **Knowledge Graphs**: 100K+ documents with embeddings
- **Concurrent Experiments**: 10+ parallel executions
- **Search Iterations**: 1000+ iterations in <1 hour
- **Memory**: 10K+ stored experiences

## Security

⚠️ **Important**: Never commit API keys or secrets to version control.

- Use `.env` files (gitignored by default)
- Store keys in environment variables
- Rotate keys regularly
- Use read-only keys when possible

See [SECURITY.md](SECURITY.md) for details.

## Contributing

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md) for:
- Development setup
- Code style guidelines
- Testing requirements
- Pull request process

## Citation

If you use Atlas Cycle in your research, please cite:

```bibtex
@software{atlas_cycle_2026,
  title = {Atlas Cycle: Unified Autonomous Engine for Scientific Discovery},
  year = {2026},
  url = {https://github.com/atlas-cycle/atlas-cycle}
}
```

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

## Acknowledgments

Atlas Cycle builds on ideas from:
- **Agentic AI Systems**: Multi-agent coordination and autonomous reasoning
- **Scientific Computing**: Computational and empirical experimentation
- **Machine Learning**: Monte Carlo tree search and reinforcement learning
- **Cognitive Science**: Memory systems and long-horizon learning

## Support

- 📧 **Email**: support@atlas-cycle.org
- 💬 **Discussions**: [GitHub Discussions](https://github.com/atlas-cycle/atlas-cycle/discussions)
- 🐛 **Issues**: [GitHub Issues](https://github.com/atlas-cycle/atlas-cycle/issues)
- 📖 **Documentation**: [docs/](docs/)

---

<p align="center">
  <strong>Built with ❤️ for the scientific community</strong>
</p>

<p align="center">
  <sub>Atlas Cycle v0.1.0 | 2026</sub>
</p>
