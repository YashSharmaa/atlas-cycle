"""Knowledge graph for cross-disciplinary knowledge representation."""

from typing import Any, Dict, List, Optional, Set, Tuple

import networkx as nx
from pydantic import BaseModel, Field


class KnowledgeNode(BaseModel):
    """A node in the knowledge graph."""

    id: str
    type: str  # document, concept, method, dataset, problem
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    embedding: Optional[List[float]] = None


class KnowledgeEdge(BaseModel):
    """An edge in the knowledge graph."""

    source: str
    target: str
    relation: str  # cites, requires, solves, related_to, produces
    weight: float = 1.0
    metadata: Dict[str, Any] = Field(default_factory=dict)


class KnowledgeGraph:
    """
    Heterogeneous knowledge graph for representing scientific knowledge.

    Supports nodes of different types (documents, concepts, methods, datasets, problems)
    and typed edges representing relationships between them.
    """

    def __init__(self) -> None:
        """Initialize empty knowledge graph."""
        self.graph = nx.DiGraph()
        self._node_types: Dict[str, Set[str]] = {}
        self._edge_types: Dict[str, List[Tuple[str, str]]] = {}

    def add_node(self, node: KnowledgeNode) -> None:
        """Add a node to the graph."""
        self.graph.add_node(node.id, **node.model_dump())

        # Track node types
        if node.type not in self._node_types:
            self._node_types[node.type] = set()
        self._node_types[node.type].add(node.id)

    def add_edge(self, edge: KnowledgeEdge) -> None:
        """Add an edge to the graph."""
        if edge.source not in self.graph:
            raise ValueError(f"Source node {edge.source} not in graph")
        if edge.target not in self.graph:
            raise ValueError(f"Target node {edge.target} not in graph")

        self.graph.add_edge(
            edge.source, edge.target, relation=edge.relation, weight=edge.weight, **edge.metadata
        )

        # Track edge types
        if edge.relation not in self._edge_types:
            self._edge_types[edge.relation] = []
        self._edge_types[edge.relation].append((edge.source, edge.target))

    def get_node(self, node_id: str) -> Optional[KnowledgeNode]:
        """Retrieve a node by ID."""
        if node_id not in self.graph:
            return None
        data = self.graph.nodes[node_id]
        return KnowledgeNode(**data)

    def get_neighbors(
        self, node_id: str, relation: Optional[str] = None
    ) -> List[KnowledgeNode]:
        """Get neighboring nodes, optionally filtered by edge relation."""
        if node_id not in self.graph:
            return []

        neighbors = []
        for neighbor in self.graph.neighbors(node_id):
            edge_data = self.graph.edges[node_id, neighbor]
            if relation is None or edge_data.get("relation") == relation:
                neighbors.append(self.get_node(neighbor))

        return [n for n in neighbors if n is not None]

    def find_paths(
        self, source: str, target: str, max_length: int = 5
    ) -> List[List[str]]:
        """Find paths between two nodes up to max_length."""
        try:
            paths = nx.all_simple_paths(self.graph, source, target, cutoff=max_length)
            return list(paths)
        except (nx.NodeNotFound, nx.NetworkXNoPath):
            return []

    def get_nodes_by_type(self, node_type: str) -> List[KnowledgeNode]:
        """Get all nodes of a specific type."""
        node_ids = self._node_types.get(node_type, set())
        return [self.get_node(nid) for nid in node_ids if self.get_node(nid) is not None]

    def get_edges_by_type(self, relation: str) -> List[KnowledgeEdge]:
        """Get all edges of a specific relation type."""
        edges = []
        for source, target in self._edge_types.get(relation, []):
            edge_data = self.graph.edges[source, target]
            edges.append(
                KnowledgeEdge(
                    source=source,
                    target=target,
                    relation=edge_data["relation"],
                    weight=edge_data.get("weight", 1.0),
                    metadata={
                        k: v
                        for k, v in edge_data.items()
                        if k not in ["relation", "weight"]
                    },
                )
            )
        return edges

    def subgraph(self, node_ids: List[str]) -> "KnowledgeGraph":
        """Create a subgraph containing only specified nodes."""
        kg = KnowledgeGraph()
        subg = self.graph.subgraph(node_ids)

        for node_id in subg.nodes():
            node = self.get_node(node_id)
            if node:
                kg.add_node(node)

        for source, target, data in subg.edges(data=True):
            kg.add_edge(
                KnowledgeEdge(
                    source=source,
                    target=target,
                    relation=data["relation"],
                    weight=data.get("weight", 1.0),
                    metadata={
                        k: v for k, v in data.items() if k not in ["relation", "weight"]
                    },
                )
            )

        return kg

    def size(self) -> Tuple[int, int]:
        """Return number of nodes and edges."""
        return self.graph.number_of_nodes(), self.graph.number_of_edges()

    def clear(self) -> None:
        """Clear the graph."""
        self.graph.clear()
        self._node_types.clear()
        self._edge_types.clear()
