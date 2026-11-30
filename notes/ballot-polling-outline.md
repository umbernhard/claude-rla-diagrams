# Ballot polling page rework: outline (ticket 008)

Status: proposal for the author. Nothing here is carried out yet. Approving this outline approves writing the proposal, not the drops and moves in part 5; each of those is marked **needs the author**.

Inputs: `notes/ballot-polling.md` (including its rlamath corrections), `notes/sampling.md` (section 8), `sampling.html`, `why-paper.html`, the current `ballot-polling.html`, and the sources named in part 3.

## Starting point

The new page picks up exactly where `sampling.html` stops. The last prose block on `sampling.html` (the unheaded section `label:Looking once, and the trap of looking again`, which follows the "Run 1,000 audits" figure) says: "That raises the question the next part takes up: can an audit check as it goes, keep its risk limit, and use even fewer ballots? One way weighs the reported result against a tie, with what statisticians call a likelihood ratio. Others build on the one-sided tests from this page." Section 1 below opens with that question. (The ticket and `notes/sampling.md` call this "`sampling.html#s4`". `#s4` is "The result that matters", and the question sits in the closing section two blocks after it.)

What the reader arrives with, all from `sampling.html`: a tie is the election that matters most; the one-sided test; the 1-in-20 line; p-value, p-value function and lower confidence bound; the trap of checking after every ballot (about 1 in 4 false stops within 300 ballots, instead of 1 in 20); the risk limit; the error table. Its stated simplifications are two candidates, no invalid ballots, and drawing without putting ballots back. This page removes the second and handles the third explicitly.

## 1. Sections in order

Every section is prose plus at least one of visual or interactive; most have both. "Bridge" is the one sentence that hands the reader to the next section. Concept names are what would go in `notes/concepts.json`.

| # | Proposed id and title | Concept taught | Presented as | Bridge to next |
|---|---|---|---|---|
| 1 | `s0` **Checking as you go** | Why peeking breaks a fixed-sample test, and what a test that may stop at any time must guarantee (a *sequential test*). | Prose; interactive: draw ballots from a tied box, watch the sampling page's one-sided test flip in and out, and run 1,000 peekers vs 1,000 one-lookers. | "We need a running score whose chance of ever reaching 20 is at most 1 in 20, however often we look." |
| 2 | `s1` **A fair bet you can't win big at** | A fair bet (*martingale*, in plain words) and why a bankroll that can't go below zero reaches $20 at most 1 time in 20 (*Ville's inequality*, in plain words). | Prose with the stopped-average derivation; interactive: bankroll paths from fair bets (coin flips at even odds), 1,000 players, share that ever hit the target vs 1/c. | "A ballot can be turned into a fair bet if the tie is the house, and the bet pays more if the reported result is right." |
| 3 | `s2` **Betting on Alice against a tie: BRAVO** | The *likelihood ratio* as a bet; BRAVO's rule T = (2p)^a (2−2p)^b; *SPRT*; why a tie is the only null that needs beating; invalid ballots leave T alone. | Prose; visual and interactive: evidence chart of log T against ballots drawn with the stop line at log(1/α), reader draws ballots one at a time or runs an audit. | "The chart climbs at some speed; what sets that speed, and how many ballots does it cost?" |
| 4 | `s3` **How many ballots?** | Expected sample size from average climb per ballot; why it scales with 1/margin² ; how invalid ballots dilute it. | Prose with the derivation; interactive: margin, risk limit and invalid-share sliders with a simulated distribution of stopping points (it is unpredictable, with a long right tail). | "All of this assumed each ballot is replaced before the next draw; real audits don't." |
| 5 | `s4` **Without putting ballots back** | *With and without replacement*; the exact ratio when drawing without replacement; BRAVO as the with-replacement approximation; why they agree while the sample is a small share of the box. | Prose; visual: the six-ballot paths with 15 sequences for a 4–2 result vs 20 for a 3–3 tie, so the ratio is a count of paths (the existing landscape, in 2D); interactive: exact vs BRAVO evidence for the same draw. | "Both are the same kind of bet; the bet size is the part we can still choose." |
| 6 | `s5` **The same evidence as a p-value** | An *anytime p-value* min(1, 1/T) read as "how surprising is this sample, allowing for stopping now"; same stopping rule, drawn on the sampling page's "1 in N" axis. | Prose; visual: the running p-value falling toward the 1-in-20 line next to the single-look p-value from the sampling page, drawn for the same ballots. | "BRAVO's bet is sized for one reported result; what if that result is off?" |
| 7 | `s6` **Learning the margin as you go: ALPHA** | A bet sized from what earlier ballots showed (still fair, because it uses only past ballots); *truncated shrinkage* estimate; invalid ballots as ½-valued ballots; the without-replacement null mean. | Prose; interactive: slider for how much weight the reported share gets (`d`), shows each bet size and the running ratio on the same draws as BRAVO. | "Now run both on the same boxes and compare." |
| 8 | `s7` **BRAVO or ALPHA: when the reported margin is wrong** | Efficiency comparison: expected ballots when the reported margin is right vs when the true margin is smaller; BRAVO can fail to stop when the true margin is below roughly half the reported one. | Prose; visual and interactive: the "Run 1,000 audits" tally extended with a method switch and a "ballots really are" switch (as reported, smaller margin, tie, flipped), plus histograms of stopping points. | "Every audit above only checked the reported winner against a tie; the closing says what is left." |
| 9 | `s8` **What ballot polling does and doesn't give you** | Recap of the guarantee (risk ≤ α for any stopping rule; efficiency depends on the bet); where the ideas go next: pointers only to MINERVA, ATHENA, Bayesian audits, comparison audits, SHANGRLA. | Prose plus a summary table of the methods (BRAVO, exact without replacement, ALPHA) as the visual. Framing section, so the table is the only figure. | End of the page; links to the planned comparison-audits part on `index.html`. |

Notes on order. Section 1 uses the trap the sampling page ends on, so nothing new is needed to start. Section 4 needs only s2, so the cost of a bet is visible before the detail of replacement. Section 7 needs s4 for ALPHA's without-replacement mean. The author's planned rework (notes, 2026-10-25) is covered as follows: one-sided p-value view = s5; ALPHA = s6; efficiency comparison = s7. SHANGRLA is only a pointer in s8 (the ticket puts SHANGRLA content out of scope).

## 2. Terms

First explained on this page, with the section:

| Term | Plain-words stand-in used on the page | First explained |
|---|---|---|
| sequential test | a test you are allowed to stop whenever you like | 1 |
| anytime-valid / sequentially valid | keeps its risk limit however and whenever you look | 1 |
| fair bet; **martingale** | a running total whose expected next value is its current value; the page uses "fair bet" and names the word once, with a citation | 2 |
| nonnegative, supermartingale | a bankroll that can't go below zero; a bet that favors the house is a "supermartingale" | 2 |
| **Ville's inequality** | "from $1, the chance of ever reaching $c is at most 1 in c"; named once, cited | 2 |
| **likelihood ratio** | how many times likelier the sample is if the reported result is right than if it's a tie | 3 |
| **SPRT** (sequential probability ratio test), Wald | the stopping rule "stop when the likelihood ratio reaches 1/α", named once, cited | 3 |
| BRAVO | the SPRT with the with-replacement ratio | 3 |
| **the `p` in BRAVO's formula** | p = Alice's reported share of the *valid* votes, e.g. 0.6 for 600–400. It is not a p-value. (BRAVO's paper calls it s_w.) | 3 |
| **invalid ballots** | ballots with no vote for either candidate (blank or overvote); they don't change the ratio | 3 (defined on this page; `sampling.html` states it has none) |
| **margin** | reported winner's share minus reported loser's share, as a share of valid votes | 3 (`sampling.html` uses "margin" informally; this is the first definition) |
| risk limit α, 1/α | back-link, see below | 1 |
| average sample number (ASN) | "expected number of ballots to confirm"; the page says "expected ballots" and names ASN once for lookup | 4 |
| dilution by invalid ballots | invalid ballots thin out the informative draws | 4 |
| **with replacement / without replacement** | put the ballot back and draw again, vs set it aside | 5 (`sampling.html` says "without putting any back" in its last figure but does not name the pair) |
| exact vs approximate (hypergeometric) | the exact chance for drawing without putting back; the word is named at most once, as something to look up | 5 |
| anytime p-value | the smallest 1/T seen so far | 6 |
| ALPHA, betting martingale | bet size chosen from past ballots | 7 |
| truncated shrinkage | start from the reported share, move toward what the sample shows, never below a tie | 7 |
| predictable (bet may depend only on earlier ballots) | said in plain words | 7 |
| assorter | pointer only (ballots scored 1, 0 or ½); needed to say invalid ballots count ½ in ALPHA's list | 7, link forward to a SHANGRLA page |
| MINERVA, ATHENA, Bayesian audit, comparison audit | pointers only, one sentence each, no explanation | 9 |

Terms the page relies on, with the section to link back to. These are already explained earlier in the series; the page says so and links.

| Term | Where explained | Link to |
|---|---|---|
| paper trail, software independence, full hand count | `why-paper.html` | `why-paper.html` (header, `s2`) |
| ballot manifest, random sample of ballots, seed | `sampling.html` | `sampling.html#sM`, `#sN` |
| election as a path, count in any order | `sampling.html` | `#s0`, `#s1` |
| sampling distribution, how a sample looks like the box | `sampling.html` | `#bTitle`, `#eTitle` |
| tie, null hypothesis, p-value, p-value function | `sampling.html` | `#s3`, `#dTitle` (the "which elections" figure; p-value defined in its follow-up paragraph) |
| one-sided test | `sampling.html` | `#dTitle`, `#s4` |
| 95% lower confidence bound | `sampling.html` | `#dTitle` |
| risk limit α, "1 in 20 line", the error table | `sampling.html` | `#s4` |
| trap of looking again (about 1 in 4 within 300 ballots) | `sampling.html` | the unheaded section after `#fTitle`, and `#dTitle` |

## 3. Derived vs cited

Rule from `STANDARDS.md`: derive when the reader can verify it themselves; cite results stated without proof. Each cited claim lists the bib key and where in the source the support is. All nine candidate keys exist in `bib/references.json`. I read the relevant passages of `bravo`, `alpha`, `rilacs`, `shangrla` and `gentle` in the copies under `/srv/rla/tickets/sources/`. Page numbers are as printed in each document. I checked ALPHA p. 3 and BRAVO p. 5 against the PDF page image; the others come from the extracted text, so QA should confirm them against the PDF as for any citation-log entry.

**Not listed as sources, because there is no copy to read:** `wald45-sequential`, `ville39-etude`, `waudbysmith24-estimating`, `shafer21-testing` (none is in `/srv/rla/tickets/sources/`; see questions in part 7). Claims about Wald's and Ville's results are cited to `alpha`, which states them, and not to the originals.

### Section 1: Checking as you go
| Claim | Derived or cited |
|---|---|
| Checking after every ballot and stopping at the first rare-looking sample raises the false-stop chance (about 1 in 4 within 300 ballots from a tied box, not 1 in 20). | Derived on the sampling page and re-run here by simulation; same figure as `sampling.html` (number needs a verify script, part 4). |
| A test that may stop at any time must bound the chance that it *ever* stops falsely. | Derived (definition). Backup: `alpha`, p. 3, "the SPRT is a sequentially valid test". |
| A risk-limiting audit confirms the outcome or continues to a full hand count. | Cited already on `sampling.html` to `gentle`; link back, no new cite. |

### Section 2: A fair bet you can't win big at
| Claim | Derived or cited |
|---|---|
| In a fair bet, the average bankroll stays at $1 however you play, including quitting at $20. | Derived (the page's existing argument, stated for stopping rules that depend only on the past). |
| So the chance of ever reaching $c from $1 is at most 1 in c (Ville's inequality for the nonnegative case). | Derived for the reader; backup cite: `alpha`, §1, p. 3: "Ville's inequality is an extension of Markov's inequality to supermartingales", with the statement P{sup T_j ≥ k·E T_1} ≤ 1/k. Also `rilacs`, §3 opening, p. 8 (states Ville's inequality for nonnegative martingales starting at 1, eq. (3)). |
| Martingale, supermartingale and "nonnegative" mean what the page says. | Cited: `alpha`, §1, p. 3 (definitions: "A sequence … is a martingale … if E(T_j | X^{j−1}) = T_{j−1}. It is a supermartingale if … ≤ T_{j−1}"). |

### Section 3: BRAVO
| Claim | Derived or cited |
|---|---|
| With p the reported share of valid votes for Alice, a ballot for Alice multiplies T by 2p, one for Bob by 2−2p, an invalid ballot by 1; T = (2p)^a (2−2p)^b. | Derived (ratio of "chance of this ballot if the reported share is right" to "chance if it's a tie"). Cited as BRAVO's rule: `bravo`, §6, p. 5, steps 1–5 and eq. (4); invalid ballots: step 2, "If the ballot does not show a valid vote, T is unchanged, or equivalently, multiplied by 1." |
| If the box really is a tie the bet is fair: ½·2p + ½·(2−2p) = 1, so T never reaches 1/α more than α of the time. | Derived. Backup: `alpha`, §1, p. 3, eq. (3) (the Bernoulli SPR is a martingale if θ = µ, so Ville's inequality gives P{sup_j SPR_j ≥ 1/α} ≤ α). |
| Any box where Alice has at most half the valid votes gives an expected multiplier ≤ 1, so beating the tie is enough. | Derived (one line of algebra: π·2p + (1−π)(2−2p) ≤ 1 when π ≤ ½ and p > ½). Cited as BRAVO's two-candidate null: `bravo`, §6, p. 5, "test the null hypothesis that π_w ≤ 1/2". |
| BRAVO is Wald's SPRT. | Cited: `bravo`, end of §4, p. 4, "The approach we present here is based on Wald's Sequential Probability Ratio Test (SPRT)"; also `alpha`, §1, p. 3 (the SPR eq. (2)). |
| Among tests that keep the risk limit, the SPRT needs the fewest expected ballots *when the reported result is exactly right*. | Cited, not derived: `alpha`, §1, p. 3 ("Wald (1945) proved that among all sequentially valid tests … the SPRT with alternative θ = η has the smallest expected sample size to reject θ = µ when in fact θ = η"). |
| Stopping at T ≥ 1/α is the same as the anytime p-value min(1, 1/T) ≤ α. | Derived here; cited in s5. |

### Section 4: How many ballots?
| Claim | Derived or cited |
|---|---|
| The expected number of ballots is about ln(1/α) divided by the expected log multiplier per ballot, if the reported share is right. | Derived (average climb per ballot). Cited form with the overshoot term: `bravo`, §6, p. 6, eq. (5). |
| For small margins x, expected ballots ≈ 2 ln(1/α)/x², so halving the margin quadruples the work. | Derived (Taylor series of the log multiplier). Backup: `bravo`, §6, p. 6, eqs. (6)–(7) and "the ASN is roughly inversely proportional to the margin squared." |
| With a share p0 of invalid ballots the expected count grows by 1/(1−p0) (11.1% at 10% invalid). | Derived. Backup: `bravo`, §6, p. 6. |
| The number of ballots is unpredictable; a few audits need several times the average. | Derived by simulation on the page. Backup: `bravo`, §6, p. 6, "the number of ballots to be audited is unpredictable"; Table 1 on p. 7 (winner's share 70% … 50.5%, 10% risk limit). Quoted numbers from Table 1 are quoted, not recomputed. |
| Ballot polling needs only the reported winner, and more ballots than comparison audits, especially for small margins. | Cited: `gentle`, §III.A, pp. 2–3 ("Ballot-polling audits generally require examining more ballots than ballot-level comparison audits … and the workload is disproportionately higher for contests with smaller margins"). |

### Section 5: Without putting ballots back
| Claim | Derived or cited |
|---|---|
| With 6 ballots, 4 for Alice and 2 for Bob, 15 of the 64 orderings come from that result; 20 from a 3–3 tie; given a start of two Alice ballots the ratio is 40% ÷ 20% = 2. | Derived (counting; already on the current page and on `sampling.html`). |
| The exact multiplier for an Alice ballot is (Alice ballots left in the reported result) ÷ (Alice ballots left in the tie), likewise for Bob; it equals the ratio of counts of paths through the sample's point. | Derived (counting argument). The notes record a numerical check that the path ratio matches the sequential product to about 1e-13; to become a verify script. |
| Under a tie with the same number of invalid ballots, any non-winning result for Alice is the tie with some Alice ballots turned into Bob ballots, so the ratio is a supermartingale under every such null and the risk is still ≤ α. | Derived (the current page's note 1). Not covered: nulls with a different invalid count (notes). Stated as a limit; see open question 1. |
| BRAVO is the with-replacement version and needs no change when the sample is small relative to the box. | Cited: `alpha`, §1, p. 4 ("BRAVO is specifically for IID sampling with replacement. The SPRT for a population percentage using sampling without replacement is straightforward, but was not in the original BRAVO paper"). `bravo`, §6, step 2, p. 5 ("A ballot can be drawn more than once"). |
| Simulation, N = 1,000, 600 / 300 / 100 invalid, α = 5%: the exact test stops at a median of 43 ballots vs about 59 for BRAVO; with a real tie, 4.45% of audits wrongly confirm. | Derived by simulation; the figures are from the author's notes and have not been recomputed in this ticket. |

### Section 6: The same evidence as a p-value
| Claim | Derived or cited |
|---|---|
| min(1, 1/T) is an anytime p-value: the chance it ever drops to p or below is at most p when the null is true. | Derived from Ville's inequality (s2). Cited as stated: `alpha`, §1, p. 3 ("min(1, 1/SPR_j) is an anytime P-value for the hypothesis θ = µ"); `rilacs`, §3 opening, p. 8 (the reciprocal of the martingale is an anytime p-value). |
| Reading the sampling page's one-sided p-value at one fixed look is valid; reading it after every ballot is not. | Derived (s1 and the sampling page). |
| Confidence sequences are the interval version of the same idea. | Pointer only, to `rilacs`, §1.2 and §3. I have not read §1.2 beyond its heading, so this claim is limited to "named here as something to look up", with no statement about what they guarantee until a later ticket reads it. |

### Section 7: ALPHA
| Claim | Derived or cited |
|---|---|
| A bet whose size depends only on earlier ballots is still fair under a tie, so Ville's inequality still applies. | Derived (the expected next value is the same for any bet size chosen from the past). Backup: `alpha`, §2.2, p. 5, eqs. (4)–(9) ("Thus if θ = µ, (T_j) is a nonnegative martingale … starting at 1"; supermartingale if θ ≤ µ; eq. (9), P{∃j : T_j ≥ α⁻¹} ≤ α). |
| BRAVO is ALPHA with a fixed bet, drawn with replacement. | Cited: `alpha`, §2.2.2, p. 6 ("BRAVO is ALPHA with the following restrictions"). |
| BRAVO can be very slow, or fail to stop, when the reported shares are wrong even though the winner really won. | Cited: `alpha`, §1, p. 3 ("when θ ∈ (µ, η), the SPRT can fail to reject the null, continuing to sample forever … BRAVO can require enormous samples, even when the true margin is large"). Matching statement in `bravo`, §6, p. 6 ("if the actual margin is not more than half the reported margin—the ASN is undefined: The audit may have a positive probability of continuing indefinitely, even if the reported outcome is correct"; the precise condition is in its footnote 14). The page's own simulations show it (part 4). |
| Truncated shrinkage: η_i = ((dη0 + Σ X)/(d + i − 1)) ∨ (µ_i + ε_i) ∧ u, with ε_i = c/√(d + i − 1). | Cited: `alpha`, §2.5.2, p. 9, eq. (14) and the text after it. The page explains it in words and shows the bet sizes. |
| A larger d makes ALPHA closer to BRAVO; a smaller d adapts faster, with higher variance. | Cited: `alpha`, §2.5.2, p. 9 ("As d → ∞, the sample size for ALPHA approaches that of BRAVO, for binary data"). |
| Under sampling without replacement the null mean for the next ballot is (Nµ − sum so far)/(N − j + 1); if it goes below 0 the null is false. | Derived (the remaining ballots' mean). Backup: `alpha`, §2.2.1, p. 6. |
| Invalid ballots count ½ in ALPHA's list (η0 = (N_w + N_c/2)/N), and ballots for Alice or Bob count 1 or 0. | Cited: `alpha`, §3, p. 9–10 (the η0 definition for polling audits); `shangrla`, §2, pp. 3–4 ("assign the value 1/2, otherwise (e.g., if the card has an overvote or an undervote …)"). Used only to say how invalid ballots enter; no SHANGRLA content. |
| The betting-martingale family is the same as Waudby-Smith and Ramdas's. | Cited: `alpha`, §2.3, pp. 6–7 ("the ALPHA supermartingales are identical to the betting martingales in Waudby-Smith and Ramdas (2021); Waudby-Smith, Stark and Ramdas (2021); the difference is only in how λ_i is chosen"). Original papers: see part 7. |
| Betting martingales for ballot polling in the form M_t(µ) = ∏(1 + λ_i(X_i − C_i(µ))) with the conditional mean C_i under sampling without replacement. | Cited: `rilacs`, §3, p. 8, eq. (2). |

### Section 8: BRAVO or ALPHA
| Claim | Derived or cited |
|---|---|
| Expected ballots when the reported margin is right and when the true margin is smaller, for BRAVO, exact without replacement, and ALPHA with a few values of d. | Derived by simulation on the page (all numbers need verify scripts). |
| With many invalid ballots, a bet that doesn't depend on the reported totals does far better than BRAVO; with no invalid ballots and correct reported totals, BRAVO is about as good as the best method. | Cited, as outside support for what the page's simulation shows: `rilacs`, Fig. 3 and its caption, p. 10 (median stopping times, e.g. N_A, N_U, N_B = 2750, 0, 2250: a priori Kelly 457 vs BRAVO 454.5; 550, 4000, 450: a priori Kelly 1762.5 vs BRAVO 4015.5). These methods are the RiLACS ones, not ALPHA; the page says so. |
| ALPHA and BRAVO both keep the risk limit even when the reported shares are wrong; only efficiency changes. | BRAVO: cited, `alpha`, §2.2.2, p. 6 ("BRAVO (and other RLA methods that rely on the reported vote share) may then have poor performance—even though they are still guaranteed to limit the risk that the audit will not correct an incorrect result to at most α"). ALPHA: derived in s6 and cited to `alpha`, §2.2, p. 5, eq. (9). |

### Section 9: Closing
| Claim | Derived or cited |
|---|---|
| MINERVA, ATHENA, Bayesian audits and comparison audits are different methods, covered later or elsewhere. | Pointers only; no claims about how they work. Bib keys for MINERVA, ATHENA and Bayesian audits are not in this list of candidates, and are not added by this ticket. |

## 4. Numbers that will need `verify/` scripts

Scripts are named by the ticket that adds them. Expected values come from the notes unless the row says otherwise; none are asserted here until recomputed.

| Section | Number | Script idea |
|---|---|---|
| 1 | About 1 in 4 false stops within 300 ballots from a tied box if you check after every ballot. | `verify/bp_peeking.py`; reuse the setup in `verify/sampling_repeated_looks.py` (not read in this ticket). |
| 2 | "At most 1 in 20" for $20; any simulated count shown in prose. | `verify/bp_bankroll.py`: bound holds, simulated share vs 1/c. |
| 3 | Multipliers 2p and 2−2p for 600–400 (1.2 and 0.8); fair-bet check (expected multiplier 1 under a tie); ln(1/α) at α = 5% and 10%; the number of ballots at which a sample of a given composition crosses 1/α. | `verify/bp_bravo_rule.py`. |
| 3 | Expected multiplier at π ≤ ½ is ≤ 1 for a stated example. | same script. |
| 4 | Expected log growth per ballot and the resulting ballots-to-confirm for several margins and α; ratio when the margin is halved (about 4); 1/(1−p0) = 11.1% at 10% invalid. | `verify/bp_expected_ballots.py`: formula plus simulation. |
| 4 | Any numbers quoted from BRAVO Table 1 are quoted from the source, so they get no script. | none |
| 5 | 15 and 20 sequences, 6 of 15 and 4 of 20 starting AA, ratio 2; exact ratio = ratio of path counts to about 1e-13; the exact vs BRAVO medians (43 vs about 59) and false-confirm rate under a tie (4.45%). | `verify/bp_without_replacement.py`. |
| 6 | Any worked p-value (for example 1/T at a stated sample); the running minimum. | `verify/bp_anytime_p.py`. |
| 7 | Bet sizes from the truncated shrinkage formula at stated samples; ALPHA's η0 with invalid ballots; the null mean after j draws without replacement. | `verify/bp_alpha.py`. |
| 8 | Median and mean ballots to stop, for BRAVO, exact and ALPHA, at the reported margin and at a smaller true margin; share of audits not stopped by a cap. | `verify/bp_compare_methods.py` (fixed seed). |
| 9 | None expected. | none |

Not used on the new page, although the notes carry them: the bell-curve overlap values (90%, 52%, 35% after 1, 40 and 80 ballots), the 6-ballot "chance Alice won" table (34%/43%, 50%/71%, 88%/97%), and the rlamath corrected numbers (log LR 6.67, about 54 ballots, sd 0.81, variances 9.6 / 9.8). If the author wants any of them kept, they join the numbers list.

Corrections from the rlamath notebooks that matter to the page: the log ratio is a *difference* of log likelihoods, not a ratio of logs; the standard deviation of a sample of m ballots is σ_ballot/√m with σ²_ballot = (p_w + p_l) − (p_w − p_l)², not the spread of the whole election; for −1/0/+1 scoring the variance is (valid votes) − μ²/n. The page doesn't use normal approximations for stopping times (it simulates), so these affect only the "log heights" visual if it stays (see part 5).

## 5. Current page

Sections in the current `ballot-polling.html` and what the outline proposes.

| Current section | Proposal | Where it goes | Needs the author? |
|---|---|---|---|
| `header` (intro; "Ballot landscapes"; restates the risk limit and says invalid ballots don't move the path) | **Rework.** Cut the restated risk-limit and path introduction (now on `sampling.html`) and open with the question that ends the sampling page. Change the title ("Ballot landscapes" no longer describes the page). | New intro, then section 1. | The title change is a content decision; flag. Reworking is not a drop. |
| `fanTitle` ("Before any audit: every possible election": 64 sequences, two weightings, Galton board, "every result equal") | **Drop** from this page. Sampling now covers paths and counting, and "Turning the question around" there covers P(sample given result) vs P(result given sample). The sequence-vs-result weighting contrast is not needed for BRAVO or ALPHA. If kept at all it would be an appendix or part of the planned Bayesian-audit pointer. | Nowhere on this page. | **Needs the author**: a drop. |
| `bridgeTitle` ("From possible outcomes to an audit") | **Rework and move within the page.** The "turning the question around" paragraphs repeat the sampling page's `#s3` and are dropped. The 6-of-15 vs 4-of-20 worked ratio goes to section 5; the fair-bet bankroll argument and the "why a tie is enough" argument go to sections 2 and 3, kept as derived. Footnotes 1 and 2 become derived text, and their citations become a References list. | Sections 2, 3 and 5. | **Needs the author** for the dropped paragraphs (they repeat `sampling.html`). |
| `smTitle` ("Start small: six ballots": four steps, one sequence → all 15 → stack → compare with a tie) | **Rework.** Steps 1 and 2 (one sequence, all 15 sequences) repeat the sampling page's `oTitle` and `bTitle`, so cut them. Keep "compare with a tie" as a 2D figure (counts of paths through the sample's point for the reported result vs the tie) that shows the exact ratio. The 3D "stack" is a question for the author (see Open questions). | Section 5. | **Needs the author** for the cut of steps 1–2 and for the stack/towers. |
| `figTitle` ("Scaling up: 1,000 ballots": four steps with 150 sequences, ridge slices, log heights, election settings, "Run 1,000 audits" tally) | **Split.** (a) The simulation tally with election settings and the "ballots really are" switch: keep and rework, becomes the comparison figure in section 8 and the stopping-point distributions in section 4. (b) The 3D landscape steps (many sequences, stacked towers, slice heights, "Zoom to sample"): drop. Mark's feedback in the notes says the 3D towers fought his intuition, and the 2D figure in section 5 carries the exact ratio. (c) "Log heights" (heights become log(share), gap vs a green bracket of length log(1/α)): the idea moves into the evidence chart in section 3, where log T climbs toward a line at log(1/α). | Sections 3, 4 and 8. | **Needs the author** for (b) and for retiring "Log heights" as a landscape view. |
| `llrTitle` ("Evidence against a tie": log ratio by ballots drawn, dashed BRAVO) | **Keep and rework.** Becomes section 3's main figure, with an interactive draw button; the exact ratio and the dashed BRAVO line stay in section 5. | Sections 3 and 5. | No (keep). |
| `notesTitle` ("Notes": three footnotes) | **Rework.** Replace with a numbered References list built from `bib/references.json` and a citation log, per `STANDARDS.md`. Footnote text that is a derivation moves into the body (see `bridgeTitle`). | References list; body. | No for the References list. The move of footnote 1 into the body is covered by `bridgeTitle`. |

Nothing in the table moves content to another page. If the author wants the `fanTitle` weighting material kept, the options are an appendix on this page or a later "Bayesian audits" page; I'd suggest neither now.

## 6. Ticket split

In order; each ticket is one section's worth of work: prose, its figure, `verify/` script(s), citation-log entries, a `notes/concepts.json` update and an update to `notes/ballot-polling.md`. The "under construction" banner stays untouched. All of them wait for the author's decisions in part 5 and part 7.

1. **009: Page shell and section 1 ("Checking as you go").** New header and intro (no restated risk limit), the peeking interactive, the References list scaffold, the empty citation log, the `concepts.json` entries for the whole page. Depends on: author decisions in part 5.
2. **010: Section 2 ("A fair bet you can't win big at").** Bankroll interactive, derivation of the 1-in-c bound, cites `alpha` and `rilacs`.
3. **011: Section 3 ("Betting on Alice against a tie: BRAVO").** Likelihood ratio as a bet, the rule T = (2p)^a(2−2p)^b, the tie suffices, evidence chart and interactive, definition of invalid ballots and of the `p` in the formula.
4. **012: Section 4 ("How many ballots?").** Expected sample size, margin squared, invalid-ballot dilution, stopping-point simulation.
5. **013: Section 5 ("Without putting ballots back").** Exact ratio, six-ballot path counts in 2D, with vs without replacement, exact vs BRAVO.
6. **014: Section 6 ("The same evidence as a p-value").** Anytime p-value figure next to the sampling page's single-look p-value.
7. **015: Section 7 ("Learning the margin as you go: ALPHA").** Bet sizing, truncated shrinkage, the `d` slider, invalid ballots as ½.
8. **016: Section 8 ("BRAVO or ALPHA").** Comparison tally and the histograms of stopping points; the "ballots really are" switch.
9. **017: Section 9 and `index.html` status.** Closing, pointers, summary table; the `index.html` card text and status change (this touches another file and so needs its own ticket under the ticket's out-of-scope rule for this one). Also the "Run 1,000 audits" of the old page is removed here if not already.
10. **018: Whole-page pass.** Reading-level and bridge check, mobile layout of every interactive, concept list audit, merge of the retired landscape code. No new content.

If the author keeps the 3D landscape (see open question 3), insert a ticket between 013 and 014 for it.

## 7. Open questions for the author

Decisions needed before ticket 009 starts:

1. **Drops (part 5).** Approve dropping `fanTitle` and the repeated "turning the question around" text; the 3D stack, towers and slice view in `smTitle` and `figTitle`; and the "Log heights" landscape view. Each is marked in part 5.
2. **Page title.** "Ballot landscapes" no longer fits a page about BRAVO and ALPHA. Proposed: "Ballot polling audits: checking as you go" (matches the index card, "Ballot polling audits"). OK?
3. **Keep any 3D landscape?** The notes say 3D fought one reviewer's intuition and the author planned to "revisit the towers". The outline replaces them with 2D path counts. If you want the landscape idea kept, say where.
4. **Section 6 (p-values) and section 7 (ALPHA) on one page with BRAVO.** The author's plan (2026-10-25) asks for both. The outline puts them on this page. Nine sections is long; if you'd rather ALPHA and the comparison go to their own page, that's a page split, which `STANDARDS.md` reserves for you.
5. **Naming the `p`.** The ticket asks for the `p` in BRAVO's formula. The BRAVO paper calls it s_w, and `sampling.html` uses "p-value". Proposed: call it "p, the winner's reported share of the valid votes" and say in one sentence it's not a p-value. Or rename it `s`?
6. **Alpha for examples.** The old page uses α = 10%, 5% and 1%. The sampling page uses 1 in 20 throughout. Proposed: 5% as the default and 10% only where BRAVO's Table 1 is quoted.
7. **Open questions already in `notes/ballot-polling.md`:**
   - *How to handle the null with invalid ballots in general.* The current choice keeps the reported invalid count (the tie then has the same invalid ballots). The argument that this null covers every non-winning result only holds for results with the same invalid count; BRAVO sidesteps it by conditioning on valid ballots, and ALPHA by scoring invalid ballots ½. Proposed: state the limit in section 5, use BRAVO's valid-ballots version in sections 3 and 4, and the ½ score in section 7. Needs your approval.
   - *Whether to link this page from the rlamath notebooks.* Outside the site; I can't tell whether the repository is public or whether you want it.
   - *A notebook writing up "height ratio = likelihood ratio" next to "Foundations of ballot polling".* Not part of the site; no action proposed here.
8. **Sources I couldn't read, with the sentence each would support.** Please supply PDFs or tell me to cite via `alpha` only:
   - `wald45-sequential`: "Among tests that keep the risk limit, the SPRT needs the fewest expected ballots when the reported result is exactly right." and "stop at T ≥ 1/α" (critical value). Currently supported second-hand by `alpha` p. 3 and `bravo` p. 5.
   - `ville39-etude`: "From $1, the chance of ever reaching $c is at most 1 in c." Currently derived on the page and supported by `alpha` p. 3 and `rilacs` p. 8. The 1939 monograph is in French.
   - `waudbysmith24-estimating`: "Betting martingales for the mean of a bounded population," behind section 7. Currently supported only by `alpha` §2.3.
   - `shafer21-testing`: "Testing by betting" as the plain-words frame for sections 1 and 2. Not used in the outline yet.
9. **Bib entries.** No bib changes were made. `wald45-sequential` and `ville39-etude` have no `url`, `fulltext` or `fulltext_note`; the ticket that first cites either must add a `fulltext_note` with a search date. The `bravo` entry has a `url` but no `fulltext` field, and the other candidate entries are similar; I left this alone.
10. **Pointers to MINERVA, ATHENA and Bayesian audits.** The bib keys aren't in the candidate list. Do you want one-line pointers with citations (then I need keys), or the names alone?
