# Atlas Cycle Architecture

## Overview

Atlas Cycle implements a unified framework for autonomous scientific discovery through three coordinated subsystems: **Generation**, **Verification**, and **Evolution**. The architecture is designed for modularity, extensibility, and robustness across long-horizon discovery tasks.

## Module Breakdown

```
atlas_cycle/
├── core/                    # Core data structures and interfaces
│   ├── __init__.py
│   ├── knowledge_graph.py   # Heterogeneous knowledge representation
│   ├── flow_graph.py        # Research DAG for task decomposition
│   ├── solution_graph.py    # Optimization graph for search
│   ├── types.py             # Shared type definitions
│   └── config.py            # Configuration management
│
├── generation/              # Generation subsystem (Deep Research)
│   ├── __init__.py
│   ├── generator.py         # Main generation orchestrator
│   ├── planner.py           # Flow graph planner
│   ├── collector.py         # Knowledge collection agents
│   ├── reasoner.py          # Multi-path reasoning
│   └── synthesizer.py       # Output synthesis
│
├── verification/            # Verification subsystem (Solution Refinement)
│   ├── __init__.py
│   ├── verifier.py          # Main verification orchestrator
│   ├── search.py            # Graph-augmented Monte Carlo search
│   ├── operators.py         # Expansion operators
│   ├── evaluator.py         # Proposal evaluation
│   └── executor.py          # Experiment execution
│
├── evolution/               # Evolution subsystem (Memory & Learning)
│   ├── __init__.py
│   ├── evolver.py           # Main evolution orchestrator
│   ├── memory/
│   │   ├── spm.py           # Strategy-Procedural Memory
│   │   ├── tem.py           # Task-Episodic Memory
│   │   ├── skm.py           # Semantic-Knowledge Memory
│   │   └── base.py          # Memory base classes
│   └── analyzer.py          # Result analysis
│
├── tools/                   # External tools and integrations
│   ├── __init__.py
│   ├── llm.py               # LLM provider abstraction
│   ├── embeddings.py        # Embedding generation
│   ├── vector_db.py         # Vector database interface
│   └── search.py            # Web search and document retrieval
│
├── utils/                   # Utilities
│   ├── __init__.py
│   ├── logging.py           # Structured logging
│   ├── metrics.py           # Metric computation
│   └── serialization.py     # Save/load utilities
│
└── cli.py                   # Command-line interface

```

## Public API Design

### Discovery Engine (Main Entry Point)

```python
from atlas_cycle import DiscoveryEngine

# Initialize engine
engine = DiscoveryEngine(
    llm_provider="openai",
    model="gpt-4",
    enable_memory=True,
    vector_db_path="./chroma_db"
)

# Run discovery task
result = engine.discover(
    objective="Optimize the function f(x) = x^2 + 2x + 1",
    domain="mathematical optimization",
    evaluation_criteria={"metric": "function_value", "minimize": True},
    max_iterations=10,
    budget={"time": 300, "experiments": 100}
)

# Access results
print(result.best_solution)
print(result.improvement)
print(result.discovery_report)
```

### Generation Subsystem API

```python
from atlas_cycle.generation import Generator

generator = Generator(llm=llm_client)

# Generate hypotheses
hypotheses = generator.generate(
    objective="Find efficient sorting algorithm",
    context={"domain": "computer science", "constraints": "O(n log n)"},
    knowledge_sources=["algorithms.txt", "papers/"]
)

# Build research flow
flow = generator.plan_research(
    query="Compare quicksort variants",
    depth=3
)
```

### Verification Subsystem API

```python
from atlas_cycle.verification import Verifier

verifier = Verifier(evaluator=custom_evaluator)

# Run optimization search
best_solution = verifier.verify(
    proposals=hypotheses,
    evaluation_fn=evaluate_performance,
    search_config={
        "algorithm": "graph_augmented_mcts",
        "max_iterations": 50,
        "parallel_experiments": 4
    }
)
```

### Evolution Subsystem API

```python
from atlas_cycle.evolution import Evolver

evolver = Evolver(memory_backend="chromadb")

# Analyze and learn
insights = evolver.evolve(
    experiments=verification_results,
    objective=original_objective
)

# Query learned knowledge
relevant_patterns = evolver.memory.spm.retrieve(
    query="optimization failures in high dimensions",
    top_k=5
)
```

### Memory API

```python
from atlas_cycle.evolution.memory import StrategyProceduralMemory

spm = StrategyProceduralMemory()

# Store successful pattern
spm.store(
    trajectory_id="exp_001",
    pattern={
        "decision_points": [...],
        "effective_actions": [...],
        "failure_modes": [...]
    },
    success_rate=0.85
)

# Retrieve similar patterns
patterns = spm.retrieve(query_embedding, top_k=3)
```

## CLI Commands

### Main Commands

```bash
# Run discovery task
atlas-cycle run --objective "..." --domain "..." --config config.yaml

# Evaluate specific solution
atlas-cycle eval --solution solution.py --dataset data.csv --metric accuracy

# Run interactive demo
atlas-cycle demo --example optimization

# Visualize discovery process
atlas-cycle viz --run-id exp_001 --output graph.html

# Memory management
atlas-cycle memory --action export --output memory_backup.json
atlas-cycle memory --action import --input memory_backup.json
```

### Configuration

```bash
# Initialize configuration
atlas-cycle init --template basic

# Validate configuration
atlas-cycle config validate --file config.yaml

# Show current configuration
atlas-cycle config show
```

## Service Endpoints (Optional FastAPI Demo)

```python
# FastAPI app for demonstration
from fastapi import FastAPI
from atlas_cycle import DiscoveryEngine

app = FastAPI()

@app.post("/discover")
async def discover(request: DiscoveryRequest):
    engine = DiscoveryEngine()
    result = await engine.discover_async(**request.dict())
    return result.to_dict()

@app.get("/status/{run_id}")
async def get_status(run_id: str):
    return engine.get_run_status(run_id)

@app.get("/memory/search")
async def search_memory(query: str, memory_type: str):
    return engine.memory.search(query, memory_type)
```

## Data Flow

### Discovery Loop Flow

```
User Input (Objective + Context)
    ↓
[Generation Subsystem]
    → Build Knowledge Graph from sources
    → Create Flow Graph for research decomposition
    → Retrieve Strategy-Procedural Memory (SPM)
    → Generate hypotheses/proposals
    ↓
[Verification Subsystem]
    → Initialize Solution Graph with proposals
    → Graph-Augmented Monte Carlo Search:
        • Select node (UCB)
        • Expand with operator (4 types)
        • Execute experiment
        • Backpropagate scores
    → Return best solutions + execution data
    ↓
[Evolution Subsystem]
    → Analyze experimental outcomes
    → Update Task-Episodic Memory (TEM)
    → Extract patterns for SPM
    → Build long-term knowledge in SKM
    → Generate refined objective (if needed)
    ↓
Repeat or Output Final Report
```

### Knowledge Graph Construction Flow

```
Input Documents
    ↓
Parse & Extract Entities
    → Documents, Concepts, Methods, Datasets
    ↓
Generate Embeddings
    → Text-embedding-3-small
    ↓
Build Typed Edges
    → cites, requires, solves, related_to
    ↓
Store in Vector DB
    → ChromaDB with metadata
    ↓
Enable Retrieval
    → Similarity search + graph traversal
```

### Memory Update Flow

```
Experiment Results
    ↓
[Task-Episodic Memory (TEM)]
    → Store: {method, metrics, improvement, timestamp}
    → Short-term, within-session learning
    ↓
[Semantic-Knowledge Memory (SKM)]
    → Extract: {methodology, principle, applicability}
    → Compute novelty score
    → Long-term cross-session accumulation
    ↓
[Strategy-Procedural Memory (SPM)]
    → Distill: {decision_points, actions, failures}
    → Identify reusable patterns
    → Guide future planning
```

## Component Interactions

### Generation ↔ Verification
- Generation produces proposals (hypotheses, designs)
- Verification executes and scores them
- Verification feedback refines generation prompts

### Verification ↔ Evolution
- Verification outputs experimental data
- Evolution analyzes patterns and extracts insights
- Evolution provides memory context for next verification

### Evolution ↔ Generation
- Evolution maintains long-term knowledge (SPM, SKM)
- Generation retrieves relevant memories for context
- Evolution signals when to refine objectives

### Cross-Cutting: Tools Layer
- LLM: Used by all subsystems for reasoning
- Vector DB: Used by Generation and Evolution for retrieval
- Embeddings: Used for similarity in all memory systems

## Configuration Management

### Config Schema

```yaml
# config.yaml
llm:
  provider: "openai"  # openai | azure | openrouter
  model: "gpt-4"
  temperature: 0.7
  max_tokens: 2000

embeddings:
  model: "text-embedding-3-small"
  dimension: 1536

memory:
  enabled: true
  backend: "chromadb"  # chromadb | faiss | memory
  persistence_path: "./chroma_db"
  tem_capacity: 100
  spm_capacity: 50
  skm_novelty_threshold: 0.7

search:
  algorithm: "graph_augmented_mcts"
  max_iterations: 50
  parallel_experiments: 4
  ucb_constant: 1.414
  operator_weights:
    primary: 0.4
    intra_branch: 0.3
    cross_branch: 0.2
    multi_branch: 0.1

generation:
  max_flow_depth: 5
  reasoning_paths: ["direct", "search_augmented", "self_driven"]
  knowledge_graph_size_limit: 100000

logging:
  level: "INFO"
  file: "./logs/atlas_cycle.log"
  structured: true

execution:
  timeout_seconds: 300
  retry_attempts: 3
  isolation: "process"  # process | docker | none
```

### Environment Variables

```
OPENAI_API_KEY         - OpenAI API key (required if provider=openai)
AZURE_OPENAI_API_KEY   - Azure OpenAI key (required if provider=azure)
AZURE_OPENAI_ENDPOINT  - Azure endpoint
ATLAS_CYCLE_CONFIG     - Path to config file (default: ./config.yaml)
ATLAS_CYCLE_LOG_LEVEL  - Override log level
VECTOR_DB_PATH         - Override vector DB path
```

## Extension Points

### Custom LLM Provider

```python
from atlas_cycle.tools.llm import LLMProvider

class CustomLLM(LLMProvider):
    def generate(self, prompt: str, **kwargs) -> str:
        # Your implementation
        pass

    def embed(self, text: str) -> List[float]:
        # Your implementation
        pass

# Register
engine = DiscoveryEngine(llm_provider=CustomLLM())
```

### Custom Evaluation Function

```python
def custom_evaluator(solution: Solution, dataset: Dataset) -> Dict[str, float]:
    # Your domain-specific evaluation
    return {
        "accuracy": ...,
        "efficiency": ...,
        "novelty": ...
    }

verifier = Verifier(evaluator=custom_evaluator)
```

### Custom Memory Backend

```python
from atlas_cycle.evolution.memory.base import MemoryBackend

class CustomMemoryBackend(MemoryBackend):
    def store(self, key: str, value: Any, metadata: Dict) -> None:
        pass

    def retrieve(self, query: str, top_k: int) -> List[Tuple[str, Any, float]]:
        pass

evolver = Evolver(memory_backend=CustomMemoryBackend())
```

## Error Handling Strategy

### Graceful Degradation
- If vector DB unavailable → fall back to in-memory storage
- If LLM API fails → retry with exponential backoff, then use cached responses
- If experiment times out → mark as failed, continue search
- If memory full → apply forgetting mechanism (LRU + importance)

### Error Recovery
- Checkpointing: Save state every N iterations
- Resume: Load from checkpoint on failure
- Validation: Pre-flight checks before expensive operations
- Circuit breaker: Disable failing components temporarily

### Monitoring
- Structured logging with contextual information
- Metric tracking: latency, success rate, memory usage
- Alerting: Configurable thresholds for anomalies

## Performance Considerations

### Optimization Strategies
1. **Lazy Loading**: Load knowledge graph nodes on-demand
2. **Caching**: Cache LLM responses and embeddings
3. **Batching**: Batch embedding generation and DB queries
4. **Parallelization**: Run experiments concurrently
5. **Streaming**: Stream large documents during parsing

### Scalability Targets
- **Knowledge Graph**: Support 100K+ documents
- **Memory**: Handle 10K+ stored experiences
- **Concurrent Experiments**: 10+ parallel executions
- **Search Iterations**: 1000+ iterations in reasonable time (<1 hour)

### Resource Management
- **Memory limits**: Configurable max memory per component
- **Timeout enforcement**: Per-experiment and per-iteration
- **Rate limiting**: Respect LLM API rate limits
- **Cleanup**: Automatic garbage collection of expired data

## Security & Privacy

### API Key Management
- Never log or print API keys
- Load from environment variables only
- Support key rotation without code changes

### Data Handling
- Optional encryption for stored memories
- Configurable data retention policies
- User consent for external data collection

### Execution Isolation
- Sandbox code execution in verification
- Resource limits (CPU, memory, network)
- Whitelist allowed operations

## Testing Strategy

### Unit Tests
- Each module has corresponding test file
- Mock external dependencies (LLM, DB)
- Test edge cases and error conditions
- Aim for >80% line coverage

### Integration Tests
- Test full discovery loop end-to-end
- Test subsystem interactions
- Test with real LLM (marked as slow/integration)
- Test persistence and recovery

### Performance Tests
- Benchmark critical paths
- Test scaling behavior
- Profile memory usage
- Measure search convergence rates

## Deployment Patterns

### Local Development
```bash
pip install -e .
export OPENAI_API_KEY=...
atlas-cycle run --objective "..." --config local.yaml
```

### Docker Container
```dockerfile
FROM python:3.11-slim
COPY . /app
RUN pip install /app
CMD ["atlas-cycle", "run", "--config", "/config/prod.yaml"]
```

### Cloud Deployment
- Package as Python wheel
- Deploy to serverless (AWS Lambda, Cloud Functions)
- Use managed vector DB (Pinecone, Weaviate)
- Store memories in cloud storage (S3, GCS)

## Future Enhancements (v0.2+)

1. **Multi-modal Support**: Images, videos in knowledge graph
2. **Distributed Execution**: Kubernetes-based experiment orchestration
3. **Advanced Visualization**: Interactive dashboard for discovery process
4. **Transfer Learning**: Pre-trained knowledge graphs for domains
5. **Active Learning**: System proposes which experiments to run next
6. **Explainability**: Generate natural language explanations of decisions
7. **Collaboration**: Multi-user shared memory and knowledge bases
