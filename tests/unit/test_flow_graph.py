"""Tests for flow graph."""

import pytest

from atlas_cycle.core.flow_graph import FlowGraph
from atlas_cycle.core.types import NodeState, NodeType


def test_flow_graph_init() -> None:
    """Test flow graph initialization."""
    fg = FlowGraph(root_query="Test query")

    assert fg.root_query == "Test query"
    assert fg.size() == 1  # Root node
    assert fg.validate_dag()


def test_create_node() -> None:
    """Test creating nodes."""
    fg = FlowGraph(root_query="Test query")

    node_id = fg.create_node(
        node_type=NodeType.SEARCH,
        description="Search for information",
        parent_id=fg.root_id,
    )

    assert node_id is not None
    assert fg.size() == 2

    node = fg.get_node(node_id)
    assert node is not None
    assert node.type == NodeType.SEARCH


def test_get_executable_nodes() -> None:
    """Test finding executable nodes."""
    fg = FlowGraph(root_query="Test query")

    # Root should be executable initially
    executable = fg.get_executable_nodes()
    assert len(executable) == 1
    assert executable[0].id == fg.root_id

    # After completing root, child should be executable
    fg.update_node_state(fg.root_id, NodeState.COMPLETED)

    child_id = fg.create_node(
        node_type=NodeType.SEARCH,
        description="Child task",
        parent_id=fg.root_id,
    )

    executable = fg.get_executable_nodes()
    assert len(executable) == 1
    assert executable[0].id == child_id


def test_validate_dag() -> None:
    """Test DAG validation."""
    fg = FlowGraph(root_query="Test query")

    node1 = fg.create_node(
        node_type=NodeType.SEARCH,
        description="Node 1",
        parent_id=fg.root_id,
    )

    node2 = fg.create_node(
        node_type=NodeType.SOLVE,
        description="Node 2",
        parent_id=node1,
    )

    # Should be valid DAG
    assert fg.validate_dag()


def test_execution_order() -> None:
    """Test topological ordering."""
    fg = FlowGraph(root_query="Test query")

    node1 = fg.create_node(
        node_type=NodeType.SEARCH,
        description="Node 1",
        parent_id=fg.root_id,
    )

    node2 = fg.create_node(
        node_type=NodeType.SOLVE,
        description="Node 2",
        parent_id=node1,
    )

    order = fg.get_execution_order()

    # Should execute in dependency order
    assert len(order) == 3
    assert order[0] == fg.root_id
    assert order[1] == node1
    assert order[2] == node2
