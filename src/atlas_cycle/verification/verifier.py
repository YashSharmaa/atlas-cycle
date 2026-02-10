"""Verification subsystem orchestrator."""

import uuid
from datetime import datetime
from typing import Callable, Dict, List, Optional

from atlas_cycle.core.solution_graph import SolutionGraph, SolutionNode
from atlas_cycle.core.types import (
    Evaluation,
    Experiment,
    OperatorType,
    Proposal,
)
from atlas_cycle.tools.llm import LLMProvider
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class Verifier:
    """
    Verification subsystem that refines solutions through graph-augmented search.

    Orchestrates iterative experiment execution and solution optimization.
    """

    def __init__(
        self,
        llm: LLMProvider,
        max_iterations: int = 50,
        ucb_constant: float = 1.414,
    ) -> None:
        """
        Initialize verifier.

        Args:
            llm: LLM for proposal generation
            max_iterations: Maximum search iterations
            ucb_constant: UCB exploration constant
        """
        self.llm = llm
        self.max_iterations = max_iterations
        self.ucb_constant = ucb_constant
        logger.info(
            "Verifier initialized",
            max_iterations=max_iterations,
            ucb_constant=ucb_constant,
        )

    def verify(
        self,
        initial_proposals: List[Proposal],
        evaluation_fn: Callable[[Proposal], Evaluation],
        minimize: bool = False,
    ) -> List[Experiment]:
        """
        Run verification and optimization.

        Args:
            initial_proposals: Starting proposals
            evaluation_fn: Function to evaluate proposals
            minimize: Whether to minimize metric (default: maximize)

        Returns:
            List of all experiments conducted
        """
        logger.info(
            "Starting verification",
            num_initial=len(initial_proposals),
            max_iterations=self.max_iterations,
        )

        # Initialize solution graph
        solution_graph = SolutionGraph()
        experiments: List[Experiment] = []

        # Add initial proposals
        for proposal in initial_proposals:
            # Evaluate
            evaluation = evaluation_fn(proposal)

            # Create node
            node = SolutionNode(proposal=proposal, evaluation=evaluation)
            solution_graph.add_node(node, is_root=(len(experiments) == 0))

            # Record experiment
            experiments.append(
                Experiment(
                    proposal=proposal,
                    evaluation=evaluation,
                    iteration=0,
                )
            )

        # Iterative refinement
        for iteration in range(1, self.max_iterations + 1):
            # Select node to expand using UCB
            selected_node = self._select_node(solution_graph)

            if selected_node is None:
                logger.info("No node to expand, stopping search")
                break

            # Generate new proposal using primary expansion (simplified)
            new_proposal = self._expand_node(selected_node, iteration)

            if new_proposal is None:
                logger.debug("Failed to generate proposal", iteration=iteration)
                continue

            # Evaluate
            evaluation = evaluation_fn(new_proposal)

            # Add to graph
            new_node = SolutionNode(
                proposal=new_proposal,
                evaluation=evaluation,
                parent_id=selected_node.id,
            )
            solution_graph.add_node(new_node, parent_id=selected_node.id)

            # Record experiment
            experiments.append(
                Experiment(
                    proposal=new_proposal,
                    evaluation=evaluation,
                    iteration=iteration,
                )
            )

            # Backpropagate value
            score = self._extract_score(evaluation, minimize)
            solution_graph.backpropagate(new_node.id, score)

            logger.debug(
                "Iteration complete",
                iteration=iteration,
                score=score,
                success=evaluation.success,
            )

        # Log final statistics
        best = solution_graph.get_best_solution()
        logger.info(
            "Verification complete",
            iterations=len(experiments),
            best_score=best.score if best else None,
        )

        return experiments

    def _select_node(self, graph: SolutionGraph) -> Optional[SolutionNode]:
        """Select node to expand using UCB."""
        if graph.root_id is None:
            return None

        # Start from root and traverse to best leaf
        current_id = graph.root_id

        while True:
            current = graph.get_node(current_id)
            if current is None:
                return None

            # Get children
            children = graph.get_children(current_id)

            if not children:
                # Leaf node - return for expansion
                return current

            # Select best child by UCB
            best_child = graph.select_best_child(current_id, self.ucb_constant)

            if best_child is None:
                return current

            current_id = best_child.id

    def _expand_node(
        self, node: SolutionNode, iteration: int
    ) -> Optional[Proposal]:
        """
        Generate new proposal from node using primary expansion.

        Uses LLM to refine the parent proposal.
        """
        parent_proposal = node.proposal

        # Build prompt for refinement
        prompt = f"""You are refining a solution proposal.

Parent proposal:
Code: {parent_proposal.code or 'N/A'}
Protocol: {parent_proposal.protocol or 'N/A'}
Parameters: {parent_proposal.parameters}

"""

        if node.evaluation:
            prompt += f"""Previous evaluation:
Success: {node.evaluation.success}
Metrics: {node.evaluation.metrics}
Feedback: {node.evaluation.feedback}

"""

        prompt += """Generate an improved version of this proposal. Make small, targeted changes.

Respond in this format:
CODE: [improved code or 'N/A']
PROTOCOL: [improved protocol or 'N/A']
PARAMETERS: [improved parameters as JSON]
RATIONALE: [why this is better]
"""

        try:
            response = self.llm.generate(
                prompt,
                system="You are an expert at iteratively refining scientific proposals.",
                temperature=0.7,
            )

            # Parse response
            new_proposal = self._parse_proposal_response(
                response, parent_proposal, iteration
            )

            return new_proposal

        except Exception as e:
            logger.warning("Failed to expand node", error=str(e))
            return None

    def _parse_proposal_response(
        self, response: str, parent: Proposal, iteration: int
    ) -> Optional[Proposal]:
        """Parse LLM response into Proposal."""
        try:
            lines = response.strip().split("\n")
            data: Dict[str, str] = {}

            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()

            import json

            parameters = {}
            if "PARAMETERS" in data:
                try:
                    parameters = json.loads(data["PARAMETERS"])
                except:
                    parameters = parent.parameters

            return Proposal(
                id=str(uuid.uuid4()),
                hypothesis_id=parent.hypothesis_id,
                code=data.get("CODE") if data.get("CODE") != "N/A" else None,
                protocol=data.get("PROTOCOL") if data.get("PROTOCOL") != "N/A" else None,
                parameters=parameters,
                operator=OperatorType.PRIMARY,
                parent_id=parent.id,
                metadata={"iteration": iteration, "rationale": data.get("RATIONALE", "")},
                created_at=datetime.now(),
            )

        except Exception as e:
            logger.warning("Failed to parse proposal response", error=str(e))
            return None

    def _extract_score(self, evaluation: Evaluation, minimize: bool) -> float:
        """Extract primary score from evaluation."""
        if not evaluation.metrics:
            return 0.0

        score = list(evaluation.metrics.values())[0]
        return -score if minimize else score
