"""'Random samples look like the box' (eTitle) and the sample-size remark in
'Ruling elections out'. Samples are drawn without replacement from a box of
1,000, so every chance is an exact hypergeometric probability. A count is
surprising when a sample at least that far out, in its direction, turns up
less than 1 time in 40 (the page's CUT = 0.025 in each direction)."""
from math import comb
from _lib import expect, expect_on_page, page_source, done

N, CUT = 1000, 1 / 40
expect('CUT = 0.025' in page_source('sampling.html'), 'the figure uses 1 time in 40 per direction')


def tails(a_box, m):
    """pmf, P(X >= x) and P(X <= x) for Alice's count X in a sample of m."""
    p = [comb(a_box, x) * comb(N - a_box, m - x) / comb(N, m) for x in range(m + 1)]
    up = [sum(p[x:]) for x in range(m + 1)]
    dn = [sum(p[:x + 1]) for x in range(m + 1)]
    return p, up, dn


def surprising(a_box, m, x):
    _, up, dn = tails(a_box, m)
    return min(up[x], dn[x]) < CUT


# "From the tie, most samples of 10 hold 4, 5 or 6 votes for Alice."
p, up, dn = tails(500, 10)
mid = sum(p[4:7])
print(f'tie, 10 ballots: P(4, 5 or 6 for Alice) = {mid:.3f}')
expect(mid > 0.5, '"most samples of 10" from the tie hold 4, 5 or 6')
expect_on_page('sampling.html', 'From the tie, most samples of 10 hold 4, 5 or 6 votes for Alice')

# "From the 980 box, nearly every one is all Alice, and two votes for Bob is the surprise."
p, up, dn = tails(980, 10)
print(f'980 box, 10 ballots: P(all Alice) = {p[10]:.3f}, P(2 or more for Bob) = {dn[8]:.4f}')
# "nearly every one is all Alice" is left out: the exact chance is 0.816, and
# whether that is "nearly every" is the author's call (see the ticket handoff).
expect(surprising(980, 10, 8), 'two votes for Bob (8 for Alice) is surprising from the 980 box')
expect(not surprising(980, 10, 9), 'one vote for Bob is not surprising from the 980 box')
expect_on_page('sampling.html', 'two votes for Bob is the surprise')

# "With 10 ballots from the tie, 7 for Alice (70%) is nothing special."
p, up, dn = tails(500, 10)
print(f'tie, 10 ballots: P(7 or more for Alice) = {up[7]:.3f}')
expect(not surprising(500, 10, 7), '7 of 10 from the tie is not surprising')
expect_on_page('sampling.html', '7 for Alice (70%) is nothing special')

# "With 200, a sample 58% Alice is surprising." 58% of 200 is 116; every count
# that rounds to 58% (115 to 117) should be surprising from the tie.
p, up, dn = tails(500, 200)
for x in (115, 116, 117):
    expect(round(100 * x / 200) == 58, f'{x} of 200 rounds to 58%')
    print(f'tie, 200 ballots: P({x} or more for Alice) = {up[x]:.4f}')
    expect(surprising(500, 200, x), f'{x} of 200 (58%) from the tie is surprising')
expect_on_page('sampling.html', 'With 200, a sample 58% Alice is surprising')

# "Every election produces a surprising sample now and then, but less than
# 1 time in 20": every election and sample size in the figure.
for a_box in (300, 500, 600, 980):
    for m in (10, 50, 200):
        p, up, dn = tails(a_box, m)
        rate = sum(p[x] for x in range(m + 1) if min(up[x], dn[x]) < CUT)
        expect(0 < rate < 1 / 20, f'box {a_box}, sample {m}: surprising rate {rate:.4f} is under 1 in 20')
expect_on_page('sampling.html', 'but less than 1 time in 20')

# "A few hundred ballots tells you nearly as much about a box of a million as
# about a box of 1,000" is left out: the spread of a 300-ballot sample from the
# box of 1,000 is 0.837 times that from a huge box, and "nearly as much" is a
# judgment the author should make (see the ticket handoff).
done()
