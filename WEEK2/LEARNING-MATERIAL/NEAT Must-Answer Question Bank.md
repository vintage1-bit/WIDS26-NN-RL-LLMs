# NEAT Must-Answer Question Bank

Dec 19, 2026 · @Suvram

Every mentee should be able to answer each question below, with its follow-ups, by the end of their NEAT (Stanley & Miikkulainen 2002) tutoring. Give this list to the AI tutor and ask it to cover every item, preferably as “predict what happens” or “find the flaw” questions asked one at a time.

Some sections open with a **Before you start** box. It holds facts that can’t be worked out from first principles, so read it before you attempt the questions it names.

## 1. Genome encoding and disabled genes

**Before you start (for Q2):**

- Crossover rule for disabled genes, from the paper: if a gene is disabled in **either** parent, the child’s copy is disabled with probability **0.75**; otherwise it’s enabled.

1. **Find the flaw.** A teammate says: “A disabled connection gene doesn’t affect the output, so we can delete it from the genome to save memory. Behaviour stays identical.” List every concrete consequence of doing this.
   1. Can a disabled gene become enabled again later? How?
   2. Does a disabled gene still take part in crossover alignment? Why does its innovation number matter there?
   3. Does a disabled gene still count as matching, disjoint or excess when δ is computed?
2. During crossover, is a disabled gene copied into the child?
   1. If a gene is disabled in **either** parent, what is the chance the child’s copy is disabled?
   2. For a matching gene, the parent you take it from decides one thing and a separate roll decides another. Which is which?

## 2. Innovation numbers and the missing dictionary

1. **Predict what happens.** An implementation keeps a global innovation counter and gives every structural mutation a fresh number, without tracking mutations already made this generation. In one generation, genomes A and B (identical copies of the same parent) both do add-node on connection 1→3 (innovation 3). A gets node 7 with genes 41 (1→7) and 42 (7→3). B gets node 8 with genes 43 (1→8) and 44 (8→3). Genes 1–3, including their weights, are identical in A and B. After the add-node, gene 3 (1→3) is disabled in both, as the mutation requires. A and B have equal fitness.
   1. What does the 2002 paper do differently so this can’t happen?
   2. Label 41, 42, 43, 44 as disjoint or excess when A and B are aligned.
   3. Is δ(A, B) zero or not zero, and which terms contribute, even though A and B are structurally identical?
   4. With equal fitness, which of these genes can end up in the child? Draw the child’s network.
   5. Why is a child with two parallel hidden nodes (7 and 8) a problem? Name both costs: bloat, and δ inflation.
2. **Find the flaw in a printout.** Two genomes from the same generation, as `innov(in→out)`, with gene 2 disabled in both:

   ```
   X:  1(1→4)  2(2→4)✗  3(3→4)  7(2→5)  8(5→4)
   Y:  1(1→4)  2(2→4)✗  3(3→4)  9(2→5) 10(5→4)
   ```
   1. What’s wrong, and what should Y’s last two innovation numbers have been?
   2. Count E and D between X and Y as printed, then with correct numbering.
   3. If a child inherits 7, 8, 9 and 10, what does its network contain?
   4. What does this bug do to δ(X, Y), and so to speciation if it happens all over the population?
   5. What single check over a whole population detects this bug?

## 3. Crossover alignment and inheritance

**Before you start (for Q1.2):**

- **Equal fitness:** the paper’s crossover figure includes the disjoint and excess genes from **both** parents. Many implementations (MarI/O, for example) break the tie toward one parent instead.

1. What actually decides whether a disjoint or excess gene is inherited? Does it matter whether the gene is disjoint or excess?
   1. How are matching genes chosen?
   2. What happens with equal fitness, in the paper and in common implementations?
   3. Where does the disjoint vs excess distinction matter, if not in inheritance?
2. **Predict the child.**

   ```
   P1 (fitness 80):  1, 2, 3, 5, 8
   P2 (fitness 50):  1, 2, 4, 5, 6, 9, 10
   ```
   1. Label every gene as matching, disjoint or excess, and say which parent owns it.
   2. List the child’s genes and where each one comes from.
3. **Find the flaw in code.** A crossover function loops over g1’s genes. For each one, it takes g2’s matching gene with probability 0.5 and otherwise copies g1’s gene, which also copies all of g1’s disjoint and excess genes. It’s called as `crossover(randomParent(), randomParent())`.
   1. What’s the bug?
   2. What does it do to evolution over many generations?
   3. What’s the one-line fix?

## 4. Add-node mutation

**Before you start (for Q1 and Q2):**

- **How fitness is computed:** it’s a score from running the network on the task, not something read off the network. The chain is signals → output values → **actions** → score. In MarI/O, a button is pressed when its output is above 0, and fitness is roughly how far Mario gets.
- **Activation functions:** hidden and output nodes apply one to their summed input.
  - Paper: σ(z) = 1 / (1 + e^(−4.9z)), with outputs in (0, 1).
  - MarI/O: 2/(1 + e^(−4.9z)) − 1, with outputs in (−1, 1).
- **How to attack these questions:** don’t jump to fitness. Pick an input value x, follow it through the network, and write what node 3 receives. Ignore the activation first, then put it back.

1. **Predict what happens.** A genome, the fittest in its species, has connection 1→3 with weight 0.8. Add-node splits it. In the paper’s version, 1→new gets weight 1.0, new→3 gets 0.8, and 1→3 is disabled. In a teammate’s version, both new connections get random weights in \[−1, 1\]. Predict the child’s fitness right after the mutation under each version.
   1. Input 1 sends x. Ignoring the activation function, what does node 3 receive before and after the paper’s add-node?
   2. Under random weights a and b, what does node 3 receive? Why is that worse than “just smaller”?
   3. Why did the paper choose 1.0 and the old weight?
   4. Fix this claim: “a new neuron starts out doing almost nothing.”
2. **Devil’s advocate.** Real hidden nodes apply an activation function, σ(4.9z) in the paper. Is behaviour preserved exactly?
   1. What does node 3 actually receive? Work it out for x = 1, 0.5, 0 and −1.
   2. If behaviour isn’t preserved exactly, why are 1.0 and the old weight still good enough?
   3. Compare MarI/O’s activation, 2σ(4.9x) − 1 with range (−1, 1). Which one keeps the sign of the signal?
   4. Is fitness computed from signals directly? Trace the chain signals → outputs → actions → score. When does a signal change actually change fitness?
3. A genome just got a new node and its fitness dipped slightly. Next generation it competes against the whole population. What happens to it, and what does speciation change?
4. **Find the two flaws.** “Add-node with weights 1.0 and the old weight preserves the network’s behaviour exactly, so the new genome doesn’t need any protection.”
   1. Even if fitness were exactly equal to the parent’s, why would the new genome still lose out?

## 5. Speciation, δ and fitness sharing

**Before you start (for Q1 and Q3):**

- Each species keeps a **representative** genome. In the paper, it’s a random member of that species from the previous generation. Each new genome is compared against the representatives, and it belongs with one when δ is below the **compatibility threshold δt**.

1. What does speciation (the “group” step) do? State its rules: representatives, comparing in order, first match wins, founding a new species, and removing empty species.
   1. Walk through a worked example with δt = 3.0, two existing species and four genomes, including one that founds a new species and one that then joins it.
2. Write the compatibility distance formula. What are E, D, W̄ and N?
3. **Predict what happens.** c₁ = c₂ = 1.0, c₃ = 0.4, and a teammate sets δt = 50 while typical δ is 0.5–4. Run for 100 generations.
   1. What does the species count do?
   2. What does that do to the population’s ability to evolve new structure? Name the mechanism that’s lost.
   3. Why does fitness sharing stop doing anything in this case?
4. **Predict the numbers.** Fitness sharing should be f′ = f / (own species size). A bug divides by the total population size instead. S1 has 100 members with f = 10; S2 has 5 members with f = 12. Offspring are allocated in proportion to each species’ total f′.
   1. What share of offspring does S2 get with the bug?
   2. What share does S2 get with correct sharing? Show S1’s and S2’s totals.
   3. What does the bug do to small species over time?
5. **Predict the curve.** A teammate sets N = 1 in δ. Genomes grow from about 10 to about 60 genes over 100 generations, with δt fixed at 3.0.
   1. What does the species-count curve do, and why?
   2. How would you confirm that this is the cause?

## 6. Generation loop and debugging from curves

**Before you start (for Q3):**

- **Fragmentation:** the population splits into many tiny species of 1–3 members each, instead of a handful of decent-sized ones.

1. From memory, list the steps of one NEAT generation in order: reset the innovation dictionary, evaluate, speciate, share fitness, allocate offspring, cull, crossover and mutate. For each step, say what it needs from an earlier step.
   1. Which steps can swap order without changing anything?
   2. Why can speciation happen before evaluation? What does δ depend on, and what doesn’t it depend on?
   3. **Variant order:** reset → evaluate → share → cull → allocate and breed → speciate the children. Is this valid? Where do the species sizes that Share uses come from?
   4. With that variant order, what goes wrong in the very first generation, and where exactly in the code is it fixed?
2. **Find the flaw.** A teammate computes shared fitness **before** speciating this generation’s genomes.
   1. What does f′ get divided by?
   2. Which species get over-rewarded, which get under-rewarded, and what happens to brand-new species?
3. **Find the bug from curves.** Population 150, δt = 3.0 (normal). Over 60 generations, the species count climbs steadily from 3 to about 70, best fitness is flat after generation 10, and most species have 1–3 members.
   1. Name the most likely bug behind this, and one quick check you’d run to confirm it.
   2. What is “fragmentation”?
   3. Why does best fitness go flat when species are tiny?
   4. Why is “the threshold is too low, so raise it” the wrong diagnosis and the wrong check?
   5. Actually, there are 2 possible bugs behind this curve, not 1. Guess both before reading on. (Hint: both make δ grow over time while δt stays fixed.)
   6. **The two bugs:** (A) a missing innovation dictionary, so the same structure gets different innovation numbers and creates fake disjoint and excess genes; (B) N = 1 in δ, so real differences aren’t scaled down as genomes grow. Both inflate δ gradually, so the species curve alone can’t tell them apart. What one check tells them apart, and what would you see under each?
   7. Suspecting a bug isn’t enough. How do you **confirm** the missing dictionary is really present? What exactly do you print, and what result proves it?
   8. How do you **confirm** the N = 1 bug is present? What do you plot, and what shape proves it?
   9. Your check for the dictionary bug finds nothing. Does that rule the bug out, and what’s the next check?
   10. Why does a check that only looks for duplicate (in, out) genes **inside one genome** miss the dictionary bug early on, when a check **across genomes** catches it?
   11. Could both bugs be present at once? How would your two checks show that?
