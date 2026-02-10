"""Tests for solution graph."""

from atlas_cycle.core.solution_graph import SolutionGraph, SolutionNode
from atlas_cycle.core.types import Evaluation, Proposal


def test_solution_graph_init() -> None:
    """Test solution graph initialization."""
    sg = SolutionGraph()

    assert sg.size() == (0, 0)
    assert sg.root_id is None


def test_add_node() -> None:
    """Test adding nodes."""
    sg = SolutionGraph()

    proposal = Proposal(id="prop1", code="def test(): pass")
    node = SolutionNode(proposal=proposal)

    sg.add_node(node, is_root=True)

    assert sg.size() == (1, 0)
    assert sg.root_id == "prop1"


def test_add_child_node() -> None:
    """Test adding child nodes."""
    sg = SolutionGraph()

    parent_proposal = Proposal(id="parent", code="def parent(): pass")
    parent_node = SolutionNode(proposal=parent_proposal)
    sg.add_node(parent_node, is_root=True)

    child_proposal = Proposal(id="child", code="def child(): pass", parent_id="parent")
    child_node = SolutionNode(proposal=child_proposal, parent_id="parent")
    sg.add_node(child_node, parent_id="parent")

    assert sg.size() == (2, 1)
    assert len(parent_node.children) == 1
    assert parent_node.children[0] == "child"


def test_get_branch() -> None:
    """Test retrieving branch ancestry."""
    sg = SolutionGraph()

    # Create chain: root -> child1 -> child2
    root = SolutionNode(proposal=Proposal(id="root"))
    sg.add_node(root, is_root=True)

    child1 = SolutionNode(proposal=Proposal(id="child1", parent_id="root"), parent_id="root")
    sg.add_node(child1, parent_id="root")

    child2 = SolutionNode(proposal=Proposal(id="child2", parent_id="child1"), parent_id="child1")
    sg.add_node(child2, parent_id="child1")

    branch = sg.get_branch("child2")

    assert len(branch) == 3
    assert branch[0].id == "root"
    assert branch[1].id == "child1"
    assert branch[2].id == "child2"


def test_backpropagate() -> None:
    """Test backpropagation of values."""
    sg = SolutionGraph()

    root = SolutionNode(proposal=Proposal(id="root"))
    sg.add_node(root, is_root=True)

    child = SolutionNode(proposal=Proposal(id="child", parent_id="root"), parent_id="root")
    sg.add_node(child, parent_id="root")

    # Backpropagate value
    sg.backpropagate("child", 10.0)

    # Both nodes should be updated
    assert child.visits == 1
    assert child.value == 10.0
    assert root.visits == 1
    assert root.value == 10.0


def test_get_best_solution() -> None:
    """Test finding best solution."""
    sg = SolutionGraph()

    # Add nodes with evaluations
    prop1 = Proposal(id="prop1")
    eval1 = Evaluation(proposal_id="prop1", metrics={"score": 0.5}, success=True, feedback="OK", execution_time=1.0)
    node1 = SolutionNode(proposal=prop1, evaluation=eval1)
    sg.add_node(node1, is_root=True)

    prop2 = Proposal(id="prop2")
    eval2 = Evaluation(proposal_id="prop2", metrics={"score": 0.8}, success=True, feedback="Good", execution_time=1.0)
    node2 = SolutionNode(proposal=prop2, evaluation=eval2)
    sg.add_node(node2, parent_id="prop1")

    best = sg.get_best_solution()

    assert best is not None
    assert best.id == "prop2"
    assert best.score == 0.8
