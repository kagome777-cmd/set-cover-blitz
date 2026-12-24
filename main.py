# Exact Set Cover — minimum subsets, least CPU.
# Reads a batch from stdin, writes one optimal count per line to stdout.
# Line 1: T. Each case: 'U M', then M lines 'k e1 e2 ...'.
# Answer is the minimum number of subsets covering {0..U-1}, or -1.
# Python 3, standard library only (import sys). No network, deterministic.

import sys


def _prep(masks, rem):
    # Restrict to rem, drop empties/dupes, drop dominated sets (subset of
    # another set). Largest first so domination checks are cheap.
    seen = set()
    uniq = []
    for m in masks:
        m &= rem
        if m and m not in seen:
            seen.add(m)
            uniq.append(m)
    uniq.sort(key=int.bit_count, reverse=True)
    kept = []
    for m in uniq:
        sub = False
        for k in kept:
            if m | k == k:
                sub = True
                break
        if not sub:
            kept.append(m)
    return kept


def _greedy(rem, masks, extra=False):
    # Greedy upper bounds from several deterministic seeds: max gain with
    # different tie-breaks. The best one prunes the search harder, and a
    # tight UB is worth far more than the greedy runs cost.
    sizes = [m.bit_count() for m in masks]
    best = 1 << 30
    for seed in range(12 if extra else 2):
        r = rem
        c = 0
        while r:
            bi = -1
            bg = 0
            bk = -1
            for i, m in enumerate(masks):
                g = (m & r).bit_count()
                if seed == 0:
                    k = sizes[i]
                elif seed == 1:
                    k = -sizes[i]
                else:
                    k = (i * 2654435761 + seed * 40503) & 0xFFFF
                if g > bg or (g == bg and k > bk):
                    bi, bg, bk = i, g, k
            if bg == 0:
                c = 1 << 30
                break
            r &= ~masks[bi]
            c += 1
            if c >= best:
                break
        if c < best:
            best = c
    return best


def _solve_component(masks, rem):
    # masks restricted to rem, already reduced; single connected component.
    # Returns the minimum number of sets covering rem.
    u = rem.bit_count()
    if u == 0:
        return 0
    if len(masks) == 1:
        return 1

    # element -> covering set indices (static for this component)
    n = rem.bit_length()
    cov = [[] for _ in range(n)]
    for i, m in enumerate(masks):
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            mm ^= lsb
            cov[e].append(i)
    # blockmask[e] = e plus every element sharing a set with e: picking e
    # for the packing bound blocks all of these in a single OR.
    blockmask = [0] * n
    for e in range(n):
        b = 1 << e
        for i in cov[e]:
            b |= masks[i]
        blockmask[e] = b

    _mc = 0
    for _m in masks:
        _g = _m.bit_count()
        if _g > _mc:
            _mc = _g
    _lb0 = -(-rem.bit_count() // _mc) if _mc else 1 << 30
    ub = _greedy(rem, masks, extra=False)
    if ub - _lb0 >= 2:
        ub = _greedy(rem, masks, extra=True)

    # Packing lower bound: elements pairwise sharing no set each need a
    # distinct covering set. Greedy rarest-first blocking.
    def packing(r):
        blocked = 0
        n = 0
        rest = r
        while rest:
            be = -1
            bd = 1 << 30
            m = rest
            while m:
                lsb = m & -m
                e = lsb.bit_length() - 1
                m ^= lsb
                d = len(cov[e])
                if d < bd:
                    bd = d
                    be = e
            n += 1
            blocked |= blockmask[be]
            rest = r & ~blocked
        return n

    def ceil_bound(r):
        mc = 0
        for m in masks:
            if m.bit_count() <= mc:
                break
            g = (m & r).bit_count()
            if g > mc:
                mc = g
        if mc == 0:
            return 1 << 30
        return -(-r.bit_count() // mc)

    def lower_bound(r):
        lb = ceil_bound(r)
        pk = packing(r)
        if pk > lb:
            lb = pk
        return lb

    if lower_bound(rem) >= ub:
        return ub

    best = ub
    seen = {}

    def dfs(r, used):
        nonlocal best
        # Unit propagation: an element covered by exactly one set forces it.
        while True:
            if r == 0:
                if used < best:
                    best = used
                return
            if used + 1 >= best:
                return
            # Cheap bound first; the packing bound only runs when the
            # ceil bound does not already prune this node.
            if used + ceil_bound(r) >= best:
                return
            if used + packing(r) >= best:
                return
            v = seen.get(r)
            if v is not None and v <= used:
                return
            seen[r] = used
            # Rarest uncovered element (MRV) and its covering sets.
            be = -1
            bl = None
            m = r
            while m:
                lsb = m & -m
                e = lsb.bit_length() - 1
                m ^= lsb
                lst = cov[e]
                if bl is None or len(lst) < len(bl):
                    be = e
                    bl = lst
                    if len(lst) == 1:
                        break
            if len(bl) == 1:
                used += 1
                r &= ~masks[bl[0]]
                continue
            break
        # Candidate sets covering be, largest new coverage first, with
        # dominated candidates (subset of another candidate on r) dropped.
        cands = []
        for i in bl:
            mm = masks[i] & r
            cands.append(mm)
        cands.sort(key=int.bit_count, reverse=True)
        filt = []
        for mm in cands:
            dom = False
            for fm in filt:
                if mm | fm == fm:
                    dom = True
                    break
            if not dom:
                filt.append(mm)
        for mm in filt:
            dfs(r & ~mm, used + 1)
            if used + 1 >= best:
                return

    dfs(rem, 0)
    return best


def _solve_case(masks, U):
    full = (1 << U) - 1
    masks = _prep(masks, full)
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    # Forced sets: an element covered by exactly one set must take it.
    forced = 0
    rem = full
    while True:
        if rem == 0:
            return forced
        cov = {}
        for i, m in enumerate(masks):
            mm = m
            while mm:
                lsb = mm & -mm
                e = lsb.bit_length() - 1
                mm ^= lsb
                if e in cov:
                    cov[e].append(i)
                else:
                    cov[e] = [i]
        ess = -1
        r = rem
        while r:
            lsb = r & -r
            e = lsb.bit_length() - 1
            r ^= lsb
            lst = cov.get(e)
            if not lst:
                return -1
            if len(lst) == 1:
                ess = lst[0]
                break
        if ess < 0:
            break
        forced += 1
        rem &= ~masks[ess]
        masks = _prep([m for i, m in enumerate(masks) if i != ess], rem)
    # Split into disconnected components (elements linked if they share a
    # set); each component is solved independently and the counts add up.
    parent = list(range(U))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for m in masks:
        first = -1
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            mm ^= lsb
            if first < 0:
                first = e
            else:
                ra, rb = find(first), find(e)
                if ra != rb:
                    parent[ra] = rb
    groups = {}
    r = rem
    while r:
        lsb = r & -r
        e = lsb.bit_length() - 1
        r ^= lsb
        g = find(e)
        if g in groups:
            groups[g] |= lsb
        else:
            groups[g] = lsb
    total = forced
    for gmask in groups.values():
        sub = _prep([m & gmask for m in masks if m & gmask], gmask)
        total += _solve_component(sub, gmask)
    return total


def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it)
            M = next(it)
        except StopIteration:
            break
        masks = []
        for _ in range(M):
            try:
                k = next(it)
            except StopIteration:
                break
            m = 0
            for _ in range(k):
                try:
                    m |= 1 << next(it)
                except StopIteration:
                    break
            masks.append(m)
        out.append(str(_solve_case(masks, U)))
    sys.stdout.write("\n".join(out))
    if out:
        sys.stdout.write("\n")


main()
