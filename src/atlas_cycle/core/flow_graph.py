"""Flow graph for research task decomposition."""

from typing import Any, Dict, List, Optional, Set

import networkx as nx

from atlas_cycle.core.types import NodeState, NodeType


class FlowNode:
    """A node in the flow graph representing a research subtask."""

    def __init__(
        self,
        node_id: str,
        node_type: NodeType,
        description: str,
        state: NodeState = NodeState.PENDING,
        context: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Initialize a flow node."""
        self.id = node_id
        self.type = node_type
        self.description = description
        self.state = state
        self.context = context or {}
        self.dependencies: List[str] = []

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "id": self.id,
            "type": self.type.value,
            "description": self.description,
            "state": self.state.value,
            "context": self.context,
            "dependencies": self.dependencies,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FlowNode":
        """Create from dictionary."""
        node = cls(
            node_id=data["id"],
            node_type=NodeType(data["type"]),
            description=data["description"],
            state=NodeState(data["state"]),
            context=data.get("context", {}),
        )
        node.dependencies = data.get("dependencies", [])
        return node


class FlowGraph:
    """
    DAG for representing research task decomposition.

    Nodes are research subtasks (search, solve, answer).
    Edges represent dependencies and information flow.
    """

    def __init__(self, root_query: str) -> None:
        """Initialize flow graph with root query."""
        self.graph = nx.DiGraph()
        self.root_query = root_query
        self._node_count = 0

        # Create root node
        root_id = self._generate_id()
        root = FlowNode(
            node_id=root_id,
            node_type=NodeType.ANSWER,
            description=root_query,
            state=NodeState.PENDING,
        )
        self.add_node(root)
        self.root_id = root_id

    def _generate_id(self) -> str:
        """Generate unique node ID."""
        self._node_count += 1
        return f"node_{self._node_count}"

    def add_node(
        self,
        node: FlowNode,
        parent_id: Optional[str] = None,
        relation: str = "requires_result_from",
    ) -> str:
        """Add a node to the graph."""
        self.graph.add_node(node.id, node=node)

        if parent_id is not None:
            if parent_id not in self.graph:
                raise ValueError(f"Parent node {parent_id} not in graph")
            self.graph.add_edge(parent_id, node.id, relation=relation)
            node.dependencies.append(parent_id)

        return node.id

    def create_node(
        self,
        node_type: NodeType,
        description: str,
        parent_id: Optional[str] = None,
        relation: str = "requires_result_from",
    ) -> str:
        """Create and add a new node."""
        node_id = self._generate_id()
        node = FlowNode(node_id=node_id, node_type=node_type, description=description)
        return self.add_node(node, parent_id, relation)

    def get_node(self, node_id: str) -> Optional[FlowNode]:
        """Get a node by ID."""
        if node_id not in self.graph:
            return None
        return self.graph.nodes[node_id]["node"]

    def update_node_state(self, node_id: str, state: NodeState) -> None:
        """Update the state of a node."""
        node = self.get_node(node_id)
        if node:
            node.state = state

    def update_node_context(self, node_id: str, context: Dict[str, Any]) -> None:
        """Update the context of a node."""
        node = self.get_node(node_id)
        if node:
            node.context.update(context)

    def get_executable_nodes(self) -> List[FlowNode]:
        """
        Get nodes that are ready to execute.

        A node is executable if:
        1. Its state is PENDING
        2. All its dependencies are COMPLETED
        """
        executable = []
        for node_id in self.graph.nodes():
            node = self.get_node(node_id)
            if node and node.state == NodeState.PENDING:
                # Check if all dependencies are completed
                dependencies_met = all(
                    self.get_node(dep_id).state == NodeState.COMPLETED
                    for dep_id in node.dependencies
                    if self.get_node(dep_id) is not None
                )
                if dependencies_met:
                    executable.append(node)
        return executable

    def get_dependencies(self, node_id: str) -> List[FlowNode]:
        """Get all dependency nodes for a given node."""
        node = self.get_node(node_id)
        if not node:
            return []
        return [self.get_node(dep_id) for dep_id in node.dependencies if self.get_node(dep_id)]

    def is_complete(self) -> bool:
        """Check if all nodes are completed."""
        return all(
            self.get_node(nid).state == NodeState.COMPLETED for nid in self.graph.nodes()
        )

    def validate_dag(self) -> bool:
        """Validate that the graph is a DAG (no cycles)."""
        return nx.is_directed_acyclic_graph(self.graph)

    def get_execution_order(self) -> List[str]:
        """Get topological ordering of nodes for execution."""
        if not self.validate_dag():
            raise ValueError("Graph contains cycles, cannot determine execution order")
        return list(nx.topological_sort(self.graph))

    def to_dict(self) -> Dict[str, Any]:
        """Serialize graph to dictionary."""
        return {
            "root_query": self.root_query,
            "root_id": self.root_id,
            "nodes": [self.get_node(nid).to_dict() for nid in self.graph.nodes()],
            "edges": [
                {"source": u, "target": v, "relation": data.get("relation")}
                for u, v, data in self.graph.edges(data=True)
            ],
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "FlowGraph":
        """Deserialize graph from dictionary."""
        # Create empty graph
        fg = object.__new__(cls)
        fg.graph = nx.DiGraph()
        fg.root_query = data["root_query"]
        fg.root_id = data["root_id"]
        fg._node_count = len(data["nodes"])

        # Add nodes
        for node_data in data["nodes"]:
            node = FlowNode.from_dict(node_data)
            fg.graph.add_node(node.id, node=node)

        # Add edges
        for edge in data["edges"]:
            fg.graph.add_edge(edge["source"], edge["target"], relation=edge["relation"])

        return fg

    def size(self) -> int:
        """Return number of nodes."""
        return self.graph.number_of_nodes()
