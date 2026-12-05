"""Each worked example of arXiv 2112.06217 Sections 5.1, 5.2 and 6, evaluated on Figure 1."""
from . import Segment, dedup, length, match, select, shortest_cap
from .figure1 import graph


def owner(name):
    return lambda n: n.props.get("owner") == name


def transfer(e):
    return "Transfer" in e.labels


def any_edge(e):
    return True


def account(n):
    return "Account" in n.labels


def nodes_of(path):
    return path[0::2]


def evaluate():
    g = graph()
    r = {}

    star = [Segment(transfer, owner("Aretha"), lo=0)]
    r["5.1 unrestricted Dave->*Aretha, walks up to 20 edges"] = len(dedup(match(g, owner("Dave"), star, max_len=20)))
    trail = dedup(match(g, owner("Dave"), star, restrictor="TRAIL"))
    r["5.1 TRAIL Dave->*Aretha"] = len(trail)
    r["5.1 TRAIL Dave->*Aretha paths"] = [b[0] for b in trail]
    r["5.1 ACYCLIC Dave->*Aretha"] = len(dedup(match(g, owner("Dave"), star, restrictor="ACYCLIC")))
    walks = dedup(match(g, owner("Dave"), star, max_len=shortest_cap(g, star)))
    r["5.1 ANY SHORTEST Dave->*Aretha"] = [b[0] for b in select(walks, "ANY SHORTEST")]

    two = [Segment(transfer, owner("Aretha"), lo=0), Segment(transfer, owner("Mike"), lo=0)]
    t2 = dedup(match(g, owner("Dave"), two, restrictor="TRAIL"))
    sel = select(t2, "ALL SHORTEST")
    r["5.1 ALL SHORTEST TRAIL Dave->*Aretha->*Mike"] = len(sel)
    r["5.1 ALL SHORTEST TRAIL Dave->*Aretha->*Mike lengths"] = sorted(length(b[0]) for b in sel)
    r["5.1 ALL SHORTEST TRAIL Dave->*Aretha->*Mike paths"] = [b[0] for b in sel]
    w2 = select(dedup(match(g, owner("Dave"), two, max_len=shortest_cap(g, two))), "ALL SHORTEST")
    r["5.1 ALL SHORTEST walks Dave->*Aretha->*Mike, then keep trails"] = sum(
        1 for b in w2 if len(set(b[0][1::2])) == len(b[0][1::2]))

    nat = [Segment(any_edge, lambda n: account(n) and owner("Mike")(n), 1, 10),
           Segment(any_edge, lambda n: account(n) and owner("Scott")(n), 1, 10)]
    start = lambda n: account(n) and owner("Charles")(n)
    nw = dedup(match(g, start, nat, max_len=20))
    r["5.1 closing example read with p=Charles (a5): ALL SHORTEST"] = [b[0] for b in select(nw, "ALL SHORTEST")]
    r["5.1 closing example read with p=Charles (a5): TRAIL"] = len(dedup(match(g, start, nat, restrictor="TRAIL")))
    r["5.1 closing example as printed, p=Natalia"] = len(dedup(match(g, owner("Natalia"), nat, max_len=20)))

    blocked = lambda n: account(n) and n.props.get("isBlocked") == "yes"
    pre = [Segment(any_edge, blocked), Segment(any_edge, lambda n: account(n) and owner("Charles")(n))]
    sp = lambda n: account(n) and owner("Scott")(n)
    pre_sel = select(dedup(match(g, sp, pre, max_len=shortest_cap(g, pre))), "ALL SHORTEST")
    r["5.2 prefilter ALL SHORTEST Scott->+blocked->+Charles"] = [b[0] for b in pre_sel]
    post = [Segment(any_edge, account), Segment(any_edge, lambda n: account(n) and owner("Charles")(n))]
    post_sel = select(dedup(match(g, sp, post, max_len=shortest_cap(g, post))), "ALL SHORTEST")
    r["5.2 postfilter selector output"] = [b[0] for b in post_sel]
    r["5.2 postfilter after WHERE q.isBlocked='yes'"] = sum(
        1 for b in post_sel if g.nodes[nodes_of(b[0])[b[1][0]]].props["isBlocked"] == "yes")

    big = lambda e: transfer(e) and e.props["amount"] > 5
    loop = Segment(big, owner("Jay"))
    branches = {"City": lambda n: "City" in n.labels, "Country": lambda n: "Country" in n.labels}
    located = lambda e: "isLocatedIn" in e.labels

    def running(restrictor):
        annotated = []
        for tag, pred in branches.items():
            for b in match(g, owner("Jay"), [loop, Segment(located, pred, 1, 1)], restrictor=restrictor,
                           max_len=None if restrictor else shortest_cap(g, [loop]) + 1):
                annotated.append((tag, b))
        return annotated

    ann = running("TRAIL")
    r["6 TRAIL transfer counts n with matches"] = sorted({length(b[0]) - 1 for _, b in ann})
    r["6 TRAIL annotated path bindings"] = len(ann)
    r["6 TRAIL reduced after dedup"] = len(dedup([b for _, b in ann]))
    r["6 TRAIL multiset alternation"] = len([b for _, b in ann])
    r["6 ACYCLIC annotated path bindings"] = len(running("ACYCLIC"))
    shortest = select(dedup([b for _, b in running(None)]), "ALL SHORTEST")
    r["6 ALL SHORTEST reduced"] = [b[0] for b in shortest]
    return r


if __name__ == "__main__":
    import json
    print(json.dumps(evaluate(), indent=1))
