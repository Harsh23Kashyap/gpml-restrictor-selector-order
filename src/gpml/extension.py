"""Restrictor-then-selector versus selector-then-restrictor on random directed multigraphs."""
import random

from . import Edge, Graph, Node, Segment, dedup, match, select, shortest_cap


def random_graph(n_nodes, n_edges, seed):
    rng = random.Random(seed)
    ids = [f"v{i}" for i in range(n_nodes)]
    nodes = [Node(v, frozenset({"Account"}), {"owner": v}) for v in ids]
    edges = []
    for k in range(n_edges):
        s, d = rng.sample(ids, 2)
        edges.append(Edge(f"e{k}", s, d, frozenset({"Transfer"})))
    return Graph(nodes, edges)


def _is(v):
    return lambda n: n.id == v


def _all(e):
    return True


def _trail(path):
    es = path[1::2]
    return len(set(es)) == len(es)


def compare(g, src, stops):
    """(eligible, discordant) for one endpoint tuple.

    eligible: GPML order (TRAIL, then ALL SHORTEST) returns at least one binding.
    discordant: swapped order (ALL SHORTEST over walks, then keep trails) returns a different set.
    """
    segs = [Segment(_all, _is(v), lo=0) for v in stops]
    right = select(dedup(match(g, _is(src), segs, restrictor="TRAIL")), "ALL SHORTEST")
    if not right:
        return False, False
    walks = select(dedup(match(g, _is(src), segs, max_len=shortest_cap(g, segs))), "ALL SHORTEST")
    swapped = [b for b in walks if _trail(b[0])]
    return True, sorted(right) != sorted(swapped)


def graph_rates(g):
    """Per-graph discordance among eligible tuples: two-segment s->*w->*t and one-segment s->*t (mechanism check)."""
    ids = sorted(g.nodes)
    out = {}
    for name, tuples in (("two_segment", [(s, (w, t)) for s in ids for w in ids for t in ids if len({s, w, t}) == 3]),
                         ("one_segment", [(s, (t,)) for s in ids for t in ids if s != t])):
        elig = disc = 0
        for s, stops in tuples:
            e, d = compare(g, s, stops)
            elig += e
            disc += d
        out[name] = {"eligible": elig, "discordant": disc, "rate": disc / elig if elig else None}
    return out
