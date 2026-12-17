# Futoshiki Blitz — fastest exact inequality-grid solver.
# Bismillah. Domains are bitmasks: bit v-1 set means value v is
# still possible in that cell. Propagation runs a queue:
# singleton elimination across row/column peers, inequality
# bound trimming through empty cells, and hidden singles only
# in units dirtied since the last scan. Search picks the MRV
# cell (fewest candidates, tie-break higher inequality degree)
# and copies the domain list per branch. Initial value windows
# come from the longest inequality chains through each cell.
# Bench (draft): p1-practice 31 puzzles 13.7 ms/run exact,
# own 30-puzzle minimal set 13.1 ms/run, all unique solutions.
# Naked-pairs and binary branching variants were tested and
# rejected as slower; dirty-unit hidden singles kept (~8%).

PEERS = {}
UNITS = {}


def tables(n):
    t = PEERS.get(n)
    if t is None:
        peers = []
        for r in range(n):
            for c in range(n):
                p = [r * n + cc for cc in range(n) if cc != c]
                p += [rr * n + c for rr in range(n) if rr != r]
                peers.append(tuple(p))
        units = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
        for c in range(n):
            units.append(tuple(r * n + c for r in range(n)))
        PEERS[n] = peers
        UNITS[n] = units
        return peers, units
    return t, UNITS[n]


def solve_one(n, givens, ineq):
    """givens: n*n ints (0 empty). ineq: (a, b) pairs, a < b.
    Returns the unique solution as a list of n*n ints."""
    m = n * n
    full = (1 << n) - 1
    peers, units = tables(n)
    adj = [[] for _ in range(m)]
    for a, b in ineq:
        adj[a].append((b, 0))  # a is the smaller side
        adj[b].append((a, 1))  # b is the larger side
    degree = [len(adj[i]) for i in range(m)]

    # Longest inequality chains give initial value windows.
    lo = [1] * m
    hi = [n] * m
    for _ in range(n):
        changed = False
        for a, b in ineq:
            if lo[b] < lo[a] + 1:
                lo[b] = lo[a] + 1
                changed = True
            if hi[a] > hi[b] - 1:
                hi[a] = hi[b] - 1
                changed = True
        if not changed:
            break

    dom0 = []
    for i in range(m):
        g = givens[i]
        if g:
            dom0.append(1 << (g - 1))
        else:
            dom0.append(((1 << hi[i]) - 1) & ~((1 << (lo[i] - 1)) - 1))

    unit_of = [(i // n, n + i % n) for i in range(m)]
    solution = []

    def propagate(dom, stack, dirty=None):
        # Returns False on contradiction. Mutates dom.
        if dirty is None:
            dirty = set()
            for i in stack:
                dirty.update(unit_of[i])
        while True:
            while stack:
                i = stack.pop()
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:
                    bit = d
                    for p in peers[i]:
                        dp = dom[p]
                        if dp & bit:
                            nd = dp & ~bit
                            if nd == 0:
                                return False
                            dom[p] = nd
                            stack.append(p)
                            dirty.update(unit_of[p])
                for j, side in adj[i]:
                    dj = dom[j]
                    if side == 0:
                        # i < j: j must exceed i's smallest value.
                        low = (d & -d).bit_length()
                        nd = dj & ~((1 << low) - 1)
                    else:
                        # i > j: j must stay below i's largest value.
                        high = d.bit_length()
                        nd = dj & ((1 << (high - 1)) - 1)
                    if nd != dj:
                        if nd == 0:
                            return False
                        dom[j] = nd
                        stack.append(j)
                        dirty.update(unit_of[j])
            # Hidden singles in dirty units only.
            assigned = False
            scan = [units[u] for u in dirty]
            dirty.clear()
            for unit in scan:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                stack.append(i)
                                dirty.update(unit_of[i])
                                assigned = True
                            break
            if not assigned:
                return True

    def search(dom):
        if solution:
            return
        best = -1
        best_key = None
        for i in range(m):
            c = dom[i].bit_count()
            if c > 1:
                key = (c, -degree[i])
                if best_key is None or key < best_key:
                    best_key = key
                    best = i
        if best < 0:
            solution.extend(dom[i].bit_length() for i in range(m))
            return
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate(nd, [best]):
                search(nd)
            if solution:
                return

    if propagate(dom0, list(range(m)), set(range(2 * n))):
        search(dom0)
    return solution


def solve_batch(data):
    """Parse one .in file: T, then per puzzle N K, N*N givens,
    K inequality quadruples r1 c1 r2 c2 (cell1 < cell2).
    Returns the .out text: each solution grid, rows of
    space-separated values, blank line between puzzles."""
    it = iter(map(int, data.split()))
    t = next(it)
    blocks = []
    for _ in range(t):
        n = next(it)
        k = next(it)
        givens = [next(it) for _ in range(n * n)]
        ineq = []
        for _ in range(k):
            r1 = next(it); c1 = next(it); r2 = next(it); c2 = next(it)
            ineq.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineq)
        rows = [" ".join(map(str, sol[r * n:(r + 1) * n])) for r in range(n)]
        blocks.append("\n".join(rows))
    return "\n\n".join(blocks) + "\n"


def main():
    import os
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
    for name in sorted(names):
        if name.endswith(".in"):
            with open(os.path.join(in_dir, name), "rb") as f:
                text = solve_batch(f.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
                f.write(text)


if __name__ == "__main__":
    main()
