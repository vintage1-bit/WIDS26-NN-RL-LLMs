# NEAT Model Solutions

Dec 19, 2026 · @Suvram

Model solutions for the NEAT Must-Answer Question Bank, one part per section. Read a part only after you’ve attempted that section: each one explains the mechanism behind the answers, with worked examples.

## Primer 1: Genome encoding and disabled genes

A NEAT genome is two lists. **Node genes** say which neurons exist: inputs, outputs, hidden. **Connection genes** describe links, each with five fields:

| Field | Meaning |
| --- | --- |
| in | source node |
| out | target node |
| weight | link strength |
| enabled | whether the link is used when the network runs |
| innovation | historical ID: when this structure first appeared |

A **disabled** gene is skipped when the network runs, but it stays in the genome. It still has a job:

- It can be **re-enabled** later, by mutation or through crossover.
- It keeps its **innovation number**, which is what crossover uses to line genomes up.
- It still counts in **δ**, the distance used for speciation.

**Crossover rules for disabled genes:**

- Disabled genes **are copied** into the child.
- If a gene is disabled in **either** parent, the child’s copy is disabled with probability **0.75**.
- For a matching gene, two separate decisions are made. Which parent you copy from sets the **weight**; the 0.75 rule sets **enabled or disabled**.

## Primer 2: Innovation numbers and the per-generation dictionary

An innovation number is a historical ID. It lets crossover tell which genes in two different genomes are “the same gene”, without comparing network shapes. This solves the **competing conventions problem**: two networks can compute the same thing with their genes in different orders, and naive crossover would scramble them.

**The rule.** A global counter hands out new numbers. The paper also keeps a **list of this generation’s innovations**, effectively a dictionary keyed on the structural change. If the same mutation (the same connection added, or the same connection split) happens twice in one generation, both copies get the **same** number. The list is reset each generation.

**Worked example: what goes wrong without the dictionary.** Genomes A and B are identical copies of one parent. In the same generation, both split connection 1→3 (innovation 3):

```
A: ... 41 (1→7), 42 (7→3)
B: ... 43 (1→8), 44 (8→3)
```

Structurally A and B are now identical, but their labels differ:

- Aligned by number, 41/42 become **disjoint** and 43/44 **excess**. So **δ(A, B) > 0**, even though the networks are the same shape.
- With equal fitness, a child can inherit **all four** genes, which gives two parallel hidden nodes doing one job:

```
      ┌─→ 7 ─┐
  1 ──┤      ├──→ 3
      └─→ 8 ─┘
```

**Two costs:**

1. **Bloat:** extra weights to tune that add nothing new. If both genomes reused the same node ID, the child gets the **same edge twice**, and the weights simply add up.
2. **δ inflation:** fake disjoint and excess genes pile up, so similar genomes look different and the population splits into too many species.

**How to detect it:** build a map from (in, out) to the set of innovation numbers seen across the population in one generation. Any pair with more than one number means the dictionary is missing.

## Primer 3: Crossover alignment and inheritance

Crossover lines both parents’ genes up by innovation number, then labels each gene:

- **Matching:** the number is in both parents.
- **Disjoint:** in one parent only, and within the other parent’s range of numbers.
- **Excess:** in one parent only, and beyond the other parent’s highest number.

**Inheritance rules (fitness decides, the labels don’t):**

1. Matching genes are picked **randomly** from either parent, like a coin flip per gene.
2. Disjoint **and** excess genes both come from the **more fit parent**.
3. **Equal fitness:** the paper’s crossover figure includes the non-matching genes from **both** parents. Implementations differ; some (MarI/O, for example) break ties toward one parent.
4. The disjoint vs excess distinction only matters for **δ**, which gives them separate coefficients c₁ and c₂.

**Worked example (equal fitness):**

```
A: 1, 2, 3(disabled), 41, 42
B: 1, 2, 3(disabled), 43, 44
```

- Genes 1, 2 and 3 match, so each is a coin flip between A’s copy and B’s.
- Under the paper’s equal-fitness rule, 41, 42, 43 and 44 are all included.
- Child: 1, 2, 3, 41, 42, 43, 44.

**Implementation note:** a crossover function that copies “g1’s” unmatched genes is only correct if g1 is guaranteed to be the fitter parent. Swap the arguments first when g2 is fitter.

## Primer 4: Add-node mutation

Add-node splits an existing connection, say 1→3 with weight 0.8, into two:

- 1→new gets weight **1.0**
- new→3 gets the **old weight, 0.8**
- the old 1→3 gene is **disabled**, not deleted

**Step 1: trace one signal, ignoring activation.** Input 1 sends a value x.

- Before: node 3 receives x · 0.8.
- After: the signal goes 1 → new → 3. If the new node passes its input straight through, node 3 receives x · 1.0 · 0.8 = **0.8x**, the same as before.
- With random weights a and b instead, node 3 receives a · b · x. That’s an arbitrary value, and it can even **flip sign** (a = 0.6, b = −0.9). It throws away a weight that evolution had already tuned.

So the new neuron doesn’t “do nothing”. It **carries the old connection’s job** from the moment it appears.

**Step 2: add the activation function back.** Hidden nodes apply an activation, so behaviour is only **approximately** preserved. What node 3 receives from input 1, with old weight 0.8:

| x | Before: 0.8x | Paper-style: 0.8·σ(4.9x) | MarI/O: 0.8·(2σ(4.9x)−1) |
| --- | --- | --- | --- |
| 1.0 | 0.80 | 0.79 | 0.79 |
| 0.5 | 0.40 | 0.74 | 0.67 |
| 0.0 | 0.00 | 0.40 | 0.00 |
| −1.0 | −0.80 | 0.01 | −0.79 |

- The paper-style σ outputs only (0, 1), so negative signals can’t pass through.
- MarI/O’s activation outputs (−1, 1), so it **keeps the sign** and stays much closer.
- The point of 1.0 plus the old weight is to **minimize** disruption, not remove it. The goal is that the new structure costs as little fitness as possible on day one, far less than random weights would. Weight mutations then tune 1.0 and 0.8 into something useful over the next few generations.

**Step 3: signal is not fitness.** Fitness is a task score:

```
signals → output values → actions → score
```

A signal change matters only if it **flips an action**. In MarI/O, a button is pressed when its output is above 0. If node 3’s input moves from 0.40 to 0.67 but the output stays positive, Mario does exactly the same thing.

**Step 4: why new structure still needs protection.** The payoff from new structure is **delayed**, because the extra weights need several generations of tuning, but **selection is immediate**. Competing against the whole population, a genome with a new node (even an equally fit one) is easily lost before the payoff arrives. Speciation limits competition to its own species, which gives it those generations.

## Primer 5: Speciation, δ and fitness sharing

Speciation groups similar genomes so that they compete mainly within their group. That protects new structure (Primer 4, step 4).

**Compatibility distance:**

```latex
\delta = \frac{c_1 E}{N} + \frac{c_2 D}{N} + c_3 \bar{W}
```

E is the number of excess genes, D the number of disjoint genes, and W̄ the average weight difference of matching genes. N is the gene count of the larger genome; dividing by it keeps δ from growing just because genomes get bigger.

**Speciation rules (the “group” step):**

1. Each species has a **representative**, in the paper a random member from the previous generation.
2. For each genome, compute δ against each representative, **in order**.
3. It joins the **first** species where δ < δt.
4. If no species matches, it **founds a new species** and becomes its representative.
5. Species left with no members are removed.

**Worked example (δt = 3.0, species S1 with rep R1, S2 with rep R2):**

| Genome | δ to R1 | δ to R2 | Result |
| --- | --- | --- | --- |
| G1 | 1.2 | — | joins S1; first match, so R2 isn’t checked |
| G2 | 4.0 | 2.1 | joins S2 |
| G3 | 5.5 | 3.8 | no match, founds S3 with G3 as rep |
| G4 | 4.1 | 6.0 | δ to R3 = 0.9, joins S3 |

**Fitness sharing.** Each genome’s adjusted fitness is its raw fitness divided by **its own species’ size**: f′ = f / species size. Each species then gets offspring in proportion to the sum of its members’ f′.

Worked example: S1 has 100 members with f = 10; S2 has 5 members with f = 12.

- S1 total = 100 × (10/100) = 10
- S2 total = 5 × (12/5) = 12
- S2 gets 12/22 ≈ **55%** of the offspring.

Without sharing, the big species would win just by being big. With it, a small but better species grows.

**What the threshold does:**

- **δt far too high** (for example 50, when typical δ is 0.5–4): everything collapses into one species. The result is global competition, and sharing does nothing because everyone is divided by the same size.
- **δ inflating over time** at a fixed δt: the population fragments into more and more tiny species. Primer 6 covers how to diagnose this.

## Primer 6: The generation loop and reading bugs from curves

Each step of a generation needs something an earlier step produced. Mnemonic: **Reset, Run, Group, Share, Split, Cut, Breed.**

| Step | What it does | Needs |
| --- | --- | --- |
| Reset | fresh innovation dictionary | nothing; must come before Breed |
| Run | play every genome, get raw fitness f | genomes |
| Group (speciate) | sort genomes into species by δ < δt | genomes only, not fitness |
| Share | f′ = f / species size | f from Run, sizes from Group |
| Split | offspring per species ∝ its total f′ | f′ from Share |
| Cut | drop the weakest in each species | f within species |
| Breed | crossover and mutate within species | survivors, the dictionary |

**What can move:**

- Split and Cut can swap.
- Group doesn’t need fitness, so it can come before Run. The only hard rules are: after the genomes exist, and before Share.
- **Valid variant (MarI/O’s):** Reset → Run → Share → Cut → Split + Breed → Group the **children**. The children are next generation’s genomes, so when the next Share runs, the species sizes are current. But the **first** generation has no species yet, so species size would be 0. The fix is to group the starting population **once, before the loop**.
- **Invalid:** Share before Group in the same generation. f′ would be divided by last generation’s species sizes: growing species get too many children, shrinking ones too few, and brand-new species have no size at all.

**Reading bugs from curves.** **Fragmentation** means the population splits into many tiny species (for example about 70 species of 1–3 members out of 150). The symptom pair is **species count climbing steadily** while **best fitness goes flat**. Fitness stalls because:

- each species gets only about 2 children;
- there’s nothing to select from inside a species of 1–3;
- the search becomes many separate random walks.

A **gradual** climb at a normal δt means δ itself is inflating, not that the threshold is too low. Raising δt only hides the symptom. Two common causes give the same curve, so look inside the genomes:

| Cause | Check | What you see |
| --- | --- | --- |
| Missing innovation dictionary (Primer 2) | map (in, out) → innovation numbers across the population | some pairs have more than one number |
| δ not divided by N | plot δ against genome size | δ grows roughly in step with gene count |

**Confirming a bug, not just suspecting it:**

1. **Missing dictionary.** Within **one generation**, build a map from (in, out) to the set of innovation numbers. Proof is any pair with two or more numbers. A direct test: apply the same add-node to two genomes in the same generation and assert that they get the same numbers.
2. **N = 1.** Compute δ for many genome pairs and plot it against genome size. Proof is δ rising roughly in step with gene count, so that large genomes always exceed δt. Then read the δ code for the division by N.
3. **Dictionary check comes back clean.** Make sure you only compared genomes from the **same** generation. The paper resets the dictionary each generation, so the same (in, out) can legitimately get different numbers in different generations. Clean within a generation means the dictionary works, so move on to the N check.
4. **Within-genome checks miss it early.** Before crossover, each genome has only one copy of the structure (A has 7/8, B has 9/10), so each one looks clean even though δ is already inflated. Duplicates inside a single genome only appear after a child inherits both copies. The cross-genome map catches the bug the moment it happens.
5. **Both bugs at once.** They’re independent, so both checks can fire. Fix one, rerun, and check again. The real confirmation for any bug is that after the fix, the species count stops climbing and best fitness starts improving again.

## Quick answers

Short answers that used to sit in brackets in the question bank, by section and question number.

| Question | Answer |
| --- | --- |
| 2 · Q1.1 What does the paper do differently? | A per-generation list (dictionary) of innovations, so the same mutation in one generation gets the same numbers |
| 2 · Q2.3 Child inherits 7, 8, 9 and 10 | The same edge twice, with the weights adding up |
| 2 · Q2.4 What does the bug do to δ(X, Y) and to speciation? | Fake E and D inflate δ, so species fragment (see 6 · Q3) |
| 3 · Q1.3 Where does disjoint vs excess matter? | Only in δ |
| 4 · Q1.2 Random weights a·b·x: why worse than “just smaller”? | It can flip sign |
| 4 · Q2 Why are 1.0 and the old weight still good enough? | They minimize the initial disruption rather than remove it, costing far less fitness than random weights; weight mutations then tune both over the next few generations |
| 4 · Q4.1 Why does an equally fit new genome still lose out? | The payoff from new structure is delayed, but selection is immediate |
| 5 · Q4.1 S2’s share with the bug | About 5.7% (60/1060) |
| 5 · Q4.2 S2’s share with correct sharing | Totals 10 and 12, so about 55% |
| 6 · Q1.1 Which steps can swap? | Allocate and cull; evaluate and speciate |
| 6 · Q1.4 First-generation fix for the variant order | Speciate the starting population once, outside the loop |
| 6 · Q3 Why does best fitness go flat when species are tiny? | Tiny species break selection: about 70 species each get about 2 children; with 1–3 members there’s almost nothing to select from, culling does nothing useful and crossover is mostly a genome mating with itself; sharing caps a good genome’s species, so the search becomes about 70 random walks. Species count climbing plus flat best fitness is the symptom pair to remember |
