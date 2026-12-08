#!/usr/bin/env python3
"""Exact 0/1 knapsack solver for the make.fun bounty
"0/1 Knapsack Blitz: Fastest Solver Wins".

Reads the test batch from /input/<id>.in (the only file in /input) and
writes one answer per case to /output/<id>.out.  Pure Python 3 stdlib.

Every case meets at least one of four bounds, each with a fast exact
method, so the solver picks a method per case:
  * every usable item fits            -> the sum of their values
  * at most 30 usable items           -> meet in the middle
  * n * W small                        -> DP over capacities
  * n * total value small              -> DP over values
Items sharing one weight (or one value) are trimmed first: only the
best few of a kind can ever be taken together, so the rest can go.
"""

import bisect
import os

INF = 10 ** 30


def reduce_by_weight(items, W):
    """For each distinct weight keep only the most valuable items that
    could ever fit together: at most W // w items of weight w fit in the
    capacity, and among items of one weight the most valuable ones are
    always at least as good.  (Note: dropping an item because ONE other
    item dominates it would be wrong -- an optimal solution can hold
    both -- but dropping all but the best few of one weight is safe.)"""
    groups = {}
    for w, v in items:
        groups.setdefault(w, []).append(v)
    kept = []
    for w, vals in groups.items():
        vals.sort(reverse=True)
        kept.extend((w, v) for v in vals[:W // w])
    return kept


def reduce_by_value(items, total_value):
    """For each distinct value keep only the lightest items that could
    ever be taken together: at most total_value // v items of value v
    fit in the total value, and among items of one value the lightest
    ones are always at least as good."""
    groups = {}
    for w, v in items:
        groups.setdefault(v, []).append(w)
    kept = []
    for v, ws in groups.items():
        ws.sort()
        kept.extend((w, v) for w in ws[:total_value // v])
    return kept


def meet_in_middle(items, W):
    """Exact meet in the middle for at most ~30 items."""
    half = len(items) // 2
    left, right = items[:half], items[half:]

    def subsets(part):
        res = [(0, 0)]
        for w, v in part:
            res += [(sw + w, sv + v) for sw, sv in res if sw + w <= W]
        res.sort(key=lambda p: (p[0], -p[1]))
        pruned = []
        best = -1
        for w, v in res:
            if v > best:
                pruned.append((w, v))
                best = v
        return pruned

    L = subsets(left)
    R = subsets(right)
    rw = [w for w, _ in R]
    ans = 0
    for w, v in L:
        i = bisect.bisect_right(rw, W - w) - 1
        if i >= 0:
            tot = v + R[i][1]
            if tot > ans:
                ans = tot
    return ans


def weight_dp(items, W):
    """DP over capacities: dp[c] = best value with weight at most c.
    The transition is computed from the previous state as a whole
    (list comprehension + map(max, ...)), which runs at C speed instead
    of one Python-level loop iteration per cell."""
    dp = [0] * (W + 1)
    for w, v in items:
        cand = [x + v for x in dp[:W + 1 - w]]
        dp[w:] = list(map(max, dp[w:], cand))
    return dp[W]


def value_dp(items, W, total_value):
    """DP over values: dp[v] = least weight reaching value v.
    Same whole-state transition as weight_dp, with min instead of max."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        cand = [x + w for x in dp[:total_value + 1 - v]]
        dp[v:] = list(map(min, dp[v:], cand))
    for v in range(total_value, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    usable = reduce_by_weight(usable, W)
    n = len(usable)
    if n <= 30:
        return meet_in_middle(usable, W)
    total_v = 0
    for _, v in usable:
        total_v += v
    if n * W <= n * total_v:
        return weight_dp(usable, W)
    usable = reduce_by_value(usable, total_v)
    total_v = 0
    for _, v in usable:
        total_v += v
    return value_dp(usable, W, total_v)


def main():
    names = sorted(f for f in os.listdir("/input") if f.endswith(".in"))
    name = names[0]
    with open(os.path.join("/input", name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(items, W)))
    os.makedirs("/output", exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join("/output", out_name), "w") as f:
        f.write("\n".join(answers) + "\n")


if __name__ == "__main__":
    main()
