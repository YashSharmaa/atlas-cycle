# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-02-10

### Added
- Initial release of Atlas Cycle
- Three-subsystem architecture (Generation, Verification, Evolution)
- Deep research capability with knowledge graph and flow graph
- Solution refinement with graph-augmented search
- Long-horizon memory (SPM, TEM, SKM)
- OpenAI LLM integration
- ChromaDB vector database support
- Typer-based CLI interface
- Comprehensive test suite
- Full documentation (architecture, API, usage)

### Features
- **Generation Subsystem**
  - Cross-disciplinary knowledge graph construction
  - Dynamic flow-based research planning
  - Multi-path reasoning (direct, search-augmented, self-driven)

- **Verification Subsystem**
  - Graph-augmented Monte Carlo search
  - Four expansion operators (primary, intra-branch, cross-branch, multi-branch)
  - Parallel experiment execution support

- **Evolution Subsystem**
  - Strategy-Procedural Memory (SPM) for reusable patterns
  - Task-Episodic Memory (TEM) for within-trajectory learning
  - Semantic-Knowledge Memory (SKM) for long-term accumulation

- **Tools & Utilities**
  - LLM provider abstraction (OpenAI, extensible)
  - Embedding generation and caching
  - Vector database interface
  - Structured logging with structlog
  - Configuration management with Pydantic

### Documentation
- Implementation brief and architecture docs
- API reference and usage examples
- Contributing guidelines
- Security policy

[0.1.0]: https://github.com/atlas-cycle/atlas-cycle/releases/tag/v0.1.0
