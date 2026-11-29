"""'Why ruled-out elections come back' (sampling page): if the box really is a
500-500 tie and an auditor checks after each of the first 300 ballots, how
often is the tie ruled out at least once by the one-sided test at 1 in 20?
The page says about 1 time in 4."""
import random
from math import comb
from _lib import expect, expect_on_page, done

N, A, LOOKS, ALPHA, TRIALS = 1000, 500, 300, 1 / 20, 20000


def upper_tail(n, a):
    """P(at least a votes for Alice in n draws without replacement from the tie)."""
    return sum(comb(A, k) * comb(N - A, n - k) for k in range(a, n + 1)) / comb(N, n)


# smallest Alice count that rules out the tie after n draws
need = []
for n in range(1, LOOKS + 1):
    a = n // 2
    while a <= n and upper_tail(n, a) >= ALPHA:
        a += 1
    need.append(a)

rng = random.Random(20261129)
box = [1] * A + [0] * (N - A)
hits = 0
for _ in range(TRIALS):
    rng.shuffle(box)
    alice = 0
    for n in range(LOOKS):
        alice += box[n]
        if alice >= need[n]:
            hits += 1
            break
rate = hits / TRIALS
print(f'tie ruled out at least once in the first {LOOKS} looks: {rate:.3f} ({TRIALS} trials)')
expect(0.20 <= rate <= 0.30, f'"about 1 time in 4" (simulated {rate:.3f})')
expect_on_page('sampling.html', 'about 1 time in 4, not 1 time in 20')
done()
