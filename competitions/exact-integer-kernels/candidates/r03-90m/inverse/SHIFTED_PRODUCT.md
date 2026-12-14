# Product of two shifted wrapped affine operands

This is the preferred restricted inner-wrap lemma. The earlier `WRAPPED_STAIRCASE.md` case proof is retained as research history. The reduction argument was supplied by the independent rounding role in `../rounding/reduced-modulus-lifting.md` and checked here. `INDEPENDENT_REDUCED_MODULUS.md` preserves the reviewed proof snapshot.

Let M=2^32 and S1=2^s1, S2=2^s2. Consider

    U_i = ((a*i+b) mod M) >> s1,
    V_i = ((c*i+d) mod M) >> s2,
    R_i = (U_i*V_i+C) mod M.

All coefficients are constant on the cell, and slopes a and c are zero or signed integer powers of two. Fix a power-of-two L divisible by S1 and S2 and write i=r+L*j. Set

    K = gcd(M/S1,M/S2) = M/max(S1,S2).

For each operand, shifting a wrapped integer equals shifting its ordinary integer lift modulo M/S. Consequently, on the fixed residue,

    U_i = (a*L/S1)*j + floor((a*r+b)/S1)  (mod K),
    V_i = (c*L/S2)*j + floor((c*r+d)/S2)  (mod K).

Their product is therefore quadratic modulo K, with leading coefficient

    A = a*c*L*L/(S1*S2),

which is zero or a signed integer power of two. Thus Delta^2 R_j=2A (mod K), independently of all operand and product wraps.

If the ordinary residues satisfy |Delta^2 R_j|<=B and 2B<K, there is at most one integer in [-B,B] with this residue modulo K. Hence every second difference is the same ordinary integer. R is an ordinary quadratic. Its leading coefficient is zero or a signed power of two: the centered representative of 2A modulo a power of two is zero or a signed power of two (including the half-modulus case, which cannot satisfy the strict small-B premise). Dividing by the final quotient scale preserves signed-dyadic curvature.

The ordinary bounds B come from output span and second differences using the fixed output-offset lift in `MODULAR_BOUND.md`. Requiring 2B<M/L is sufficient for every s1,s2<=log2(L). Three residue points suffice to state the second-difference premise; the tested residues have many more.

This permits changing wraps in both operands. It does not permit arbitrary masking, non-power-of-two slopes, a changing output baseline, additional independent products, or arbitrary integer programs. A residue feasibility pass remains only a necessary condition and does not synthesize the coupled operands.

Exact applicable counts and bound margins are in the `*-packed256-audit.json` and `*-packed512-audit.json` receipts. Every coefficient exclusion has a separate exact rational audit; every packed input word was checked against the original full-domain source data.

| Maximum shift in either operand | Period L | Excluded sigmoid cells | Excluded tanh cells | Bound on 2B | Required strict limit |
|---|---:|---:|---:|---:|---:|
| 8 | 256 | 723/1024 | 1013/1023 | 8,388,604 | 16,777,216 |
| 9 | 512 | 526/1024 | 1012/1023 | 8,388,604 | 8,388,608 |

The one tanh output-binade crossing is explicitly omitted in both rows. A cell excluded at period 512 cannot be represented by any expression in this family with both inner shifts at most 9, even if shifts and constants are chosen independently for that cell. The result still does not bound decompositions into smaller cells or other expression families.

For the narrower family with an unshifted first operand and second-operand slope +/-1, the existing block count closes all larger shifts. An inner shift at least 10 gives at most 17 constant-quotient blocks in 16,384 inputs, including a possible uint32 wrap boundary, since that boundary is on the same power-of-two grid. Each block must be a rounded affine mapping by the modular affine lifting lemma. Intersecting cells that need more than 17 affine pieces with the period512 exclusions gives 309 tanh cells excluded for **every** inner shift from 0 through 31; no sigmoid cell is excluded by this combined condition. `combine_period_bounds.py` and `combined-period-bound.json` record the exact intersection and source hashes. This is a composition of the existing exact hull and residue receipts, not an arbitrary-program bound or a new instruction measurement.
