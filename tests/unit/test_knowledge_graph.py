"""Tests for knowledge graph."""

import pytest

from atlas_cycle.core.knowledge_graph import KnowledgeEdge, KnowledgeGraph, KnowledgeNode


def test_add_node() -> None:
    """Test adding nodes to graph."""
    kg = KnowledgeGraph()
    node = KnowledgeNode(id="doc1", type="document", content="Test content")

    kg.add_node(node)

    assert kg.size() == (1, 0)
    retrieved = kg.get_node("doc1")
    assert retrieved is not None
    assert retrieved.content == "Test content"


def test_add_edge() -> None:
    """Test adding edges to graph."""
    kg = KnowledgeGraph()

    node1 = KnowledgeNode(id="doc1", type="document", content="Content 1")
    node2 = KnowledgeNode(id="doc2", type="document", content="Content 2")

    kg.add_node(node1)
    kg.add_node(node2)

    edge = KnowledgeEdge(source="doc1", target="doc2", relation="cites")
    kg.add_edge(edge)

    assert kg.size() == (2, 1)


def test_add_edge_missing_node() -> None:
    """Test adding edge with missing node raises error."""
    kg = KnowledgeGraph()

    node1 = KnowledgeNode(id="doc1", type="document", content="Content 1")
    kg.add_node(node1)

    edge = KnowledgeEdge(source="doc1", target="doc2", relation="cites")

    with pytest.raises(ValueError):
        kg.add_edge(edge)


def test_get_neighbors() -> None:
    """Test retrieving neighbors."""
    kg = KnowledgeGraph()

    node1 = KnowledgeNode(id="doc1", type="document", content="Content 1")
    node2 = KnowledgeNode(id="doc2", type="document", content="Content 2")
    node3 = KnowledgeNode(id="doc3", type="document", content="Content 3")

    kg.add_node(node1)
    kg.add_node(node2)
    kg.add_node(node3)

    kg.add_edge(KnowledgeEdge(source="doc1", target="doc2", relation="cites"))
    kg.add_edge(KnowledgeEdge(source="doc1", target="doc3", relation="related_to"))

    neighbors = kg.get_neighbors("doc1")
    assert len(neighbors) == 2

    cite_neighbors = kg.get_neighbors("doc1", relation="cites")
    assert len(cite_neighbors) == 1
    assert cite_neighbors[0].id == "doc2"


def test_get_nodes_by_type() -> None:
    """Test filtering nodes by type."""
    kg = KnowledgeGraph()

    kg.add_node(KnowledgeNode(id="doc1", type="document", content="Doc 1"))
    kg.add_node(KnowledgeNode(id="doc2", type="document", content="Doc 2"))
    kg.add_node(KnowledgeNode(id="concept1", type="concept", content="Concept 1"))

    documents = kg.get_nodes_by_type("document")
    assert len(documents) == 2

    concepts = kg.get_nodes_by_type("concept")
    assert len(concepts) == 1
