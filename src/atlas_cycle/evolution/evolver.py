"""Evolution subsystem orchestrator."""

from datetime import datetime
from typing import Dict, List, Optional

from atlas_cycle.core.types import (
    Experiment,
    SKMExperience,
    SPMPattern,
    TEMEpisode,
)
from atlas_cycle.evolution.memory import MemorySystem
from atlas_cycle.tools.llm import LLMProvider
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class Evolver:
    """
    Evolution subsystem that analyzes outcomes and updates memory.

    Transforms experimental results into learned knowledge stored in
    SPM, TEM, and SKM.
    """

    def __init__(
        self,
        memory_system: MemorySystem,
        llm: LLMProvider,
    ) -> None:
        """
        Initialize evolver.

        Args:
            memory_system: Memory system for storage
            llm: LLM for analysis and extraction
        """
        self.memory = memory_system
        self.llm = llm
        logger.info("Evolver initialized")

    def evolve(
        self,
        experiments: List[Experiment],
        objective: str,
    ) -> Dict[str, any]:
        """
        Analyze experiments and update memories.

        Args:
            experiments: List of completed experiments
            objective: Original research objective

        Returns:
            Insights and statistics
        """
        logger.info("Starting evolution", num_experiments=len(experiments))

        # Update Task-Episodic Memory (TEM)
        self._update_tem(experiments)

        # Extract patterns for Strategy-Procedural Memory (SPM)
        if len(experiments) >= 5:  # Need enough data for pattern extraction
            self._update_spm(experiments, objective)

        # Extract high-level knowledge for Semantic-Knowledge Memory (SKM)
        if len(experiments) >= 10:
            self._update_skm(experiments, objective)

        insights = self._generate_insights(experiments)

        logger.info(
            "Evolution complete",
            tem_size=self.memory.tem.size(),
            spm_size=self.memory.spm.size(),
            skm_size=self.memory.skm.size(),
        )

        return insights

    def _update_tem(self, experiments: List[Experiment]) -> None:
        """Update Task-Episodic Memory with recent experiments."""
        for exp in experiments:
            if exp.evaluation is None:
                continue

            # Determine if this was an improvement
            improvement = exp.evaluation.success

            # Create episode
            episode = TEMEpisode(
                episode_id=exp.proposal.id,
                method=exp.proposal,
                metrics=exp.evaluation.metrics,
                improvement=improvement,
                feedback=exp.evaluation.feedback,
                timestamp=datetime.now(),
            )

            self.memory.tem.store(episode)

        logger.debug("TEM updated", num_episodes=len(experiments))

    def _update_spm(self, experiments: List[Experiment], objective: str) -> None:
        """Extract procedural patterns for SPM."""
        # Analyze successful trajectories
        successful = [exp for exp in experiments if exp.evaluation and exp.evaluation.success]

        if not successful:
            logger.debug("No successful experiments for SPM extraction")
            return

        # Use LLM to extract patterns
        prompt = self._build_spm_extraction_prompt(successful, objective)

        try:
            response = self.llm.generate(
                prompt,
                system="You are an expert at analyzing scientific experiments and extracting reusable procedural patterns.",
                temperature=0.3,
            )

            # Parse response and create pattern
            pattern = self._parse_spm_response(response, experiments)

            if pattern:
                self.memory.spm.store(pattern)
                logger.debug("SPM pattern extracted and stored")

        except Exception as e:
            logger.warning("Failed to extract SPM pattern", error=str(e))

    def _update_skm(self, experiments: List[Experiment], objective: str) -> None:
        """Extract semantic knowledge for SKM."""
        # Use LLM to extract high-level principles
        prompt = self._build_skm_extraction_prompt(experiments, objective)

        try:
            response = self.llm.generate(
                prompt,
                system="You are an expert at distilling scientific insights into general principles.",
                temperature=0.3,
            )

            # Parse response and create experience
            experience = self._parse_skm_response(response, experiments)

            if experience:
                self.memory.skm.store(experience)
                logger.debug("SKM experience extracted and stored")

        except Exception as e:
            logger.warning("Failed to extract SKM experience", error=str(e))

    def _generate_insights(self, experiments: List[Experiment]) -> Dict[str, any]:
        """Generate insights from experiments."""
        successful = [e for e in experiments if e.evaluation and e.evaluation.success]
        success_rate = len(successful) / len(experiments) if experiments else 0.0

        return {
            "success_rate": success_rate,
            "num_experiments": len(experiments),
            "num_successful": len(successful),
            "memory_stats": self.memory.get_stats(),
        }

    def _build_spm_extraction_prompt(
        self, experiments: List[Experiment], objective: str
    ) -> str:
        """Build prompt for SPM pattern extraction."""
        exp_summaries = []
        for exp in experiments[:5]:  # Limit to avoid token overflow
            if exp.evaluation:
                exp_summaries.append(
                    f"- Method: {exp.proposal.code or exp.proposal.protocol or 'N/A'}\n"
                    f"  Result: {exp.evaluation.feedback}\n"
                    f"  Metrics: {exp.evaluation.metrics}"
                )

        return f"""Objective: {objective}

Successful experiments:
{chr(10).join(exp_summaries)}

Extract a reusable procedural pattern from these experiments. Identify:
1. Key decision points that led to success
2. Effective actions that should be repeated
3. Potential failure modes to avoid

Format your response as:
DOMAIN: [scientific domain]
SUCCESS_RATE: [0.0-1.0]
DECISION_POINTS: [list key decisions]
EFFECTIVE_ACTIONS: [list successful actions]
FAILURE_MODES: [list things to avoid]
"""

    def _build_skm_extraction_prompt(
        self, experiments: List[Experiment], objective: str
    ) -> str:
        """Build prompt for SKM experience extraction."""
        return f"""Objective: {objective}

Analyze {len(experiments)} experiments and extract high-level methodological insights.

Identify:
1. General methodology that emerged
2. Underlying scientific principle
3. Domains where this approach is applicable

Format your response as:
METHODOLOGY: [description]
PRINCIPLE: [underlying principle]
APPLICABILITY: [list of domains]
NOVELTY: [0.0-1.0 score]
"""

    def _parse_spm_response(
        self, response: str, experiments: List[Experiment]
    ) -> Optional[SPMPattern]:
        """Parse LLM response into SPM pattern."""
        try:
            lines = response.strip().split("\n")
            data: Dict[str, any] = {}

            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()

            return SPMPattern(
                trajectory_id=f"spm_{experiments[0].proposal.id}",
                domain=data.get("DOMAIN", "general"),
                success_rate=float(data.get("SUCCESS_RATE", "0.5")),
                decision_points=[{"desc": data.get("DECISION_POINTS", "")}],
                effective_actions=[{"desc": data.get("EFFECTIVE_ACTIONS", "")}],
                failure_modes=[{"desc": data.get("FAILURE_MODES", "")}],
            )
        except Exception as e:
            logger.warning("Failed to parse SPM response", error=str(e))
            return None

    def _parse_skm_response(
        self, response: str, experiments: List[Experiment]
    ) -> Optional[SKMExperience]:
        """Parse LLM response into SKM experience."""
        try:
            lines = response.strip().split("\n")
            data: Dict[str, any] = {}

            for line in lines:
                if ":" in line:
                    key, value = line.split(":", 1)
                    data[key.strip()] = value.strip()

            applicability = data.get("APPLICABILITY", "").split(",")
            applicability = [a.strip() for a in applicability if a.strip()]

            return SKMExperience(
                experience_id=f"skm_{experiments[0].proposal.id}",
                methodology=data.get("METHODOLOGY", ""),
                principle=data.get("PRINCIPLE", ""),
                applicability=applicability,
                evidence=[e.proposal.id for e in experiments[:5]],
                novelty_score=float(data.get("NOVELTY", "0.7")),
            )
        except Exception as e:
            logger.warning("Failed to parse SKM response", error=str(e))
            return None
