"""Main discovery engine integrating all subsystems."""

import time
from typing import Callable, Dict, List, Optional

from atlas_cycle.core.config import Config
from atlas_cycle.core.types import Evaluation, Proposal, Result
from atlas_cycle.evolution.evolver import Evolver
from atlas_cycle.evolution.memory import MemorySystem
from atlas_cycle.generation.generator import Generator
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.llm import LLMProvider, create_llm_provider
from atlas_cycle.tools.vector_db import create_vector_db
from atlas_cycle.utils.logging import get_logger, setup_logging
from atlas_cycle.verification.verifier import Verifier

logger = get_logger(__name__)


class DiscoveryEngine:
    """
    Main discovery engine orchestrating the full scientific discovery loop.

    Coordinates Generation, Verification, and Evolution subsystems.
    """

    def __init__(
        self,
        config: Optional[Config] = None,
        llm_provider: Optional[LLMProvider] = None,
    ) -> None:
        """
        Initialize discovery engine.

        Args:
            config: Configuration (uses defaults if not provided)
            llm_provider: Optional LLM provider (created from config if not provided)
        """
        self.config = config or Config()

        # Set up logging
        setup_logging(
            level=self.config.logging.level,
            log_file=self.config.logging.file,
            structured=self.config.logging.structured,
        )

        # Initialize LLM
        if llm_provider is None:
            self.llm = create_llm_provider(
                provider=self.config.llm.provider,
                model=self.config.llm.model,
                api_key=self.config.llm.api_key,
                timeout=self.config.llm.timeout,
            )
        else:
            self.llm = llm_provider

        # Initialize embedding generator
        self.embedding_generator = EmbeddingGenerator(
            api_key=self.config.llm.api_key,
            model=self.config.embeddings.model,
        )

        # Initialize vector DB (if memory enabled)
        vector_db = None
        if self.config.memory.enabled:
            vector_db = create_vector_db(
                backend=self.config.memory.backend,
                collection_name="atlas_memory",
                persist_directory=self.config.memory.persistence_path if self.config.memory.backend == "chromadb" else None,
            )

        # Initialize memory system
        self.memory = MemorySystem(
            embedding_generator=self.embedding_generator,
            config=self.config.memory,
            vector_db=vector_db,
        )

        # Initialize subsystems
        self.generator = Generator(
            llm=self.llm,
            embedding_generator=self.embedding_generator,
            memory_system=self.memory,
        )

        self.verifier = Verifier(
            llm=self.llm,
            max_iterations=self.config.search.max_iterations,
            ucb_constant=self.config.search.ucb_constant,
        )

        self.evolver = Evolver(
            memory_system=self.memory,
            llm=self.llm,
        )

        logger.info("DiscoveryEngine initialized", config=self.config.to_dict())

    def discover(
        self,
        objective: str,
        domain: str = "general",
        evaluation_criteria: Optional[Dict] = None,
        max_iterations: Optional[int] = None,
    ) -> Result:
        """
        Run complete discovery loop.

        Args:
            objective: Research objective
            domain: Scientific domain
            evaluation_criteria: Evaluation metrics and settings
            max_iterations: Override max iterations from config

        Returns:
            Discovery results
        """
        start_time = time.time()

        logger.info(
            "Starting discovery",
            objective=objective[:100],
            domain=domain,
        )

        # Extract evaluation settings
        evaluation_criteria = evaluation_criteria or {}
        metric_name = evaluation_criteria.get("metric", "score")
        minimize = evaluation_criteria.get("minimize", False)

        # GENERATION: Create initial proposals
        logger.info("GENERATION phase")
        initial_proposals = self.generator.generate(
            objective=objective,
            domain=domain,
            num_proposals=3,
        )

        if not initial_proposals:
            logger.error("No proposals generated")
            return Result(
                objective=objective,
                discovery_report="Failed to generate initial proposals",
                total_time=time.time() - start_time,
            )

        # Create evaluation function
        evaluation_fn = self._create_evaluation_function(objective, metric_name)

        # VERIFICATION: Refine solutions
        logger.info("VERIFICATION phase")

        if max_iterations:
            original_max = self.verifier.max_iterations
            self.verifier.max_iterations = max_iterations

        experiments = self.verifier.verify(
            initial_proposals=initial_proposals,
            evaluation_fn=evaluation_fn,
            minimize=minimize,
        )

        if max_iterations:
            self.verifier.max_iterations = original_max

        # EVOLUTION: Learn from experiments
        logger.info("EVOLUTION phase")
        insights = self.evolver.evolve(
            experiments=experiments,
            objective=objective,
        )

        # Compile results
        best_exp = max(
            [e for e in experiments if e.evaluation],
            key=lambda e: e.evaluation.metrics.get(metric_name, 0.0) * (-1 if minimize else 1),
            default=None,
        )

        baseline_metrics = {}
        final_metrics = {}

        if experiments and experiments[0].evaluation:
            baseline_metrics = experiments[0].evaluation.metrics

        if best_exp and best_exp.evaluation:
            final_metrics = best_exp.evaluation.metrics

        improvement = None
        if baseline_metrics and final_metrics and metric_name in baseline_metrics:
            baseline_val = baseline_metrics[metric_name]
            final_val = final_metrics[metric_name]

            if minimize:
                improvement = (baseline_val - final_val) / baseline_val if baseline_val != 0 else 0.0
            else:
                improvement = (final_val - baseline_val) / baseline_val if baseline_val != 0 else 0.0

        # Generate discovery report
        discovery_report = self._generate_report(
            objective=objective,
            domain=domain,
            experiments=experiments,
            insights=insights,
            best_exp=best_exp,
        )

        total_time = time.time() - start_time

        result = Result(
            objective=objective,
            best_solution=best_exp.proposal if best_exp else None,
            all_experiments=experiments,
            improvement=improvement,
            baseline_metrics=baseline_metrics,
            final_metrics=final_metrics,
            discovery_report=discovery_report,
            iterations=len(experiments),
            total_time=total_time,
            metadata={
                "domain": domain,
                "insights": insights,
            },
        )

        logger.info(
            "Discovery complete",
            iterations=len(experiments),
            improvement=improvement,
            total_time=total_time,
        )

        return result

    def _create_evaluation_function(
        self, objective: str, metric_name: str
    ) -> Callable[[Proposal], Evaluation]:
        """Create evaluation function for proposals."""

        def evaluate(proposal: Proposal) -> Evaluation:
            """Evaluate a proposal using LLM."""
            try:
                # Use LLM to evaluate the proposal
                prompt = f"""Objective: {objective}

Proposal:
Code: {proposal.code or 'N/A'}
Protocol: {proposal.protocol or 'N/A'}
Parameters: {proposal.parameters}

Evaluate this proposal on a scale of 0.0 to 1.0 based on how well it addresses the objective.

Respond in this format:
SCORE: [0.0-1.0]
SUCCESS: [true/false]
FEEDBACK: [brief evaluation]
"""

                response = self.llm.generate(
                    prompt,
                    system="You are an expert scientific evaluator.",
                    temperature=0.3,
                )

                # Parse response
                lines = response.strip().split("\n")
                data: Dict[str, str] = {}

                for line in lines:
                    if ":" in line:
                        key, value = line.split(":", 1)
                        data[key.strip()] = value.strip()

                score = float(data.get("SCORE", "0.5"))
                success = data.get("SUCCESS", "false").lower() == "true"
                feedback = data.get("FEEDBACK", "No feedback provided")

                return Evaluation(
                    proposal_id=proposal.id,
                    metrics={metric_name: score},
                    success=success,
                    feedback=feedback,
                    execution_time=0.0,
                )

            except Exception as e:
                logger.warning("Evaluation failed", error=str(e), proposal_id=proposal.id)
                return Evaluation(
                    proposal_id=proposal.id,
                    metrics={metric_name: 0.0},
                    success=False,
                    feedback=f"Evaluation error: {str(e)}",
                    execution_time=0.0,
                    error=str(e),
                )

        return evaluate

    def _generate_report(
        self,
        objective: str,
        domain: str,
        experiments: List,
        insights: Dict,
        best_exp: Optional[any],
    ) -> str:
        """Generate discovery report."""
        report = f"""# Discovery Report

## Objective
{objective}

## Domain
{domain}

## Summary
- Total experiments: {len(experiments)}
- Successful experiments: {insights.get('num_successful', 0)}
- Success rate: {insights.get('success_rate', 0.0):.2%}

"""

        if best_exp and best_exp.evaluation:
            report += f"""## Best Solution
- Score: {list(best_exp.evaluation.metrics.values())[0]:.3f}
- Feedback: {best_exp.evaluation.feedback}

"""

            if best_exp.proposal.code:
                report += f"""### Code
```python
{best_exp.proposal.code}
```

"""

            if best_exp.proposal.protocol:
                report += f"""### Protocol
{best_exp.proposal.protocol}

"""

        report += f"""## Memory Statistics
- Task-Episodic Memory: {insights.get('memory_stats', {}).get('tem_size', 0)} episodes
- Strategy-Procedural Memory: {insights.get('memory_stats', {}).get('spm_size', 0)} patterns
- Semantic-Knowledge Memory: {insights.get('memory_stats', {}).get('skm_size', 0)} experiences

---
*Generated by Atlas Cycle*
"""

        return report
