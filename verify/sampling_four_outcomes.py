"""'Run 1,000 audits' (fTitle): exact chances behind the four-outcomes figure.

Each audit draws n ballots without replacement from a box of 1,000, and confirms
Alice when the one-sided test rules out the tie: P(at least a Alice votes | tie
box) < 1/20 (the same rule as dTitle). Otherwise it goes to a full hand count.
Chance of confirming under a box with A votes for Alice is the hypergeometric
chance that the sample holds at least `need` Alice ballots."""
from math import comb
from _lib import expect, expect_on_page, page_source, done

N, TIE, N_SAMPLE, LINE = 1000, 500, 50, 1 / 20
BOXES = {'rep': 600, 'tie': 500, 'bob': 450}


def upper(A, n, a):
    """P(at least a Alice ballots in n draws) from a box with A Alice ballots."""
    return sum(comb(A, x) * comb(N - A, n - x) for x in range(a, min(n, A) + 1)) / comb(N, n)


def need(n):
    """Smallest Alice count in a sample of n that rules out the tie."""
    for a in range(n + 2):
        if a > n or upper(TIE, n, a) < LINE:
            return a


a_need = need(N_SAMPLE)
conf = {k: upper(A, N_SAMPLE, a_need) for k, A in BOXES.items()}
print(f'n = {N_SAMPLE}: confirm when at least {a_need} Alice ballots')
for k, v in conf.items():
    print(f'  {k} box ({BOXES[k]}): confirms with chance {v:.4f} -> {1000 * v:.1f} in 1,000')

src = page_source('sampling.html')
expect(f'const N = 1000, SAMPLE = {N_SAMPLE}' in src, 'figure uses n = 50 from a box of 1,000')
expect('ONE = 1 / 20' in src, 'figure uses the 1 in 20 one-sided line')
expect(conf['tie'] <= 1 / 20, f'under the tie box the exact chance of confirming is at most 1/20 ({conf["tie"]:.4f})')
expect(conf['bob'] <= conf['tie'], 'a Bob-won box is confirmed no more often than the tie')
expect(0.2 < conf['rep'] < 0.8, f'the 600-400 box is confirmed only part of the time ({conf["rep"]:.3f})')
# prose numbers
expect_on_page('sampling.html', 'Each audit draws 50 ballots without putting any back')
expect_on_page('sampling.html', f'If {a_need} or more of the 50 ballots are for Alice')
pct = round(100 * conf['rep'])
print(f'600-400 box confirmed about {pct}% of the time')
expect_on_page('sampling.html', f'about {pct} in 100 audits')
per1000 = round(1000 * conf['tie'])
expect_on_page('sampling.html', f'about {per1000} in 1,000')
# "almost always stay under 50 of the 1,000 audits": chance that 1,000 audits
# under the tie box confirm 50 or more times, binomial(1000, conf['tie']).
p = conf['tie']
tail = sum(comb(1000, k) * p ** k * (1 - p) ** (1000 - k) for k in range(50, 1001))
print(f'P(50 or more wrong confirmations in 1,000 audits of a tie) = {tail:.5f}')
expect(tail < 0.001, '"almost always stay under 50 of the 1,000 audits" (chance of 50 or more < 1 in 1,000)')
expect_on_page('sampling.html', 'almost always stay under 50 of the 1,000 audits')
done()
