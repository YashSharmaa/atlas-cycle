# Architectural Decision Records

## ADR-001: Three-Subsystem Architecture

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need modular design for autonomous discovery that separates concerns while maintaining coherent information flow.

**Decision**: Implement three distinct but coordinated subsystems:
- Generation: Hypothesis and plan creation
- Verification: Experimental validation
- Evolution: Learning and memory management

**Consequences**:
- ✅ Clear separation of concerns
- ✅ Easier to test each subsystem independently
- ✅ Can swap implementations without affecting others
- ⚠️ Need well-defined interfaces between subsystems
- ⚠️ State management requires careful coordination

---

## ADR-002: LLM Provider Abstraction

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need to support multiple LLM providers (OpenAI, Azure, local models) without tight coupling.

**Decision**: Create abstract `LLMProvider` base class with implementations for each provider. Use dependency injection to configure provider at runtime.

**Consequences**:
- ✅ Easy to add new providers
- ✅ Can test without real API calls
- ✅ Users can swap providers based on needs
- ⚠️ Must maintain consistency across provider behaviors
- ⚠️ Some provider-specific features may not be available

---

## ADR-003: Vector Database for Memory

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need efficient similarity search for memory retrieval across large experience stores.

**Decision**: Use ChromaDB as primary vector database with in-memory fallback. Support pluggable backends via interface.

**Consequences**:
- ✅ Fast similarity search (log M complexity)
- ✅ Persistent storage across sessions
- ✅ Built-in embedding support
- ⚠️ Additional dependency and setup
- ⚠️ Need migration path if switching DBs

---

## ADR-004: Graph-Based Search vs. Tree-Based

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Solution search can use tree (MCTS) or graph (allows node sharing) structure.

**Decision**: Implement graph-augmented search that allows nodes to be referenced across branches, not just parent-child tree structure.

**Consequences**:
- ✅ Enables cross-branch learning and reference
- ✅ More efficient exploration of solution space
- ✅ Better credit assignment across experiments
- ⚠️ More complex implementation than pure tree
- ⚠️ Need cycle detection to prevent infinite loops

---

## ADR-005: Pydantic for Configuration

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need type-safe configuration management with validation and environment variable support.

**Decision**: Use Pydantic V2 with Settings for configuration. Support YAML/JSON files plus environment variables.

**Consequences**:
- ✅ Automatic validation and type coercion
- ✅ Clear error messages for misconfigurations
- ✅ Environment variable override support
- ✅ IDE autocomplete for config fields
- ⚠️ Learning curve for Pydantic patterns

---

## ADR-006: Typer for CLI

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need user-friendly CLI with good help text and type safety.

**Decision**: Use Typer (built on Click) with Rich for enhanced terminal output.

**Consequences**:
- ✅ Type hints automatically generate CLI interface
- ✅ Beautiful terminal output with Rich
- ✅ Great documentation generation
- ✅ Easy to test CLI commands
- ⚠️ Slightly heavier than pure argparse

---

## ADR-007: Structured Logging

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need traceable logs for debugging complex multi-component interactions.

**Decision**: Use structlog for structured logging with context propagation.

**Consequences**:
- ✅ Rich contextual information in logs
- ✅ Easy to filter and analyze logs
- ✅ Better debugging of distributed components
- ✅ JSON output for log aggregation tools
- ⚠️ Slightly more verbose than basic logging

---

## ADR-008: Async/Await for Parallel Execution

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need to run multiple experiments in parallel during verification.

**Decision**: Use async/await with asyncio for parallel experiment execution. Provide sync wrappers for ease of use.

**Consequences**:
- ✅ Efficient concurrency without threads
- ✅ Easy to manage timeouts and cancellation
- ✅ Scales well for I/O-bound tasks (LLM calls)
- ⚠️ Async code can be harder to debug
- ⚠️ Must maintain both sync and async interfaces

---

## ADR-009: Pytest for Testing

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need comprehensive test suite with fixtures, parametrization, and plugins.

**Decision**: Use pytest as test framework with pytest-cov for coverage and pytest-asyncio for async tests.

**Consequences**:
- ✅ Rich ecosystem of plugins
- ✅ Powerful fixtures and parametrization
- ✅ Clear test output
- ✅ Easy to mark slow/integration tests
- ⚠️ Some non-standard test discovery rules

---

## ADR-010: Memory Capacity Limits

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Unbounded memory growth will cause resource exhaustion over long runs.

**Decision**: Implement configurable capacity limits for each memory type (TEM: 100, SPM: 50, SKM: unlimited but pruned by novelty). Use LRU + importance scoring for eviction.

**Consequences**:
- ✅ Prevents unbounded growth
- ✅ Keeps most relevant memories
- ✅ Configurable per deployment
- ⚠️ May lose potentially useful information
- ⚠️ Need to tune capacity for different tasks

---

## ADR-011: In-Process Execution for v0.1

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Experiment execution can be in-process, subprocess, or containerized.

**Decision**: For v0.1, run experiments in-process with timeout protection. Add subprocess/container isolation in v0.2.

**Consequences**:
- ✅ Simpler implementation for MVP
- ✅ Faster execution (no process overhead)
- ✅ Easier debugging
- ⚠️ Less isolation (code can affect main process)
- ⚠️ Security risk with untrusted code (document limitation)

---

## ADR-012: Fail-Fast Validation

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Invalid configurations or missing dependencies should be caught early.

**Decision**: Validate configuration, API keys, and dependencies at startup before expensive operations. Use Pydantic validators and explicit checks.

**Consequences**:
- ✅ Clear error messages at start
- ✅ Prevents partial execution failures
- ✅ Better user experience
- ⚠️ Slightly longer startup time

---

## ADR-013: DAG Validation for Flow Graphs

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Circular dependencies in flow graphs would cause infinite loops.

**Decision**: Enforce DAG property with topological sort validation. Reject graphs with cycles at construction time.

**Consequences**:
- ✅ Prevents infinite loops
- ✅ Enables efficient execution scheduling
- ✅ Clear error when cycle detected
- ⚠️ Some valid workflows might be rejected (workaround: split nodes)

---

## ADR-014: JSON for Serialization

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need to serialize graphs, memories, and results for persistence.

**Decision**: Use JSON as primary format with orjson for performance. Support pickle as fallback for complex objects.

**Consequences**:
- ✅ Human-readable
- ✅ Language-agnostic
- ✅ Good tool support
- ⚠️ Can't serialize arbitrary Python objects (use pickle for those)
- ⚠️ Larger file sizes than binary formats

---

## ADR-015: OpenAI as Default LLM

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need reliable LLM for development and default configuration.

**Decision**: Use OpenAI GPT-4 as default model with gpt-3.5-turbo as fallback. Support other providers via abstraction.

**Consequences**:
- ✅ High-quality reasoning
- ✅ Reliable API
- ✅ Good documentation
- ⚠️ Costs money (user provides key)
- ⚠️ Requires internet connection

---

## ADR-016: Three-Path Reasoning

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Single reasoning path may miss insights; redundancy improves reliability.

**Decision**: Implement three reasoning paths in Generation: direct (LLM-only), search-augmented (with retrieval), and self-driven (internal refinement). Aggregate results.

**Consequences**:
- ✅ Improved answer quality
- ✅ Robustness to single-path failures
- ✅ Diverse perspectives
- ⚠️ 3x LLM cost per query
- ⚠️ Need aggregation logic

---

## ADR-017: Embeddings for All Text

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need consistent similarity comparison across documents, memories, and queries.

**Decision**: Generate embeddings for all text using text-embedding-3-small (OpenAI). Cache embeddings to avoid recomputation.

**Consequences**:
- ✅ Fast similarity search
- ✅ Semantic matching
- ✅ Consistent across system
- ⚠️ Storage overhead (~6KB per document)
- ⚠️ Upfront cost for embedding generation

---

## ADR-018: Modular Operators for Search

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Different expansion strategies are needed at different points in search.

**Decision**: Implement four modular operators (primary, intra-branch, cross-branch, multi-branch) with configurable selection probabilities.

**Consequences**:
- ✅ Flexible search behavior
- ✅ Easy to add new operators
- ✅ Can tune per-domain
- ⚠️ More complex than single operator
- ⚠️ Need to balance operator usage

---

## ADR-019: UCB for Node Selection

**Date**: 2026-02-10
**Status**: Accepted

**Context**: Need to balance exploration vs. exploitation in solution search.

**Decision**: Use Upper Confidence Bound (UCB) formula with configurable constant C for node selection in graph search.

**Consequences**:
- ✅ Proven exploration strategy
- ✅ Configurable balance
- ✅ Theoretical guarantees
- ⚠️ Sensitive to parameter tuning
- ⚠️ May not be optimal for all domains

---

## ADR-020: Graceful Degradation

**Date**: 2026-02-10
**Status**: Accepted

**Context**: External dependencies (LLM API, vector DB) may fail.

**Decision**: Implement graceful degradation: vector DB → in-memory, LLM API → retry with backoff → cached responses.

**Consequences**:
- ✅ System remains operational
- ✅ Better user experience
- ✅ Useful in degraded mode
- ⚠️ Reduced functionality
- ⚠️ Must communicate degraded state to user
