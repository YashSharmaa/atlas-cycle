"""Solution graph for optimization search."""

import math
from typing import Any, Dict, List, Optional, Tuple

import networkx as nx

from atlas_cycle.core.types import Evaluation, OperatorType, Proposal


class SolutionNode:
    """A node in the solution graph representing a candidate solution."""

    def __init__(
        self,
        proposal: Proposal,
        evaluation: Optional[Evaluation] = None,
        parent_id: Optional[str] = None,
    ) -> None:
        """Initialize a solution node."""
        self.proposal = proposal
        self.evaluation = evaluation
        self.parent_id = parent_id

        # MCTS statistics
        self.visits = 0
        self.value = 0.0
        self.children: List[str] = []

    @property
    def id(self) -> str:
        """Get node ID from proposal."""
        return self.proposal.id

    @property
    def is_evaluated(self) -> bool:
        """Check if node has been evaluated."""
        return self.evaluation is not None

    @property
    def score(self) -> float:
        """Get evaluation score (0.0 if not evaluated)."""
        if not self.is_evaluated or not self.evaluation:
            return 0.0
        # Use first metric value as primary score
        if self.evaluation.metrics:
            return list(self.evaluation.metrics.values())[0]
        return 0.0

    def ucb_score(self, parent_visits: int, c: float = 1.414) -> float:
        """
        Calculate UCB (Upper Confidence Bound) score for node selection.

        UCB = exploitation + exploration
            = (value / visits) + C * sqrt(ln(parent_visits) / visits)
        """
        if self.visits == 0:
            return float("inf")  # Prioritize unvisited nodes

        exploitation = self.value / self.visits
        exploration = c * math.sqrt(math.log(parent_visits) / self.visits)
        return exploitation + exploration

    def to_dict(self) -> Dict[str, Any]:
        """Serialize to dictionary."""
        return {
            "proposal": self.proposal.model_dump(),
            "evaluation": self.evaluation.model_dump() if self.evaluation else None,
            "parent_id": self.parent_id,
            "visits": self.visits,
            "value": self.value,
            "children": self.children,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SolutionNode":
        """Deserialize from dictionary."""
        node = cls(
            proposal=Proposal(**data["proposal"]),
            evaluation=Evaluation(**data["evaluation"]) if data["evaluation"] else None,
            parent_id=data.get("parent_id"),
        )
        node.visits = data.get("visits", 0)
        node.value = data.get("value", 0.0)
        node.children = data.get("children", [])
        return node


class SolutionGraph:
    """
    Graph structure for solution optimization search.

    Unlike a tree, this graph allows nodes to reference solutions from other branches,
    enabling cross-branch learning and more efficient exploration.
    """

    def __init__(self) -> None:
        """Initialize empty solution graph."""
        self.graph = nx.DiGraph()
        self.root_id: Optional[str] = None

    def add_node(
        self, node: SolutionNode, parent_id: Optional[str] = None, is_root: bool = False
    ) -> str:
        """Add a solution node to the graph."""
        self.graph.add_node(node.id, node=node)

        if is_root:
            self.root_id = node.id

        if parent_id is not None:
            if parent_id not in self.graph:
                raise ValueError(f"Parent node {parent_id} not in graph")
            self.graph.add_edge(parent_id, node.id, edge_type="parent_child")

            # Update parent's children list
            parent_node = self.get_node(parent_id)
            if parent_node and node.id not in parent_node.children:
                parent_node.children.append(node.id)

        return node.id

    def add_reference_edge(self, source_id: str, target_id: str) -> None:
        """
        Add a reference edge (for cross-branch references).

        This doesn't establish parent-child relationship but indicates
        that source was inspired by target.
        """
        if source_id not in self.graph or target_id not in self.graph:
            raise ValueError("Both nodes must exist in graph")
        self.graph.add_edge(source_id, target_id, edge_type="reference")

    def get_node(self, node_id: str) -> Optional[SolutionNode]:
        """Get a node by ID."""
        if node_id not in self.graph:
            return None
        return self.graph.nodes[node_id]["node"]

    def get_parent(self, node_id: str) -> Optional[SolutionNode]:
        """Get the parent node."""
        node = self.get_node(node_id)
        if not node or not node.parent_id:
            return None
        return self.get_node(node.parent_id)

    def get_children(self, node_id: str) -> List[SolutionNode]:
        """Get all child nodes."""
        node = self.get_node(node_id)
        if not node:
            return []
        return [self.get_node(cid) for cid in node.children if self.get_node(cid)]

    def get_branch(self, node_id: str) -> List[SolutionNode]:
        """Get the full branch (ancestry) leading to a node."""
        branch = []
        current_id: Optional[str] = node_id

        while current_id is not None:
            node = self.get_node(current_id)
            if node:
                branch.append(node)
                current_id = node.parent_id
            else:
                break

        return list(reversed(branch))  # Root to leaf order

    def select_best_child(self, node_id: str, c: float = 1.414) -> Optional[SolutionNode]:
        """
        Select the best child using UCB.

        Args:
            node_id: Parent node ID
            c: UCB exploration constant

        Returns:
            Child node with highest UCB score, or None if no children
        """
        children = self.get_children(node_id)
        if not children:
            return None

        parent = self.get_node(node_id)
        if not parent:
            return None

        return max(children, key=lambda child: child.ucb_score(parent.visits, c))

    def backpropagate(self, node_id: str, value: float) -> None:
        """
        Backpropagate a value up the tree from node to root.

        Updates visits and cumulative value for all ancestors.
        """
        current_id: Optional[str] = node_id

        while current_id is not None:
            node = self.get_node(current_id)
            if node:
                node.visits += 1
                node.value += value
                current_id = node.parent_id
            else:
                break

    def get_best_solution(self) -> Optional[SolutionNode]:
        """Get the solution with the highest score."""
        if not self.graph.nodes():
            return None

        best_node = None
        best_score = float("-inf")

        for node_id in self.graph.nodes():
            node = self.get_node(node_id)
            if node and node.is_evaluated and node.score > best_score:
                best_score = node.score
                best_node = node

        return best_node

    def get_top_k_solutions(self, k: int = 10) -> List[SolutionNode]:
        """Get the top K solutions by score."""
        evaluated_nodes = [
            node for node_id in self.graph.nodes() if (node := self.get_node(node_id)) and node.is_evaluated
        ]

        evaluated_nodes.sort(key=lambda n: n.score, reverse=True)
        return evaluated_nodes[:k]

    def get_nodes_by_operator(self, operator: OperatorType) -> List[SolutionNode]:
        """Get all nodes generated by a specific operator."""
        return [
            node
            for node_id in self.graph.nodes()
            if (node := self.get_node(node_id))
            and node.proposal.operator == operator
        ]

    def size(self) -> Tuple[int, int]:
        """Return number of nodes and edges."""
        return self.graph.number_of_nodes(), self.graph.number_of_edges()

    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph to dictionary."""
        return {
            "root_id": self.root_id,
            "nodes": [self.get_node(nid).to_dict() for nid in self.graph.nodes()],
            "edges": [
                {"source": u, "target": v, "type": data.get("edge_type", "parent_child")}
                for u, v, data in self.graph.edges(data=True)
            ],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SolutionGraph":
        """Deserialize graph from dictionary."""
        sg = cls()
        sg.root_id = data.get("root_id")

        # Add nodes
        for node_data in data["nodes"]:
            node = SolutionNode.from_dict(node_data)
            sg.graph.add_node(node.id, node=node)

        # Add edges
        for edge in data["edges"]:
            sg.graph.add_edge(edge["source"], edge["target"], edge_type=edge["type"])

        return sg
