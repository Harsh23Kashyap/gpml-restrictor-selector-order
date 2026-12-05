"""Own evaluator for a subset of GPML path patterns (restrictors, selectors, deduplication).

Scope: directed edges only, a pattern is a chain of segments, each segment a quantified
edge pattern between two node patterns. Written from the semantics in arXiv 2112.06217
Sections 5 and 6; not the authors' code (none was released).
"""
from dataclasses import dataclass, field


@dataclass(frozen=True)
class Node:
    id: str
    labels: frozenset
    props: dict = field(default_factory=dict, hash=False, compare=False)


@dataclass(frozen=True)
class Edge:
    id: str
    src: str
    dst: str
    labels: frozenset
    props: dict = field(default_factory=dict, hash=False, compare=False)


class Graph:
    def __init__(self, nodes, edges):
        self.nodes = {n.id: n for n in nodes}
        self.edges = list(edges)
        self.out = {n: [] for n in self.nodes}
        for e in self.edges:
            self.out[e.src].append(e)


@dataclass(frozen=True)
class Segment:
    """`-[edge_pred]->{lo,hi}` followed by a node pattern `node_pred`. hi=None means unbounded."""
    edge_pred: object
    node_pred: object
    lo: int = 1
    hi: object = None


def _ok_restrictor(nodes, edges, restrictor):
    if restrictor is None:
        return True
    if restrictor == "TRAIL":
        return len(set(edges)) == len(edges)
    if restrictor == "ACYCLIC":
        return len(set(nodes)) == len(nodes)
    if restrictor == "SIMPLE":
        inner = nodes[:-1] if len(nodes) > 1 and nodes[0] == nodes[-1] else nodes
        return len(set(inner)) == len(inner) and nodes[-1] not in nodes[1:-1]
    raise ValueError(restrictor)


def _prefix_ok(nodes, edges, restrictor):
    """Pruning test on a partial walk. SIMPLE may still close a cycle on the last step, so it prunes like ACYCLIC
    except that the newest node may equal the first."""
    if restrictor in (None,):
        return True
    if restrictor == "TRAIL":
        return len(set(edges)) == len(edges)
    if restrictor == "ACYCLIC":
        return len(set(nodes)) == len(nodes)
    if restrictor == "SIMPLE":
        body = nodes[1:]
        if len(set(body)) != len(body):
            return False
        return nodes[0] not in nodes[1:-1]
    raise ValueError(restrictor)


def match(graph, start_pred, segments, restrictor=None, max_len=None):
    """All path bindings of the chain pattern, as tuples (path, cuts).

    path alternates node and edge ids; cuts are the node positions (indexes into the node list) where each
    segment ends, so two bindings on one path with different waypoint positions stay distinct, as in GPML.
    max_len caps total edges and is required when restrictor is None.
    """
    if restrictor is None and max_len is None:
        raise ValueError("unrestricted matching needs max_len")
    cap = max_len if max_len is not None else len(graph.edges) if restrictor == "TRAIL" else len(graph.nodes)
    out = []

    def walk(seg_i, k, nodes, edges, cuts):
        if seg_i == len(segments):
            if _ok_restrictor(nodes, edges, restrictor):
                out.append((_path(nodes, edges), tuple(cuts)))
            return
        seg = segments[seg_i]
        cur = graph.nodes[nodes[-1]]
        if k >= seg.lo and seg.node_pred(cur):
            walk(seg_i + 1, 0, nodes, edges, cuts + [len(nodes) - 1])
        if (seg.hi is not None and k >= seg.hi) or len(edges) >= cap:
            return
        for e in graph.out[cur.id]:
            if not seg.edge_pred(e):
                continue
            n2, e2 = nodes + [e.dst], edges + [e.id]
            if _prefix_ok(n2, e2, restrictor):
                walk(seg_i, k + 1, n2, e2, cuts)

    for n in graph.nodes.values():
        if start_pred(n):
            walk(0, 0, [n.id], [], [])
    return out


def _path(nodes, edges):
    seq = [nodes[0]]
    for e, n in zip(edges, nodes[1:]):
        seq += [e, n]
    return tuple(seq)


def length(path):
    return (len(path) - 1) // 2


def dedup(bindings):
    return sorted(set(bindings))


def select(bindings, selector):
    """Apply a selector after deduplication; partitions are by (first node, last node)."""
    parts = {}
    for b in bindings:
        parts.setdefault((b[0][0], b[0][-1]), []).append(b)
    out = []
    for key in sorted(parts):
        group = sorted(parts[key], key=lambda b: (length(b[0]), b))
        best = length(group[0][0])
        if selector == "ALL SHORTEST":
            out += [b for b in group if length(b[0]) == best]
        elif selector == "ANY SHORTEST":
            out.append(group[0])
        else:
            raise ValueError(selector)
    return out


def shortest_cap(graph, segments):
    """A shortest walk through k segments never needs more than k*(|V|-1) + sum(lo) edges."""
    return sum(len(graph.nodes) - 1 + s.lo for s in segments)
