"""Generation subsystem orchestrator."""

import uuid
from datetime import datetime
from typing import Dict, List, Optional

from atlas_cycle.core.flow_graph import FlowGraph, FlowNode
from atlas_cycle.core.knowledge_graph import KnowledgeGraph
from atlas_cycle.core.types import Hypothesis, NodeState, NodeType, Proposal
from atlas_cycle.evolution.memory import MemorySystem
from atlas_cycle.tools.embeddings import EmbeddingGenerator
from atlas_cycle.tools.llm import LLMProvider
from atlas_cycle.utils.logging import get_logger

logger = get_logger(__name__)


class Generator:
    """
    Generation subsystem that creates hypotheses and proposals.

    Orchestrates deep research, flow-based planning, and multi-path reasoning.
    """

    def __init__(
        self,
        llm: LLMProvider,
        embedding_generator: EmbeddingGenerator,
        memory_system: Optional[MemorySystem] = None,
    ) -> None:
        """
        Initialize generator.

        Args:
            llm: LLM for generation
            embedding_generator: For knowledge retrieval
            memory_system: Optional memory for context
        """
        self.llm = llm
        self.embedding_generator = embedding_generator
        self.memory = memory_system
        self.knowledge_graph = KnowledgeGraph()
        logger.info("Generator initialized")

    def generate(
        self,
        objective: str,
        domain: str,
        context: Optional[Dict] = None,
        num_proposals: int = 3,
    ) -> List[Proposal]:
        """
        Generate proposals for an objective.

        Args:
            objective: Research objective
            domain: Scientific domain
            context: Additional context
            num_proposals: Number of proposals to generate

        Returns:
            List of proposals
        """
        logger.info(
            "Starting generation",
            objective=objective[:100],
            domain=domain,
            num_proposals=num_proposals,
        )

        # Retrieve relevant memories if available
        memory_context = ""
        if self.memory:
            spm_patterns = self.memory.spm.retrieve(objective, top_k=3, domain=domain)
            if spm_patterns:
                memory_context = "\n\nRelevant past strategies:\n"
                for pattern in spm_patterns:
                    memory_context += f"- Domain: {pattern.domain}, Success rate: {pattern.success_rate}\n"
                    memory_context += f"  Effective actions: {pattern.effective_actions}\n"

        # Build generation prompt
        prompt = f"""Research Objective: {objective}

Domain: {domain}

Context: {context or 'None provided'}

{memory_context}

Generate {num_proposals} distinct solution proposals for this objective.
Each proposal should be concrete and actionable.

For computational tasks, provide code or algorithms.
For experimental tasks, provide protocols or procedures.

Format your response as:

PROPOSAL 1:
APPROACH: [brief description]
CODE: [code/algorithm or 'N/A']
PROTOCOL: [experimental protocol or 'N/A']
PARAMETERS: [key parameters as JSON]
RATIONALE: [why this approach is promising]

PROPOSAL 2:
...

Ensure proposals are diverse and explore different solution paths.
"""

        try:
            response = self.llm.generate(
                prompt,
                system="You are an expert scientist generating innovative research proposals.",
                temperature=0.8,
                max_tokens=2000,
            )

            # Parse proposals
            proposals = self._parse_proposals(response, objective, domain)

            logger.info("Generation complete", num_proposals=len(proposals))

            return proposals

        except Exception as e:
            logger.error("Generation failed", error=str(e))
            # Return simple fallback proposal
            return [self._create_fallback_proposal(objective, domain)]

    def plan_research(
        self,
        query: str,
        max_depth: int = 3,
    ) -> FlowGraph:
        """
        Create research plan as flow graph.

        Args:
            query: Research question
            max_depth: Maximum decomposition depth

        Returns:
            Flow graph representing research plan
        """
        logger.info("Planning research", query=query[:100], max_depth=max_depth)

        # Create flow graph
        flow_graph = FlowGraph(root_query=query)

        # Decompose query into subtasks using LLM
        prompt = f"""Research Question: {query}

Decompose this into {max_depth} concrete subtasks that must be answered.

Format your response as:
TASK 1: [description]
TYPE: search|solve|answer
DEPENDS_ON: []

TASK 2: [description]
TYPE: search|solve|answer
DEPENDS_ON: [1]

...

Each task should build on previous tasks. Use TYPE to indicate:
- search: needs information gathering
- solve: needs computation/analysis
- answer: synthesizes results
"""

        try:
            response = self.llm.generate(
                prompt,
                system="You are an expert at decomposing research questions into structured plans.",
                temperature=0.5,
            )

            # Parse and build graph
            self._parse_and_build_flow_graph(response, flow_graph)

        except Exception as e:
            logger.warning("Research planning failed", error=str(e))

        logger.info("Research plan created", num_nodes=flow_graph.size())

        return flow_graph

    def _parse_proposals(
        self, response: str, objective: str, domain: str
    ) -> List[Proposal]:
        """Parse LLM response into proposals."""
        proposals = []

        # Split by "PROPOSAL" markers
        sections = response.split("PROPOSAL")[1:]  # Skip before first PROPOSAL

        for section in sections:
            try:
                proposal = self._parse_proposal_section(section, objective, domain)
                if proposal:
                    proposals.append(proposal)
            except Exception as e:
                logger.debug("Failed to parse proposal section", error=str(e))
                continue

        return proposals

    def _parse_proposal_section(
        self, section: str, objective: str, domain: str
    ) -> Optional[Proposal]:
        """Parse single proposal section."""
        lines = section.strip().split("\n")
        data: Dict[str, str] = {}

        current_key = None
        current_value = []

        for line in lines:
            if ":" in line and line.split(":")[0].strip().isupper():
                # New key
                if current_key:
                    data[current_key] = "\n".join(current_value).strip()
                key, value = line.split(":", 1)
                current_key = key.strip()
                current_value = [value.strip()]
            elif current_key:
                # Continuation of current value
                current_value.append(line.strip())

        # Save last key
        if current_key:
            data[current_key] = "\n".join(current_value).strip()

        if not data:
            return None

        # Parse parameters
        import json

        parameters = {}
        if "PARAMETERS" in data:
            try:
                parameters = json.loads(data["PARAMETERS"])
            except:
                parameters = {}

        return Proposal(
            id=str(uuid.uuid4()),
            code=data.get("CODE") if data.get("CODE") != "N/A" else None,
            protocol=data.get("PROTOCOL") if data.get("PROTOCOL") != "N/A" else None,
            parameters=parameters,
            metadata={
                "objective": objective,
                "domain": domain,
                "approach": data.get("APPROACH", ""),
                "rationale": data.get("RATIONALE", ""),
            },
            created_at=datetime.now(),
        )

    def _parse_and_build_flow_graph(
        self, response: str, flow_graph: FlowGraph
    ) -> None:
        """Parse LLM response and build flow graph."""
        # Simplified parsing - just create a few nodes
        lines = response.strip().split("\n")

        task_id = None
        task_desc = None
        task_type = NodeType.SEARCH

        for line in lines:
            if line.startswith("TASK"):
                if task_id and task_desc:
                    # Add previous task
                    flow_graph.create_node(
                        node_type=task_type,
                        description=task_desc,
                        parent_id=flow_graph.root_id,
                    )

                # Parse new task
                if ":" in line:
                    task_id = line.split(":")[0].strip()
                    task_desc = line.split(":", 1)[1].strip()

            elif line.startswith("TYPE:"):
                type_str = line.split(":", 1)[1].strip().lower()
                if type_str == "search":
                    task_type = NodeType.SEARCH
                elif type_str == "solve":
                    task_type = NodeType.SOLVE
                elif type_str == "answer":
                    task_type = NodeType.ANSWER

        # Add last task
        if task_id and task_desc:
            flow_graph.create_node(
                node_type=task_type,
                description=task_desc,
                parent_id=flow_graph.root_id,
            )

    def _create_fallback_proposal(self, objective: str, domain: str) -> Proposal:
        """Create a simple fallback proposal if generation fails."""
        return Proposal(
            id=str(uuid.uuid4()),
            code="# Implement solution here",
            parameters={"objective": objective, "domain": domain},
            metadata={"fallback": True},
            created_at=datetime.now(),
        )
