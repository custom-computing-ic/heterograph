"""QueryProcessorDFS: matches, the query state published in g.pmap ('dfs.*'), and
queries that nest (a callback running another query on the same graph)."""
import pytest

from heterograph import HGraph
from heterograph.query.qgraph import QGraph
from heterograph.query.processor_dfs import QueryProcessorDFS


#      0
#     / \
#    1   2
#   / \   \
#  3   4   5
@pytest.fixture
def tree():
    g = HGraph()
    g.add_vx(6)
    g.add_edge(0, [1, 2])
    g.add_edge(1, [3, 4])
    g.add_edge(2, 5)
    return g


def run(g, pattern="a => b", **kwargs):
    return QueryProcessorDFS().run(g, QGraph(pattern=pattern), vs=[0], **kwargs)


def pairs(matches):
    return sorted((m["a"], m["b"]) for m in matches)


ALL_PAIRS = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 3), (1, 4), (2, 5)]


def state_keys(g):
    return [k for k in QueryProcessorDFS.STATE_KEYS if k in g.pmap]


# ------------------------------------------------------------ matching
def test_matches_ancestor_descendant_pairs(tree):
    assert pairs(run(tree)) == ALL_PAIRS


def test_match_filter(tree):
    matches = run(tree, match_filter=lambda g, qg, m: m["a"] == 1)
    assert pairs(matches) == [(1, 3), (1, 4)]


def test_distance_constraints(tree):
    # fd: distance from the root to the first node of the match
    assert {m["a"] for m in run(tree, fd=1)} == {1, 2}
    # gd: distance from the root to any node of the match
    assert pairs(run(tree, gd=(0, 1))) == [(0, 1), (0, 2)]


# ------------------------------------------------------------ query state
def test_no_state_is_left_after_a_query(tree):
    run(tree)
    assert state_keys(tree) == []


def test_state_is_visible_to_callbacks(tree):
    seen = []

    def path_check(g, qg, chain, qchain):
        seen.append((g.pmap["dfs.depths"], g.pmap["dfs.root_depth"],
                     g.pmap["dfs.fd"], g.pmap["dfs.gd"]))
        return True

    run(tree, path_check=path_check, gd=(0, 5))
    assert seen
    depths, root_depth, fd, gd = seen[0]
    assert depths == {0: 0, 1: 1, 2: 1, 3: 2, 4: 2, 5: 2}
    assert root_depth == 0 and fd is None and gd == (0, 5)


def test_existing_state_is_restored(tree):
    tree.pmap["dfs.depths"] = "outer"
    run(tree)
    assert tree.pmap["dfs.depths"] == "outer"
    assert state_keys(tree) == ["dfs.depths"]


# ------------------------------------------------------------ nested queries
def test_query_inside_match_filter(tree):
    # regression: the inner query removed the outer query's state (KeyError)
    def has_two_children(g, qg, m):
        children = QueryProcessorDFS().run(g, QGraph(pattern="c"), vs=[m["a"]], fd=1)
        return len(children) == 2

    matches = run(tree, match_filter=has_two_children)
    assert pairs(matches) == [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 3), (1, 4)]
    assert state_keys(tree) == []


def test_outer_callbacks_see_outer_state_after_a_nested_query(tree):
    # graphite-style: path_check reads the depths after a nested query has run
    def match_filter(g, qg, m):
        run(g)                                   # nested query, root 0
        return True

    def path_check(g, qg, chain, qchain):
        depths = g.pmap["dfs.depths"]            # must still be the outer query's
        parent, child = chain
        return parent is None or depths[child] - depths[parent] == 1

    matches = QueryProcessorDFS().run(tree, QGraph(pattern="a => b"), vs=[1],
                                      path_check=path_check, match_filter=match_filter)
    assert pairs(matches) == [(1, 3), (1, 4)]
    assert state_keys(tree) == []


def test_deeply_nested_queries(tree):
    def level(depth):
        def match_filter(g, qg, m):
            if depth > 0:
                QueryProcessorDFS().run(g, QGraph(pattern="a => b"), vs=[0],
                                        match_filter=level(depth - 1))
            return True
        return match_filter

    assert pairs(run(tree, match_filter=level(3))) == ALL_PAIRS
    assert state_keys(tree) == []


# ------------------------------------------------------------ errors
def test_a_failing_callback_leaves_no_state(tree):
    def boom(g, qg, m):
        raise ValueError("boom")

    with pytest.raises(ValueError):
        run(tree, match_filter=boom)
    assert state_keys(tree) == []
    assert pairs(run(tree)) == ALL_PAIRS


def test_a_failing_nested_query_restores_the_outer_state(tree):
    def match_filter(g, qg, m):
        with pytest.raises(ValueError):
            QueryProcessorDFS().run(g, QGraph(pattern="a"), vs=[0],
                                    match_filter=lambda *a: (_ for _ in ()).throw(ValueError()))
        assert g.pmap["dfs.root_depth"] == 0     # the outer state is back
        return True

    assert pairs(run(tree, match_filter=match_filter)) == ALL_PAIRS
