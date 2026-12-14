import os
from _json import make_scanner


class _Ctx:
    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    object_pairs_hook = None
    memo = {}


_scan = make_scanner(_Ctx())
_TR = {32: 44, 10: 44}


def solve(data):
    nl = data.find(b"\n")
    head = data[:nl].split()
    n = int(head[0])
    m = int(head[1])
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    if b"\r" in data:
        # Tolerate CRLF line endings: a stray \r would otherwise sit
        # between two commas and break the JSON scan below.
        data = data.replace(b"\r", b"")
    if data[-1:] != b"\n":
        data += b"\n"
    # The input is plain decimal integers separated by single spaces and
    # newlines. Turning both separators into commas makes it a JSON array,
    # which the C scanner parses far faster than split()+int(). The final
    # newline becomes a trailing comma, so a dummy 0 closes the array; it
    # lands past the last edge triple and is never read as an edge.
    nums = _scan("[" + data.decode().translate(_TR) + "0]", 0)[0]
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    del nums, data
    parent = [-1] * n
    total = 0
    taken = 0
    need = n - 1
    if m > 12 * n:
        # Dense graph: the tree is found among the lightest few edges, so
        # heapifying (linear) and popping only until the tree is complete
        # beats sorting every edge.
        from _heapq import heapify, heappop

        edges = list(zip(ws, us, vs))
        del us, vs, ws
        heapify(edges)
        while edges:
            w, u, v = heappop(edges)
            p = parent[u]
            if p < 0:
                ru = u
            elif parent[p] < 0:
                ru = p
            else:
                ru = p
                while parent[ru] >= 0:
                    q = parent[ru]
                    gq = parent[q]
                    if gq >= 0:
                        parent[ru] = gq
                    ru = q
                parent[u] = ru
            p = parent[v]
            if p < 0:
                rv = v
            elif parent[p] < 0:
                rv = p
            else:
                rv = p
                while parent[rv] >= 0:
                    q = parent[rv]
                    gq = parent[q]
                    if gq >= 0:
                        parent[rv] = gq
                    rv = q
                parent[v] = rv
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += w
                taken += 1
                if taken == need:
                    break
    else:
        # Kruskal: sort edge indices by weight (the key function is a C
        # list lookup, so the sort never builds edge tuples), then scan
        # with union-find. parent[root] holds the negated component size;
        # other entries hold the parent vertex. Finds use a fast path for
        # roots and their children, path halving beyond that.
        order = sorted(range(m), key=ws.__getitem__)
        for i in order:
            u = us[i]
            v = vs[i]
            p = parent[u]
            if p < 0:
                ru = u
            elif parent[p] < 0:
                ru = p
            else:
                ru = p
                while parent[ru] >= 0:
                    q = parent[ru]
                    gq = parent[q]
                    if gq >= 0:
                        parent[ru] = gq
                    ru = q
                parent[u] = ru
            p = parent[v]
            if p < 0:
                rv = v
            elif parent[p] < 0:
                rv = p
            else:
                rv = p
                while parent[rv] >= 0:
                    q = parent[rv]
                    gq = parent[q]
                    if gq >= 0:
                        parent[rv] = gq
                    rv = q
                parent[v] = rv
            if ru != rv:
                if parent[ru] > parent[rv]:
                    ru, rv = rv, ru
                parent[ru] += parent[rv]
                parent[rv] = ru
                total += ws[i]
                taken += 1
                if taken == need:
                    break
    return total if taken == need else -1


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name.rsplit(".", 1)[0] + ".out" if "." in name else name + ".out"
    try:
        out = open(os.path.join(out_dir, out_name), "w")
    except OSError:
        os.makedirs(out_dir, exist_ok=True)
        out = open(os.path.join(out_dir, out_name), "w")
    with out:
        out.write(str(answer) + "\n")


main()
