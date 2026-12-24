# Python cheat sheet for the NEAT build

Syntax only, with C++ equivalents where they help.

---

## Basics
```python
x = 5                     # no type, no semicolon
if a == b and c != d:     # and / or / not  (not && || !)
    ...
elif x > 3:
    ...
else:
    ...
if cond: do_thing()       # one-line if: the colon is required

True, False, None         # capitalised
x += 1                    # no x++
a, b = b, a               # swap
```
Indentation is the block structure. Every `if/for/while/def/class` line ends with `:`.

## Loops
```python
for i in range(n):            # 0..n-1
for i in range(a, b):         # a..b-1
for x in some_list:           # range-for
for i, x in enumerate(lst):   # index + value
for a, b in zip(l1, l2):      # walk two lists together
while q:                      # while not empty
    ...
break / continue
```

## Functions, classes, methods
```python
def f(a: int, b: float = 0.5) -> bool:   # type hints are optional; b has a default
    return True

class Thing:
    def __init__(self, x):     # constructor
        self.x = x             # fields always go through self.
    def method(self, y):       # first param is always self
        return self.x + y
        self.other_method()    # calling another method also needs self.
```

## Errors
```python
raise ValueError("message")     # lowercase raise
```

---

## list (≈ vector)
```python
a = []                    # empty
a = [0] * n               # n zeros
a.append(x)               # push_back
a.pop()                   # pop_back (returns it)
a.pop(i)                  # remove index i
a.remove(x)               # remove first x (error if missing)
a[-1]                     # back()
len(a)                    # size()
x in a                    # contains (O(n))
sorted(a)                 # returns NEW sorted list
a.sort()                  # sorts in place
if not a:                 # empty check
```

## tuple (fixed, can't change)
```python
t = (1, 2)                # parentheses
a, b = t                  # unpack
```
Use a tuple for dict keys like `(in_node, out_node)`. Order is kept.

## set
```python
s = set()                 # empty: NOT {}
s = {1, 2, 3}             # with values (no order!)
s.add(x)
s.discard(x)              # no error if missing
x in s                    # O(1)
s1 & s2   s1 | s2   s1 - s2    # intersection / union / difference
```

## dict (≈ unordered_map)
```python
d = {}                    # empty dict
d[k] = v                  # insert / overwrite
d[k]                      # get (KeyError if missing)
d.get(k, default)         # get, or default if missing
k in d                    # key exists?
del d[k]                  # remove
d.clear()                 # empty it
d.keys() / d.values() / d.items()
for k, v in d.items():
d.setdefault(k, []).append(x)   # "list for k, create if missing", then append
```

## deque (queue)
```python
from collections import deque
q = deque()               # or deque([start])
q.append(x)               # push back
q.popleft()               # pop front
q.pop()                   # pop back (stack)
while q:
```

## Comprehensions (build a list/set/dict in one line)
```python
[x * 2 for x in a]                     # list
[x for x in a if x > 0]                # with filter
{x for x in a}                         # set
{k: 0.0 for k in keys}                 # dict
[n for n, node in d.items() if node.type == "input"]
```

## Useful built-ins
```python
len(x)   min(a)   max(a)   sum(a)   abs(x)
max(a, key=lambda g: g.fitness)        # max by a field
sorted(a, key=lambda g: g.fitness, reverse=True)
any(cond for x in a)   all(cond for x in a)
```

---

## random (use the `rng` passed in, not `random.`)
```python
rng.random()              # float in [0, 1)
rng.uniform(a, b)         # float in [a, b]
rng.choice(lst)           # one random element (needs a list, not a set/dict)
rng.randint(a, b)         # int in [a, b], both inclusive
rng.shuffle(lst)          # in place
if rng.random() < p:      # "with probability p"
```

## Objects and copies
```python
b = a                     # same object! changing b changes a
b = a.copy()              # new object (for genes/genomes use their .copy())
x is None                 # check for None
```

## math
```python
import math
math.exp(x)   math.sqrt(x)   math.inf
```

---

## Rounding, slicing, building lists
```python
import math
math.floor(3.7)  # 3      math.ceil(3.2)  # 4      int(3.7)  # 3 (cuts toward 0)
lst[:k]          # first k items          lst[k:]   # everything after the first k
lst[-1]          # last item              lst[::-1] # reversed copy
a.extend(b)      # add all items of b to a (a.append(b) adds b as ONE item)
x = a if cond else b                     # one-line if/else
```

## Sorting by more than one thing
```python
sorted(items, key=lambda p: (-p[0], p[1]))   # first by p[0] big->small, ties by p[1] small->large
lst.sort(key=lambda g: g.fitness, reverse=True)   # in place, best first
```
Tuples compare left to right: the 2nd value only matters when the 1st values are equal.

## Function vs method
```python
shared_fitness(s)      # plain function: the object goes in the brackets
s.members.clear()      # method: called ON the object with a dot
```
If it is written as `def f(x)` at the top level of a file, it is a function: `f(x)`.
If it is written inside a `class` with `self`, it is a method: `x.f()`.

## Same object or not
```python
a is b                 # same object?        a is not b
id(a)                  # identity number of an object
```

---

## Your project's functions (what exists, what to call)

**`neat/genes.py`**
```python
NodeGene(id, type)                                   # type: "input" "bias" "output" "hidden"
ConnectionGene(in_node, out_node, weight, enabled, innovation)
conn.copy()                                          # new ConnectionGene, same values
```

**`neat/innovation.py`** (one tracker for the whole population)
```python
tracker = InnovationTracker(num_inputs, num_outputs)
tracker.bias_id   tracker.output_ids   tracker.next_node_id   tracker.next_innovation
tracker.get_connection_innovation(in_node, out_node)      # -> int
tracker.get_split(conn_innovation, old_in, old_out)       # -> (new_node, innov_in, innov_out)
tracker.new_generation()                                  # clear the per-generation dicts
```

**`neat/genome.py`**
```python
g = Genome()                       # empty: g.nodes {}, g.connections {}, g.fitness 0.0
g = Genome.minimal(tracker, num_inputs, num_outputs)
g.copy()                           # deep copy
g.would_create_cycle(in_node, out_node)    # -> bool
g.activate(inputs)                 # -> list of output values
activation(x)                      # 2/(1+exp(-4.9x)) - 1
```

**`neat/mutation.py`** (all take `rng`)
```python
mutate_weights(genome, rng)
mutate_add_connection(genome, tracker, rng)      # -> bool
mutate_add_node(genome, tracker, rng)            # -> bool
mutate_enable_disable(genome, rng, enable=True)  # -> bool
```

**`neat/crossover.py`**
```python
crossover(parent1, parent2, rng)                 # -> new child Genome
```

**`neat/species.py`**
```python
Species(representative)           # .representative .members .best_fitness .staleness
distance(g1, g2)                  # -> δ
speciate(population, species_list, threshold)   # -> new species_list
shared_fitness(species)           # -> float   (a FUNCTION: shared_fitness(s), not s.shared_fitness())
```

**`neat/population.py`**
```python
mutate(genome, tracker, rng)      # given: applies the mutations with RATES
remove_stale(species_list)        # -> species_list
allocate_offspring(species_list, total)   # -> list of ints
cut(species_list)                 # in place
breed_species(species, n, tracker, rng)   # -> list of children
next_generation(population, species_list, tracker, rng)   # -> (new_population, species_list)
```

---

## Common mistakes you've hit
| wrong | right |
|---|---|
| `{a, b}` as a key | `(a, b)` |
| `Raise` / `true` | `raise` / `True` |
| `if x return y` | `if x: return y` |
| `for c in self.connections:` (gives keys) | `.values()` |
| `.value()` | `.values()` |
| `sorted(a)` alone (result thrown away) | `a = sorted(a)` |
| `q = deque` | `q = deque()` |
| `d[k]` for a key that may be missing | `d.get(k, default)` |
| calling a method without `self.` | `self.method()` |
| `conn.in` (`in` is a keyword) | `conn.in_node` |
| `.empty()` on a dict | `.clear()` |
| `x = {}` meant as a set | `x = set()` |
| `for s in Species:` (the class) | `for s in species_list:` |
| `s.shared_fitness()` | `shared_fitness(s)` |
| naming a variable `sum` / `max` / `list` | `total_shared` etc. (don't hide built-ins) |
| removing from a list while looping over it | build a new list: `[x for x in lst if keep(x)]` |
| `tracker.splits(...)` (that's the dict) | `tracker.get_split(...)` |
| code after `return` | delete it (never runs) |