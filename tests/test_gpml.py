import os
import sys

import pytest

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))

from gpml import Edge, Graph, Node, Segment, dedup, match, select  # noqa: E402
from gpml.claims import evaluate  # noqa: E402
from gpml.extension import compare, graph_rates, random_graph  # noqa: E402


@pytest.fixture(scope="module")
def claims():
    return evaluate()


def test_trail_dave_aretha(claims):
    assert claims["5.1 TRAIL Dave->*Aretha"] == 3
    assert claims["5.1 ANY SHORTEST Dave->*Aretha"] == [("a6", "t5", "a3", "t2", "a2")]


def test_selector_after_restrictor(claims):
    assert claims["5.1 ALL SHORTEST TRAIL Dave->*Aretha->*Mike lengths"] == [7, 7]
    assert claims["5.1 ALL SHORTEST walks Dave->*Aretha->*Mike, then keep trails"] == 0


def test_running_example(claims):
    assert claims["6 TRAIL transfer counts n with matches"] == [4, 7]
    assert (claims["6 TRAIL annotated path bindings"], claims["6 TRAIL reduced after dedup"],
            claims["6 TRAIL multiset alternation"]) == (4, 2, 4)
    assert len(claims["6 ALL SHORTEST reduced"]) == 1


def _tiny():
    nodes = [Node(v, frozenset({"Account"})) for v in "abc"]
    edges = [Edge("x", "a", "b", frozenset()), Edge("y", "b", "a", frozenset()),
             Edge("z", "a", "c", frozenset()), Edge("w", "b", "c", frozenset())]
    return Graph(nodes, edges)


def test_restrictors_on_cycle():
    g = _tiny()
    seg = [Segment(lambda e: True, lambda n: n.id == "a", lo=1)]
    assert len(dedup(match(g, lambda n: n.id == "a", seg, restrictor="TRAIL"))) == 1
    assert len(dedup(match(g, lambda n: n.id == "a", seg, restrictor="SIMPLE"))) == 1
    assert len(dedup(match(g, lambda n: n.id == "a", seg, restrictor="ACYCLIC"))) == 0


def test_unrestricted_needs_cap():
    with pytest.raises(ValueError):
        match(_tiny(), lambda n: True, [Segment(lambda e: True, lambda n: True)])


def test_select_partitions_by_endpoints():
    bs = [(("a", "x", "b"), (1,)), (("a", "z", "c"), (1,)), (("a", "x", "b", "w", "c"), (2,))]
    assert len(select(bs, "ALL SHORTEST")) == 2


def test_one_segment_never_discordant():
    g = random_graph(5, 8, 3)
    assert graph_rates(g)["one_segment"]["discordant"] == 0


def test_compare_detects_swap_loss():
    # a->b->a->c: the shortest walk a->*b->*c via waypoint b is a,x,b,w,c (a trail), so no loss
    assert compare(_tiny(), "a", ("b", "c")) == (True, False)


def test_runner_refuses_broken_seal(tmp_path, monkeypatch):
    import importlib.util
    spec = importlib.util.spec_from_file_location("runner", os.path.join(PKG, "scripts", "run_extension.py"))
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    monkeypatch.setattr(runner.integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        runner.main()


def test_open_new_refuses_overwrite(tmp_path):
    sys.path.insert(0, os.path.expanduser("~/workspace/Personal/professor-research/toolkit"))
    from prt import integrity
    p = tmp_path / "r.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))
