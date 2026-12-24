# NEAT primer for MarI/O

Dec 18, 2026 · @Suvram

## How to use this primer

This primer teaches NEAT (NeuroEvolution of Augmenting Topologies), the algorithm that lets a neural network learn to play Super Mario Bros. by evolving, as in SethBling’s MarI/O. Read it before you write any NEAT code.

- **Read Parts 1 to 6 in order.** Each part builds on the one before. Expect about an hour.
- **Each part ends with “Some questions”.** These are real questions asked while learning this material. If you had the same doubt, the answer is there.
- **Then do the Socratic tutor session and the paper reading** (last section). The primer gives you the picture; the tutor checks you can actually use it.

Throughout, “Mario sees” a 13×13 grid of tiles around him (ground, enemies, empty), read from the game’s memory. That grid is the network’s input.

## Part 1: Evolving neural networks (the basic idea)

### A neural network, just the part you need

For us, a neural network is a function: **numbers in, numbers out.**

- **In:** Mario’s 13×13 grid, i.e. 169 numbers
- **Out:** one number per button (right, jump, run...). If a number is above 0, press that button.

In between are **connections**, and each one has a **weight**. A weight says how strongly one number pushes on another. For example, “enemy straight ahead → push JUMP up strongly.” The network’s behaviour depends entirely on **which connections exist and what their weights are**.

### How do we find good weights?

Normally you’d use backprop, but that needs the *correct answer* for every input, and nobody can tell us “the right button for this exact frame.” All we know is how far Mario got in the end. So instead we **evolve** networks, which is called **neuroevolution**:

1. **Population:** make, say, 300 random networks.
2. **Evaluate:** each one plays Mario. Its score is its **fitness** (roughly, how far right it got).
3. **Select:** better networks are more likely to have children.
4. **Reproduce:**
   - **Mutation:** copy a network and change it slightly (nudge a weight, for example).
   - **Crossover:** combine parts of two good parents into one child.
5. **Repeat.** Each loop is a **generation**. Over many generations, the scores go up.

That’s a standard **genetic algorithm**, the same thing you learned in week 1.

### The problem NEAT solves

Older neuroevolution only evolved the **weights** of a **fixed** network shape that a human had to choose (say, one hidden layer of 20 neurons). But nobody knows the right shape for Mario: too small and it can’t learn, too big and evolution is slow and messy.

**NEAT evolves the shape too.** Networks start as tiny as possible, and mutations slowly **add new connections and new neurons**, so the network grows only as complex as the task needs.

Making that work needs 3 tricks, which are the next parts:

- how to **write down** a network that can change shape (the genome, Part 2)
- how to **cross over** two networks with different shapes (innovation numbers, Part 4)
- how to **protect new structures** while they’re still bad (speciation, Part 5)

### Some questions

**Where does “169 inputs” come from?** The grid reaches 6 tiles out on each side of Mario, plus Mario’s own tile: 6 + 1 + 6 = 13 tiles across, and 13 × 13 = 169 cells. Each cell is 1 for a solid block, −1 for an enemy, 0 for empty. SethBling’s original MarI/O uses the same 6-tile radius, so the same 13×13 grid. There is also one extra input, the bias (Part 2), so the network has 170 inputs in total.

## Part 2: The genome (how a network is written down)

A network that can change shape needs a flexible way to be stored. NEAT stores it as a **genome**, which is basically two lists.

### 1. Node genes: the neurons

Each node is just an ID and a type:

- **Input nodes:** IDs 1–169 are the grid cells, and 170 is the **bias**, an extra input that is always 1
- **Output nodes:** one per button (A, B, Up, Down, Left, Right)
- **Hidden nodes:** start with none; mutations add them later

**Why the bias input?** It lets a neuron fire even when every grid cell is 0. For example, “keep pressing RIGHT on empty ground”: with nothing around Mario, all 169 cells are 0, so without the bias every output would be stuck at the same value.

### 2. Connection genes: the wires

This is the important list. Each connection gene stores:

| Field | Meaning |
| --- | --- |
| **in** | which node it comes from |
| **out** | which node it goes to |
| **weight** | how strong it is (+ or −) |
| **enabled** | switched on or off |
| **innovation number** | a global ID for “this connection’s birth” (Part 4) |

**Example genome:**

```
Connection genes:
 inn  in → out   weight  enabled
  1   12 → RIGHT   0.8     yes     (cell 12 is ground ahead → run right)
  2   85 → A       1.5     yes     (cell 85 is enemy ahead → jump)
  3   85 → 171    -0.6     yes     (cell 85 → hidden node 171)
  4  171 → A       1.0     yes
  5   12 → A       0.3     no      ← disabled: still in the genome, but ignored
```

**Three things to notice:**

1. **The network is the list of connections.** Any node with no connections simply doesn’t matter. That’s why there’s no fixed shape: adding a connection gene literally adds a wire.
2. **Disabled genes aren’t deleted.** They stay in the genome but are switched off. They can be switched back on later by mutation, and they matter for crossover (Part 4).
3. **Genomes start almost empty.** A new genome starts with no hidden nodes and just a handful of wires. That’s NEAT’s “start minimal” idea.

### How the genome becomes a working network

To decide on buttons:

1. Put the 170 input values (169 grid cells + the bias, 1) into the input nodes.
2. Each other node adds up *(incoming value × weight)* over its **enabled** incoming connections, and squashes the total into a range from −1 to 1.
3. An output **above 0** means “press that button.”

### Some questions

**Is the genome just the network?** Almost. The connection genes define the network’s wires and weights; the node genes say which neurons exist. Disabled connection genes are the exception: they are in the genome but not in the working network.

## Part 3: Mutation (how genomes change and grow)

Every child genome gets a few random mutations. NEAT has **4 kinds**. The first changes *behaviour*, and the other three change *structure*.

### 1. Weight mutation: tweak existing wires (the most common)

For each connection, usually:

- **Nudge it** (most of the time): weight += a small random amount, e.g. 0.8 → 0.83
- **Replace it** (rarely): a brand-new random weight, e.g. 0.8 → −1.4

Nudging fine-tunes a behaviour that’s already good. Replacing is a big jump that can escape a dead end.

### 2. Add-connection mutation: a new wire

Pick two nodes that aren’t connected yet and add a connection gene between them with a random weight.

```
before:  [enemy-ahead cell]        [A]
after:   [enemy-ahead cell] ──1.2──► [A]      ← now "enemy ahead → jump"
```

Rules: the wire can’t end at an input node (inputs only send values), and you never add a connection that already exists.

### 3. Add-node mutation: a new neuron (the clever one)

Pick an existing enabled connection and **split it in two** with a new hidden node in the middle:

```
before:   [12] ────0.8────► [RIGHT]

after:    [12] ──1.0──► (new) ──0.8──► [RIGHT]
          [12] ────0.8────► [RIGHT]   (old one: DISABLED)
```

- The old connection is **disabled** (not deleted).
- The incoming wire gets weight **1.0**, and the outgoing wire keeps the **old weight (0.8)**.

**Why those specific weights?** So the network behaves *almost exactly the same* right after the mutation. The new path carries roughly the same signal the old wire did, so the new neuron takes over the old connection’s job. A new neuron that suddenly changed everything would usually make Mario worse and get thrown out immediately. Done this way, the new structure appears “for free,” and later weight mutations can slowly make use of it. (It is only *approximately* the same, because the signal now passes through the new neuron’s squashing function on the way.)

### 4. Enable/disable mutation: flip a wire on or off

Pick a connection and toggle `enabled`. A disabled wire can come back later. This lets evolution “try removing” a connection without losing it for good.

### Two important points

- **Each mutation happens with some probability.** These **mutation rates** are settings you tune. Structural mutations are kept much rarer than weight changes, so networks grow slowly. Rough values from the NEAT paper:

| Mutation | How often (per child) | What it adds |
| --- | --- | --- |
| Weight mutation | \~80% of children | nudged or new weights |
| Add connection | \~5% (around 30% in big populations) | a new wire |
| Add node | \~3% | a new neuron |
| Enable / disable | rare | switches a wire on or off |

- **Every new connection gets a new innovation number** (adding a node creates 2 new connections, so it gets 2 numbers). That number is the key to Part 4.

So a typical child gets slightly tweaked weights, and only occasionally a new wire or neuron. That’s why networks grow slowly.

### Some questions

**Does the new neuron from add-node “do nothing” at first?** No. Because of the 1.0 and old-weight trick, it carries the old connection’s job straight away. What it doesn’t do yet is *improve* anything: that only happens once later weight mutations tune it. Until then, it can be slightly worse than before, which is why NEAT needs speciation (Part 5) to protect it.

**Why disable the old connection instead of deleting it?** A disabled gene keeps its place in the genome, so it still lines up during crossover (Part 4), and an enable mutation can bring it back if it turns out useful again.

## Part 4: Innovation numbers and crossover (how two networks have a child)

### The problem: lining up two different networks

Crossover means “take some genes from parent A and some from parent B.” With fixed-shape networks that’s easy: gene #5 in A and gene #5 in B mean the same wire.

In NEAT, every genome has grown differently. A’s 5th gene and B’s 5th gene might be completely unrelated wires. Even worse, two networks can solve the problem *the same way* with their genes stored in a different order. Mix them blindly and you get a broken child. The paper calls this the **competing conventions problem**.

### The fix: innovation numbers (“birth certificates”)

Whenever a **new connection appears anywhere in the population**, it gets the next number from a **global counter**: 1, 2, 3...

- The number is like a **birth certificate**. It never changes as the gene is copied into children and grandchildren.
- So if two genomes both have gene **#7**, it’s the **same historical connection**, inherited from a common ancestor. Now we know which genes match up.
- Only **connection genes** have innovation numbers. Node genes don’t need them: a genome has whichever nodes its connections refer to.
- Extra rule: if the **same mutation** (say, a wire 12 → A) appears independently in two genomes **in the same generation**, both get the **same** number. A simple way to do this is to keep a dictionary `(in, out) → innovation number` for the current generation.

**Same number means same wire, but not the same weight.** If two genes share an innovation number, these are always the same: the **in** node, the **out** node and the **innovation number** itself. These can differ:

- **weight:** each parent’s line of ancestors mutated it separately for many generations (A nudged it up, B nudged it down)
- **enabled:** one parent might have switched it off

So it’s “the same wire in both networks, tuned differently.” Crossover mixes the tunings.

### Lining up two parents

Sort both genomes’ connection genes by innovation number and put them side by side. Worked example 1:

```
innovation:  1   2   3   4   5   6   7   8   9  10
Parent A:    1   2   3   -   5   -   -   8           (fitter)
Parent B:    1   2   -   4   5   6   7   -   9  10
```

- **Matching genes:** both parents have it (1, 2, 5)
- **Disjoint genes:** only one parent has it, *inside* the other parent’s range (3, 4, 6, 7, 8)
- **Excess genes:** only one parent has it, *beyond* the end of the other’s range (9, 10)

**What “range” means.** The cutoff is the highest innovation number of the parent whose genes stop earlier. Here A’s highest gene is #8 and B’s is #10, so the cutoff is min(8, 10) = 8. Every gene that only one parent has is **disjoint** if its number is ≤ 8 and **excess** if it is > 8. In other words, excess genes “stick out past the end” of the shorter parent, and disjoint genes are the gaps in the middle.

### The crossover rules

1. **Matching genes:** pick each from either parent at random (50/50), so the weights get mixed.
2. **Disjoint + excess genes:** take them **from the fitter parent only**. The child keeps the better parent’s structure and isn’t stuck with the weaker parent’s extra wires. The **fitter parent** is simply the one with the higher fitness score: if A reached x = 1200 and B reached x = 800, A is fitter. If both have exactly the same fitness, the paper takes the disjoint and excess genes from **both** parents, randomly.
3. **Disabled genes:** if a gene is disabled in **either** parent, it’s usually (about 75%) disabled in the child as well. *Mostly* disabled because a gene is normally disabled for a reason: an add-node mutation split it, or switching it off helped, so keeping it off keeps the child working like its parent. *Not always*, because the 25% chance of switching it back on lets evolution re-test an old wire that might be useful now that the rest of the network has changed. The 75% is a tuning setting from the paper, not a law.

With parent A fitter, the child in example 1 gets: **1, 2, 5** (each from A or B at random) + **3, 8** (from A). B’s 4, 6, 7, 9 and 10 are left out.

For crossover itself, the disjoint/excess difference doesn’t matter: both kinds come from the fitter parent. It **does** matter in Part 5, where the speciation formula counts them separately.

**Why this is good:** crossover becomes cheap and safe. There’s no need to compare network shapes. You just line up the numbers, and the child is always a valid network built from parts its parents really share.

### Worked example 2: a picture of gene alignment

Here is a smaller example drawn out. Each box is one **connection gene**, showing its innovation number and its `in → out` wire. Genes with the same number sit in the same column. Parent A is fitter.

*Diagram: The child takes the fitter parent's shape, with mixed weights on shared genes (Worked example 2 · connection genes aligned by innovation number)*

**How to read it:**

- **Columns 1–3 (matching):** both parents have these. They’re the original wires from a shared ancestor, inputs 1, 2, 3 → output 4. The child gets each one, taking its **weight** from A or B at random.
- **Columns 4, 5, 6 (disjoint):** only one parent has each of these, and they fall *within* the range of numbers both parents cover. A grew a hidden node 5 (genes #5, #6). B grew a different hidden node 6 (gene #4).
- **Columns 7, 8 (excess):** only B has them, and they come *after* A’s last gene (#6). That’s the only difference between disjoint and excess: inside the range vs past the end.
- **The cutoff here is 6, not 8.** A’s highest gene is #6 and B’s is #8, so the cutoff is min(6, 8) = 6. Unmatched genes numbered ≤ 6 (#4 in B, #5 and #6 in A) are disjoint; those > 6 (#7 and #8 in B) are excess.
- **The child:** matching genes come from either parent, and the unmatched ones come **from the fitter parent, A, only**. So the child has **A’s shape** (hidden node 5) with **mixed weights** on the shared wires. B’s hidden node 6 isn’t passed on.

**Nodes follow the connections.** The child has node 5 only because it inherited genes `2→5` and `5→4`. That’s why crossover lines up connection genes only: the nodes come along automatically.

### Some questions

**Is the cutoff the last number of the longer parent?** No, it’s the opposite: the cutoff is the last number of the parent whose genes **stop earlier**. In example 2 that’s A’s #6, not B’s #8. Anything beyond it “sticks out past the end” of the shorter parent, so it’s excess.

**Can two genes with the same innovation number have different weights?** Yes. Same number means same `in`, same `out` and same history, but each lineage has mutated the weight separately, and one parent may have disabled it. Crossover picks one parent’s version at random.

**Which genes do innovation numbers apply to?** Connection genes only. A child gets whatever nodes its inherited connections refer to.

## Part 5: Speciation (protecting new ideas)

### The problem

Remember add-node from Part 3: a brand-new neuron takes over the old connection’s job, but it doesn’t *improve* anything yet, and it often makes the network **slightly worse** until its weights get tuned over a few generations.

But in a normal genetic algorithm, slightly worse genomes get thrown out **straight away**. So every new structure dies before it gets a chance to become useful, and networks never get more complex.

### The fix: species

Group similar genomes into **species**, and make genomes **compete mainly inside their own species**. A new structure then only has to beat its close relatives, not the best network in the whole population. That gives it a few generations of protection to improve.

### How “similar” is measured: the compatibility distance δ

For two genomes, line up their connection genes as in Part 4 and count:

- **E** = number of excess genes
- **D** = number of disjoint genes
- **W̄** = average weight difference of the matching genes

```latex
\delta = c_1 \frac{E}{N} + c_2 \frac{D}{N} + c_3 \bar{W}
```

- **N** = number of genes in the larger genome (it normalises for size). The paper uses N = 1 for small genomes, under about 20 genes.
- **c1, c2, c3** = how much each part counts. The paper uses c1 = 1, c2 = 1, c3 = 0.4.

**Big δ = very different. Small δ = similar.**

**Worked example**, using parents A and B from Part 4, example 2: E = 2 (#7, #8), D = 3 (#4, #5, #6). Suppose the weights on #1–3 differ by 0.5 on average. With N = 1:

δ = 1·2 + 1·3 + 0.4·0.5 = **5.2**

### Putting genomes into species

Each species has a **representative** (one of its genomes from the previous generation). For each new genome:

1. Go through the species in order and compute δ against each representative.
2. Join the **first species where δ < threshold** (the paper uses δt = 3.0).
3. If none match, **start a new species** with this genome.

In the example, δ = 5.2 > 3.0, so A and B would be in **different species**.

### Speciating a whole population, step by step

Every generation, all genomes are sorted into species again. Four rules make this work, and they are easy to get wrong:

1. **Species carry over between generations, but start empty.** Each species from last generation keeps its **representative** (and its history, such as how long since it improved), but its **member list is cleared**. The representative is only a reference point to compare against; it is not automatically a member.
2. **Each genome joins the first species that fits, not the best one.** Go through the species in order; the first one whose representative has δ < threshold wins, even if a later species would be closer.
3. **No match means a new species, and that new species is open straight away.** The genome becomes the new species’ representative and first member. Genomes sorted *after* it can join it too.
4. **Empty species are dropped.** A species that got no members this generation has died out.

**Worked example** (threshold 3.0). Last generation left three species with representatives r1, r2, r3. Five genomes are sorted in order:

| Genome | δ to r1 | δ to r2 | δ to r3 | δ to new reps | Joins |
| --- | --- | --- | --- | --- | --- |
| g1 | 1.2 | — | — | — | S1 (first match) |
| g2 | 4.0 | 2.5 | (1.0) | — | S2: first match wins, even though r3 is closer |
| g3 | 5.0 | 4.5 | 3.8 | — | none match → new species S4, g3 is its representative |
| g4 | 5.0 | 4.0 | 6.0 | 1.5 to g3 | S4, the species g3 just started |
| g5 | 0.8 | — | — | — | S1 |

Result: S1 = {g1, g5}, S2 = {g2}, S4 = {g3, g4}. **S3 got no members, so it is dropped**, even though its representative was close to g2. (A — means that δ is never computed, because the genome already found its species.)

### Fitness sharing: stopping one species from taking over

Each genome’s fitness is **divided by the size of its own species** (not the whole population):

```
adjusted fitness = fitness / (number of genomes in its species)
```

Then add up the adjusted fitness of every genome in a species to get that species’ **total adjusted fitness**. Each species gets a number of **children in proportion to its total**.

**Worked example** with a population of 300:

| Species | Genomes | Fitness each | Adjusted each | Total adjusted | Children |
| --- | --- | --- | --- | --- | --- |
| X | 10 | 100 | 100/10 = 10 | 100 | 300 × 100/180 ≈ 167 |
| Y | 2 | 80 | 80/2 = 40 | 80 | 300 × 80/180 ≈ 133 |

Without sharing, X’s total would be 1000 vs Y’s 160, so Y would get only about **41** children. Sharing keeps the small species alive. Notice that a species’ total adjusted fitness is just its **average fitness**: that’s an easier way to think about it.

**Why:** without this, one big species of fairly good genomes would produce most of the children and crowd everyone else out. Sharing means a big species has to “split its reward,” so small species with new ideas still get children.

### Where the children come from

“Children” and “new genomes” are the same thing: every genome in the next generation is a child.

1. Each species is told how many children it gets (the numbers above).
2. It makes them **from its own members**: either crossover between **two parents from the same species** plus mutation, or (about 25% of children) **one parent copied** plus mutation, with no crossover.
3. Then **every child is sorted into a species again** using δ.

The recipe for each child is:

```
child = crossover(parent1, parent2)   # mix what already exists
child = mutate(child)                  # add something new
```

Crossover alone does produce a child, but it can only **reshuffle what the parents already have**: every gene came from a parent, and each weight is copied from A or B. Parents in the same species are already similar, so the child would be almost the same as its parents. **Mutation is the only source of new things**: slightly tweaked weights on most children, and occasionally a new wire or neuron (rates in Part 3).

### Two housekeeping rules

- **Stagnation:** if a species’ best fitness hasn’t improved for about **15 generations**, remove it. It’s a dead end that is wasting population slots.
- **Elitism:** the best genome of each decent-sized species is copied **unchanged** into the next generation, so good solutions are never lost to bad luck.

### Some questions

**Wouldn’t a child always belong to its parents’ species?** **Usually, yes.** Most children land back in their parents’ species. But mutation can change a child enough, for example by adding nodes and connections, that its δ to every representative is above the threshold. That child **starts a new species**. **That’s how new species are born.**

**Would A and B from Part 4 actually mate?** Normally not. They are in different species (δ = 5.2), and real crossover is almost always within one species. The example was only there to show how gene alignment works. The paper allows cross-species mating very rarely, about 0.1% of the time.

**Why divide by species size and not population size?** Dividing by the population size would shrink every genome by the same amount, so nothing would change. Dividing by species size is what makes a big species “split its reward”.

## Part 6: One full generation

This is everything from Parts 1–5 in the order it actually runs.

**Once, at the start:** create 300 **minimal genomes**: inputs + bias wired to the outputs by a few random connections, with no hidden nodes. The species list starts empty: the first Group step (below) creates the first species.

**Then, every generation:**

1. **Run.** Turn each genome into a network and let it play until Mario dies or gets stuck. Record its **fitness**. The generation step below starts only once **every** genome has a fitness.
2. **Group.** Sort the whole population into species, exactly as in Part 5 (“Speciating a whole population, step by step”).
3. **Pick representatives.** Each species picks a **random member** as its representative. That is the genome the *next* generation’s genomes will be compared against.
4. **Remove stale species.** Drop any species that hasn’t improved in about **15 generations**. Never drop the one holding the overall best genome.
5. **Share + split.** Work out each species’ total adjusted fitness (fitness ÷ species size, summed over its members), then split the population between species in proportion:

   ```
   children for species s = (s's total adjusted fitness ÷ sum over all species) × population size
   ```

   The counts must add up to exactly the population size, so the new population stays the same size (rounding leftovers have to go somewhere).
6. **Cut.** In each species, sort by fitness and remove the **bottom half**. Only the survivors can be parents. The best one is also the species’ **elite**.
7. **Breed.** First **reset the innovation dictionary, once**. Then go through the species in the same order as the counts. Each species makes exactly its count of children: its elite copied unchanged (counts as one child), and the rest by **crossover of two survivors + mutate** (\~75%) or **copy one + mutate** (\~25%). All children go into **one new population list**.

Then the new population goes back to step 1.

### Why this order

Each step needs something the step before produced:

| Step | Needs | Why it goes here |
| --- | --- | --- |
| Group | everyone’s fitness (Run) | Sharing divides by species size, so species must be this generation’s groups, not last generation’s. |
| Pick reps | the new groups | A representative must be a current member, so next generation compares against a recent genome. Random (not the best) keeps it typical of the species. |
| Remove stale | the groups + their history | A dead-end species shouldn’t receive any children, so it goes before the split. |
| Share + split | the surviving species | Counts are based on the **whole** species, before anyone is cut. |
| Cut | the counts are already fixed | Cutting decides only **who may be a parent**, not how many children the species gets. |
| Breed | survivors + counts | Needs both. The dictionary is reset **once for the whole generation**, before any species breeds, so the same new connection appearing in two different species this generation gets the **same** innovation number. Resetting it per species would give them different numbers. |

**Worked example** with a population of 10, after Run:

1. **Group:** S1 gets 6 genomes, S2 gets 3, and a new species S3 gets 1.
2. **Reps:** each picks a random member as its representative.
3. **Stale:** S2 hasn’t improved in 15 generations and doesn’t hold the best genome, so it is removed. S1 and S3 remain.
4. **Share + split:** S1’s total adjusted fitness is 50 and S3’s is 30. S1 gets 10 × 50/80 = 6.25 and S3 gets 3.75; after rounding so they add up to 10, S1 gets **6** children and S3 gets **4**.
5. **Cut:** S1 keeps its top 3 as parents. S3 has only 1 member, so it keeps it.
6. **Breed:** reset the dictionary once. S1 makes 6 children (its elite + 5 bred from its 3 survivors). S3 makes 4 (its elite + 3 copied from its one member and mutated, since crossover needs two). The new population has 6 + 4 = **10** genomes.

### The same loop in code shape

This is a **sketch, not real code**. It shows the **order** things happen in a generation; each function name is something you’ll build.

```python
pop = [minimal_genome() for _ in range(300)]
species = []                                          # starts empty
for gen in range(MAX_GENS):
    for g in pop:
        g.fitness = play(g)                           # 1. Run
    species = speciate(pop, species, threshold)       # 2. Group
    for s in species:
        s.representative = random.choice(s.members)   # 3. Reps
    species = remove_stale(species, stale_limit)      # 4. Stale
    counts = allocate_offspring(species, len(pop))    # 5. Share + split
    cut(species)                                      # 6. Cut
    tracker.new_generation()                          # 7. Breed: reset ONCE
    pop = []
    for s, n in zip(species, counts):                 #    same order as counts
        pop += breed_species(s, n)                    #    elite + (n - 1) children
```

| Line | What it means | Part |
| --- | --- | --- |
| `pop = [minimal_genome() ...]` | Make 300 tiny starting genomes | 2 |
| `species = []` | No species yet; the first Group step creates them | 5 |
| `g.fitness = play(g)` | Run: each genome plays (XOR first, then Mario) and gets a score | 1 |
| `speciate(pop, species, threshold)` | Group: sort every genome into species, using δ | 5 |
| `random.choice(s.members)` | Reps: pick each species’ representative for next generation | 5 |
| `remove_stale(species, stale_limit)` | Stale: drop species stuck for \~15 generations | 5 |
| `allocate_offspring(species, len(pop))` | Share + split: how many children each species gets | 5 |
| `cut(species)` | Cut: remove the bottom half of each species | 5 |
| `tracker.new_generation()` | Reset the innovation dictionary, once per generation | 4 |
| `zip(species, counts)` | Pair each species with its own count | — |
| `breed_species(s, n)` | Make n children: elite copy + crossover/copy, each mutated | 3, 4 |

The whole of NEAT is this loop. Everything in Parts 1–5 is one of these function calls.

### What to watch while it runs

This is also how you’ll spot bugs:

- **Best and average fitness** should trend upward.
- **Number of species** should be a few to a few dozen. If it’s always 1, the δ threshold is too high. If it’s close to 300, the threshold is too low.
- **Genome size** should grow **slowly**.
- **XOR test:** before Mario, run NEAT on XOR (4 input cases); stop when the best genome gets all 4 right. If NEAT can’t solve XOR, it won’t play Mario.

### Some questions

**The species count keeps slowly climbing. Is the threshold too low?** Probably not. A gradual climb usually means δ is inflating as genomes grow, for example because N = 1 is still used after genomes pass about 20 genes. Raising δt would only hide the bug.

**Lots of species with only 1–3 members, and best fitness stays flat?** Selection is broken: species are too small to breed properly. Check δ and the threshold.

**How can I check the innovation dictionary works?** Across the whole population, map each `(in, out)` pair to the set of innovation numbers it has. More than one number for the same pair in a generation means the dictionary isn’t being used.

## After reading: tutor session and paper

Once you’ve read Parts 1–6, check your understanding with a Socratic tutor on ChatGPT (the free plan works), then read the key parts of the NEAT paper.

### 1. Socratic tutor on ChatGPT (60–90 minutes)

The tutor mostly asks you questions (“predict what happens”, “find the flaw”) and only explains when you’re stuck. It finds the gaps between “I followed along” and “I can do it”.

1. Open a new ChatGPT chat.
2. Paste the `SKILL.md` file I’ve shared with you as your first message.
3. Then paste this:

```
Tutor me on NEAT (Stanley & Miikkulainen 2002). I've read a primer already.
Subskills, only these 6:
1. genome encoding (node + connection genes)
2. innovation numbers / competing conventions problem
3. crossover alignment (matching, disjoint, excess) and inheritance rules
4. mutations, especially why add-node uses weights 1.0 and the old weight
5. speciation: compatibility distance δ, threshold, fitness sharing
6. one full generation loop, and how to spot bugs from fitness/species curves
Time box: 90 minutes. Target level 3/5. Prefer "find the flaw" and
"predict what happens" questions.
```

4. **If the chat gets too long**, type `save state`, copy the block it gives you, start a new chat, paste the `SKILL.md` again, then type `resume from:` followed by the block.
5. **When it ends, submit its end-of-session output to me:** the final skill map, your misconceptions and your weakest areas.

### 2. The NEAT paper (about 20 minutes)

Kenneth O. Stanley and Risto Miikkulainen (2002), *“Evolving Neural Networks through Augmenting Topologies”*, Evolutionary Computation 10(2). It’s free online: search the title with “pdf”.

Read only these, in Section 3:

- **Figure 2:** what a genome looks like (Part 2)
- **Figure 3:** the add-connection and add-node mutations (Part 3)
- **Figure 4:** lining up two genomes by innovation number for crossover (Part 4)
- **The compatibility distance formula δ** (Part 5)

After this primer and the tutor, these should read easily. Skip Section 4 onwards (the experiments).
