"""'Which elections could have produced this sample?' (dTitle) and the real-row
claim under 'Spot the real shuffle' (sTitle).

dTitle: "In simulations of the 600-400 box, the two-sided test needed about a
third more ballots, on average, before it first ruled out the tie."
Box of 1,000 with 600 for Alice, ballots drawn one at a time without
replacement. After n draws with a for Alice, the tie (500-500) is ruled out by
the one-sided test when P(at least a | tie) < 1/20, and by the two-sided test
when that chance is < 1/40 (the figure's ONE and TWO lines)."""
import random
from math import lgamma, exp
from _lib import expect, expect_on_page, page_source, done

N, TIE, REP, TRIALS = 1000, 500, 600, 4000
ONE, TWO = 1 / 20, 1 / 40
src = page_source('sampling.html')
expect('ONE = 1 / 20, TWO = 1 / 40' in src, 'figure lines are 1 in 20 and 1 in 40')
expect(f'REP = {REP}' in src and f'TIE = {TIE}' in src, 'figure reports 600 for Alice and tests the 500 tie')


def lc(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def need(line):
    """need[n] = smallest Alice count after n draws that rules out the tie."""
    out = [None]
    for n in range(1, N + 1):
        # upper tail of the tie, summed from the top down
        tail, a = 0.0, n + 1
        while a > 0:
            k = a - 1
            if n - k > N - TIE or k > TIE:
                a -= 1
                continue
            p = exp(lc(TIE, k) + lc(N - TIE, n - k) - lc(N, n))
            if tail + p >= line:
                break
            tail += p
            a -= 1
        out.append(a if a <= n else n + 1)
    return out


need1, need2 = need(ONE), need(TWO)
rng = random.Random(20261129)
box = [1] * REP + [0] * (N - REP)
first1, first2 = [], []
for _ in range(TRIALS):
    rng.shuffle(box)
    a, f1, f2 = 0, None, None
    for n in range(1, N + 1):
        a += box[n - 1]
        if f1 is None and a >= need1[n]:
            f1 = n
        if a >= need2[n]:
            f2 = n
            break
    first1.append(f1)
    first2.append(f2)
m1, m2 = sum(first1) / TRIALS, sum(first2) / TRIALS
ratio = m2 / m1
print(f'600-400 box, {TRIALS} trials: one-sided first rules out the tie at {m1:.1f} ballots, '
      f'two-sided at {m2:.1f}; ratio {ratio:.3f}')
expect(all(x is not None for x in first1), 'the one-sided test always rules out the tie by 1,000 ballots')
# "about a third more": 1.33 within a stated tolerance of +-0.07
expect(1.26 <= ratio <= 1.40, f'"about a third more ballots" (simulated {ratio - 1:.3f} more)')
expect_on_page('sampling.html', 'the two-sided test needed about a third more ballots, on average')

# "The real row ... usually has the longest streak" (sTitle). The page's made-up
# rows never run more than 3 in a row; a real row of 20 fair flips has a run of
# 4 or more with this chance (exact, by counting runs).
LEN = 20
no_run = [0] * (LEN + 1)  # sequences of length n with no run of 4, by DP on current run length
state = {1: 2}
for _ in range(LEN - 1):
    nxt = {}
    for r, c in state.items():
        nxt[1] = nxt.get(1, 0) + c           # switch
        if r < 3:
            nxt[r + 1] = nxt.get(r + 1, 0) + c  # extend, keeping runs at most 3
    state = nxt
p_long = 1 - sum(state.values()) / 2 ** LEN
print(f'P(real row of 20 has a streak of 4 or more) = {p_long:.3f}')
expect(p_long > 0.5, '"usually has the longest streak": the real row beats the made-up cap of 3 most of the time')
expect_on_page('sampling.html', 'it usually has the longest streak')
done()
