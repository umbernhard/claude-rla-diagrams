"""'Which elections could have produced this sample?' (dTitle) and the prose
after it: the 1-in-20 claims, the 95% confidence interval and lower bound.

The page says: both tests are wrong at most 1 time in 20 (for one look at a
sample of a size chosen in advance); 1 - 1/20 = 95%; the range the two-sided
test leaves is a 95% confidence interval; the one-sided test leaves a first
election it doesn't rule out (lower bound), every election below it being
ruled out; the two-sided p-value is double the curve.

Box of N = 1,000 ballots with A for Alice; a sample of n ballots drawn without
replacement has x for Alice (hypergeometric). As in the figure:
  up[A](x)   = P(at least x for Alice | box has A)
  down[A](x) = P(at most x for Alice | box has A)
  curve      = min(up, down)
  one-sided rules out A when up < 1/20
  two-sided rules out A when curve < 1/40 (the curve is the nearer tail)."""
from math import lgamma, exp
from _lib import expect, expect_on_page, page_source, done

N = 1000
ONE, TWO = 1 / 20, 1 / 40
EPS = 1e-12
src = page_source('sampling.html')
expect('ONE = 1 / 20, TWO = 1 / 40' in src, 'figure lines are 1 in 20 and 1 in 40')
expect('tail[A] = Math.min(up[A], down[A])' in src, 'figure plots the nearer-direction tail, min(up, down)')
expect(abs((1 - 1 / 20) - 0.95) < 1e-12, '1 - 1/20 = 95%')
# the two-sided p-value is double the curve: 2 * curve < 1/20 is the same test as curve < 1/40
expect(2 * TWO == ONE, 'doubling the curve against 1 in 20 is the 1-in-40 line')


def lc(n, k):
    return lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)


def pmf(A, n, x):
    if x < 0 or x > n or x > A or n - x > N - A:
        return 0.0
    return exp(lc(A, x) + lc(N - A, n - x) - lc(N, n))


for n in (10, 50, 100, 300):
    one_miss = [0.0] * (N + 1)   # P(one-sided rules out the true A), for each true A
    two_miss = [0.0] * (N + 1)
    prev_up = prev_down = None
    mono = True
    rows_up, rows_down = [], []
    for A in range(N + 1):
        p = [pmf(A, n, x) for x in range(n + 1)]
        up, down, run = [0.0] * (n + 1), [0.0] * (n + 1), 0.0
        for x in range(n, -1, -1):
            run += p[x]
            up[x] = min(1.0, run)
        run = 0.0
        for x in range(n + 1):
            run += p[x]
            down[x] = min(1.0, run)
        for x in range(n + 1):
            if p[x] == 0:
                continue
            if up[x] < ONE - EPS:
                one_miss[A] += p[x]
            if min(up[x], down[x]) < TWO - EPS:
                two_miss[A] += p[x]
        if prev_up is not None:
            for x in range(n + 1):
                # tolerance 1e-9: summing hundreds of tiny terms leaves ~1e-12 of rounding error
                if up[x] < prev_up[x] - 1e-9 or down[x] > prev_down[x] + 1e-9:
                    mono = False
        prev_up, prev_down = up, down
    worst1, worst2 = max(one_miss), max(two_miss)
    print(f'n = {n}: worst chance of ruling out the true election: one-sided {worst1:.4f}, two-sided {worst2:.4f}')
    expect(worst1 <= ONE + EPS, f'n={n}: one-sided test is wrong at most 1 time in 20 (exact)')
    expect(worst2 <= ONE + EPS, f'n={n}: two-sided test is wrong at most 1 time in 20 (exact)')
    # up never falls and down never rises as the box holds more for Alice, for every
    # sample: so the elections ruled out on the low side are a block starting at 0,
    # those ruled out on the high side a block ending at 1,000, and the rest, the
    # confidence interval, is one unbroken range
    expect(mono, f'n={n}: ruled-out elections form a low block and a high block; the rest is one range')

expect_on_page('sampling.html', '1 − 1/20 = 95%')
expect_on_page('sampling.html', 'a sample of a size chosen in advance')
expect_on_page('sampling.html', "The two-sided test's p-value is double the curve")
expect_on_page('sampling.html', 'the elections that aren\'t in the darker shading, the ones the two-sided test did not rule out')
expect_on_page('sampling.html', 'as long as we look once, at a sample size chosen in advance')
expect_on_page('sampling.html', 'looking once at a single, pre-chosen sample size')
done()
