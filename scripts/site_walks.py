"""Write the shortest-walk side of the Section 5.1 order example for the site (results/logs/site-walks.json)."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PKG, "src"))

from gpml import Segment, dedup, length, match, select, shortest_cap  # noqa: E402
from gpml.claims import owner, transfer  # noqa: E402
from gpml.figure1 import graph  # noqa: E402

g = graph()
two = [Segment(transfer, owner("Aretha"), lo=0), Segment(transfer, owner("Mike"), lo=0)]
walks = select(dedup(match(g, owner("Dave"), two, max_len=shortest_cap(g, two))), "ALL SHORTEST")
out = {"query": "ALL SHORTEST walks Dave ->* Aretha ->* Mike (no restrictor)",
       "walks": [{"path": b[0], "edges": length(b[0]), "is_trail": len(set(b[0][1::2])) == len(b[0][1::2])} for b in walks]}
with open(os.path.join(PKG, "results", "logs", "site-walks.json"), "w") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out))
