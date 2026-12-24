# NEAT Minimal Hints — Docstrings per Function


## `crossover.py`

### `crossover`

```
Return a new child genome.

- Fitter parent: disjoint/excess genes come only from it.
- Equal fitness: disjoint/excess genes come from both parents.
- Matching genes (innovation in both): copy from a random parent.
- If a gene is disabled in either parent, the child's copy is disabled
  with probability p_disable, otherwise enabled.
- Never enable a gene if that would create a cycle in the child.
- Child fitness is 0. Parents are never changed.
```


## `genome.py`

### `Genome.minimal`

```
Create a genome with only the input, bias and output nodes the
tracker reserved, and no connections.
```

### `Genome.copy`

```
Return a deep copy: new node and connection gene objects, same
values. Mutating the copy must not affect the original.
```

### `Genome.would_create_cycle`

```
Return True if adding a connection in_node -> out_node would create
a cycle in the network graph. Considers enabled connections only.
Self-loops (in_node == out_node) count as cycles.
```

### `Genome.activate`

```
Run the network on inputs (bias = 1.0 added automatically).
Return output node values, ordered by output node id.
Raise ValueError if len(inputs) != number of input nodes.
```


## `innovation.py`

### `InnovationTracker`

```
Shared by the whole population: hands out node ids and innovation numbers.
```

### `InnovationTracker.get_connection_innovation`

```
Return the innovation number for a connection between in_node and out_node.

Within a generation, the same (in, out) pair always gets the same
innovation number; a new pair gets the next global number.
```

### `InnovationTracker.get_split`

```
Return (new_node_id, innov_in, innov_out) for splitting a connection.

Within a generation, splitting the same connection (identified by its
innovation number) always returns the same triple. innov_in is the
innovation for old_in -> new_node, innov_out for new_node -> old_out.
```

### `InnovationTracker.new_generation`

```
Clear the per-generation caches; global counters keep going.
```


## `mutation.py`

### `mutate_weights`

```
For every connection: with probability p_perturb nudge the weight by
a uniform amount in [-step, step]; otherwise replace it with a new
random weight in [-WEIGHT_RANGE, WEIGHT_RANGE].
```

### `mutate_add_connection`

```
Add one new enabled connection between a random valid pair, with a
random weight in [-WEIGHT_RANGE, WEIGHT_RANGE].
Valid: out is not input/bias, in is not output, the pair isn't already
connected (enabled or disabled), and it creates no cycle.
Return True if added, False if no valid pair exists.
```

### `mutate_add_node`

```
Split a random enabled connection in_node -> out_node:
disable it, add a hidden node, add in_node -> new (weight 1.0) and
new -> out_node (old weight). Use tracker.get_split for the ids.
Return False if there is no enabled connection.
```

### `mutate_enable_disable`

```
enable=True: enable a random disabled connection (skip ones that would
create a cycle). enable=False: disable a random enabled connection.
Return False if there is nothing to change.
```


## `population.py`

### `mutate`

```
GIVEN (already written). Each mutation happens independently with its probability.
```

### `remove_stale`

```
Update staleness, return the species that survive.

For each species: best = highest member fitness.
  - If best > species.best_fitness: set best_fitness = best, staleness = 0.
  - Otherwise: staleness += 1.
Keep a species if staleness < stale_limit.
ALWAYS keep the species that holds the best genome of the whole population,
even if it is stale.
```

### `allocate_offspring`

```
Split: how many children each species gets. Returns one int per species,
in the same order, summing to exactly `total`.

- Share of species i = total * shared_fitness(i) / sum of all shared fitness.
- Each species first gets floor(share).
- The children left over go one each to the species with the largest
  fractional part (share - floor). On a tie, the earlier species wins.
- If every shared fitness is 0, use equal shares: total / number of species
  (same floor + leftover rule).
```

### `cut`

```
Cut: in every species, sort members by fitness (best first) and keep
only the top half, rounded UP (6 -> 3, 5 -> 3, 1 -> 1). Changes species in place.
```

### `breed_species`

```
Breed: return exactly n new children from species.members
(members are already cut and sorted best first).

- If n == 0: return [].
- Child 1: an unchanged copy of the best member (members[0]). No mutation.
- Every other child:
    - if there are 2+ members and rng.random() < rates["p_crossover"]:
      crossover of two members picked with rng.choice (they may be the same one);
    - otherwise: a copy of one member picked with rng.choice;
    - then mutate(child, tracker, rng, rates).
- Children are new genomes with fitness 0. Members must not be changed.
-this means "every" new child should have fitness 0. Every.
```

### `next_generation`

```
One full generation step. Every genome in `population` already has its fitness (Run).
Returns (new_population, species_list). The new population has the same size.

Steps, in this order:
  1. Group: species_list = speciate(population, species_list, threshold)
  2. Reps:  each species' representative = rng.choice(its members)
  3. Stale: species_list = remove_stale(species_list, stale_limit)
  4. Share + Split: counts = allocate_offspring(species_list, len(population))
  5. Cut:   cut(species_list)
  6. Breed: tracker.new_generation() ONCE, then for each species (same order
            as counts) breed_species(species, its count, ...) and collect all
            children into one new list.
```


## `species.py`

### `Species`

```
A group of similar genomes.
```

### `distance`

```
Compatibility distance δ = c1*E/N + c2*D/N + c3*W.

E = excess genes, D = disjoint genes (count genes of BOTH genomes;
disabled genes count too). Excess = innovation higher than the other
genome's highest innovation (if the other has no genes, all are excess).
W = mean |weight difference| over matching genes (0 if none match).
N = gene count of the larger genome, but N = 1 if that is below 20.
```

### `speciate`

```
Put every genome into a species and return the new species list.

- Existing species keep their representative but start with no members.
- Each genome joins the FIRST species whose representative has
  distance < threshold (pass **coeffs on to distance).
- If none match, it starts a new species (it is the representative
  and first member). Later genomes can join that new species.
- Species left with no members are dropped.
```

### `shared_fitness`

```
Total shared fitness of a species: each member's fitness divided by
the species' size, summed.
```
