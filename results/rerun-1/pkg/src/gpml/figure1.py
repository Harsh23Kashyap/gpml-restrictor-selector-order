"""The property graph of Figure 1, arXiv 2112.06217v1 (CC BY 4.0), directed edges only.

Transfer endpoints come from the `\\path` statements in pg.tex; transfer ids t4 to t8 are matched to those
edges by the position of their property boxes and agree with every path written out in Sections 5 and 6.
Undirected hasPhone and signInWithIP edges are left out: no `->` pattern can traverse them.
"""
from . import Edge, Graph, Node

OWNERS = {"a1": "Scott", "a2": "Aretha", "a3": "Mike", "a4": "Jay", "a5": "Charles", "a6": "Dave"}
TRANSFERS = [
    ("t1", "a1", "a3", 8), ("t2", "a3", "a2", 10), ("t3", "a2", "a4", 10), ("t4", "a4", "a6", 10),
    ("t5", "a6", "a3", 10), ("t6", "a6", "a5", 4), ("t7", "a3", "a5", 6), ("t8", "a5", "a1", 9),
]
LOCATED = [("li1", "a1", "c1"), ("li2", "a2", "c2"), ("li3", "a3", "c1"),
           ("li4", "a4", "c2"), ("li5", "a5", "c1"), ("li6", "a6", "c2")]


def graph():
    nodes = [Node(a, frozenset({"Account"}), {"owner": o, "isBlocked": "yes" if a == "a4" else "no"})
             for a, o in OWNERS.items()]
    nodes += [Node("c1", frozenset({"Country"}), {"name": "Zembla"}),
              Node("c2", frozenset({"City", "Country"}), {"name": "Ankh-Morpork"})]
    edges = [Edge(t, s, d, frozenset({"Transfer"}), {"amount": m}) for t, s, d, m in TRANSFERS]
    edges += [Edge(i, s, d, frozenset({"isLocatedIn"})) for i, s, d in LOCATED]
    return Graph(nodes, edges)
