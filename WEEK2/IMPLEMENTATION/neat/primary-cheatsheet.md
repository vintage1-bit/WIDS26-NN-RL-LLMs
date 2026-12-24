# Python syntax used in `neat/`

Everything here appears in the NEAT code. "Seen in" says where to look.
The Python blocks run in order: copy them into a `.py` file and wrap a line in `print(...)` to see its value.
**(new)** = not explained in `python_cheatsheet.md` or `cheatsheet2.md`.

---

## 1. Classes

### Normal class
```python
class Species:
    """A group of similar genomes."""        # docstring: describes the class

    def __init__(self, representative):      # constructor, runs on Species(...)
        self.representative = representative # self.x = a field of this object
        self.members = []
        self.staleness = 0

    def size(self):                          # method: first parameter is self
        return len(self.members)

s = Species("rep")      # no `new`; don't pass self
s.staleness += 1        # read or change a field
s.size()                # -> 0
```
Seen in: `species.py`, `innovation.py`, `genome.py`

### `@dataclass` (new)
Writes `__init__`, printing and `==` for you. Best for classes that mostly hold data.
```python
from dataclasses import dataclass

@dataclass
class NodeGene:
    id: int
    type: str

n = NodeGene(3, "hidden")     # arguments go in the order the fields are listed
n.type                        # -> 'hidden'
n == NodeGene(3, "hidden")    # -> True (compares values; a normal class would say False)
```
Seen in: `genes.py`

### `@classmethod` (new)
Called on the class, not on an object. Used as a second way to build one.
```python
class Genome:
    def __init__(self):
        self.nodes = {}
        self.fitness = 0.0

    @classmethod
    def minimal(cls, num_inputs):     # cls = the class itself
        genome = cls()                # same as Genome()
        for i in range(num_inputs):
            genome.nodes[i] = NodeGene(i, "input")
        return genome

g = Genome.minimal(3)
len(g.nodes)                  # -> 3
```
Seen in: `Genome.minimal` in `genome.py`

---

## 2. Functions

```python
def nudge(weight: float, step: float = 0.1) -> float:   # step has a default
    return weight + step

nudge(1.0)               # uses step = 0.1
nudge(1.0, step=0.5)     # keyword argument: name it when calling -> 1.5
```

### Type hints
Notes for the reader. Python does **not** check them.
```python
nodes: dict[int, NodeGene] = {}                # key type, value type
splits: dict[int, tuple[int, int, int]] = {}   # value is a tuple of 3 ints
def pick(xs: list[int]) -> None: ...           # -> None = returns nothing
def copy_it(g) -> "Genome": ...                # quotes: class may not be fully defined yet
```

### `**coeffs`: pass extra keyword arguments along (new)
```python
def dist(a, b, c1=1.0, c3=0.4):
    return c1 * a + c3 * b

def group(a, b, threshold=3.0, **coeffs):   # extra keywords land in a dict
    return dist(a, b, **coeffs) < threshold # ** unpacks the dict into keywords

group(1, 1, c1=5.0)      # coeffs = {"c1": 5.0} -> False
```
Seen in: `speciate` in `species.py`

### Returning several values
```python
def two():
    return (1, 2)
a, b = two()             # unpack
_, b = two()             # _ = "I don't need this one"
```

---

## 3. Same object or a copy?

The most important idea in the mutation and crossover code.
```python
a = NodeGene(1, "input")
b = a                             # SAME object
b.type = "hidden"
a.type                            # -> 'hidden'  (a changed too!)

c = NodeGene(a.id, a.type)        # new object
c.type = "output"
a.type                            # -> 'hidden'  (a is safe)
a is b                            # -> True   same object?
a is c                            # -> False
```
- Passing an object to a function passes the same object, so the function can change it: `mutate_weights`, `cut`.
- Copying a list or dict (`.copy()`) does **not** copy the objects inside it. That is why `Genome.copy()` copies each gene.

---

## 4. Tuple, dict, set, deque, list

| | make empty | order? | use it for |
|---|---|---|---|
| list | `[]` | yes | members, children |
| tuple | `()` | yes, can't change | pairs, dict keys |
| dict | `{}` | insertion order | id -> gene |
| set | `set()` | no | "have I seen this?" |
| deque | `deque()` | yes | BFS queue |

### dict
```python
conns = {(0, 3): 10, (1, 3): 11}   # tuple as key
conns[(0, 3)]                      # -> 10
(2, 3) in conns                    # -> False   checks KEYS
conns.get((2, 3), -1)              # -> -1      default instead of KeyError
conns[(2, 3)] = 12                 # insert or overwrite

for k in conns: pass               # keys
for v in conns.values(): pass      # values
for k, v in conns.items(): pass    # both

max(conns.values())                # -> 12
max(conns)                         # -> (2, 3)  largest KEY
set(conns)                         # set of the keys
```

### Adjacency list with `setdefault`
```python
adj = {}
for u, v in [(0, 3), (0, 4), (1, 3)]:
    adj.setdefault(u, []).append(v)     # make [] if u is missing, then append
adj                                     # -> {0: [3, 4], 1: [3]}
adj.get(9, [])                          # -> []  safe to loop over
```
Seen in: `would_create_cycle`, `activate`

### set
```python
A = {1, 2, 3}
B = {3, 4}
A | B      # -> {1, 2, 3, 4}   union
A & B      # -> {3}            matching genes
A - B      # -> {1, 2}         only in A
A.add(9)
```
Seen in: `crossover`, `distance` (`|`)

### deque and BFS
```python
from collections import deque

q = deque([0])            # deque() for empty; the brackets () are required
seen = {0}
while q:                  # an empty deque counts as False
    u = q.popleft()
    for v in adj.get(u, []):
        if v in seen: continue
        seen.add(v)
        q.append(v)
seen                      # -> {0, 3, 4}
```

### list
```python
xs = [5, 2, 9, 1]
xs[:2]                    # -> [5, 2]   first two
xs.remove(9)              # removes by VALUE
xs.pop(0)                 # -> 5        removes by INDEX and returns it
xs.extend([7, 8])         # add every item
xs.append(6)              # add one item
len(xs), min(xs), max(xs), sum(xs)   # -> (5, 1, 8, 24)
max(3, 8)                 # -> 8        also works on separate values
xs.clear()                # empty it in place (dicts and sets too)
[0] * 3                   # -> [0, 0, 0]
list(range(4, 7))         # -> [4, 5, 6]
```

---

## 5. Comprehensions

Pattern: `[ what  for item in things  if condition ]`
```python
nodes = {0: NodeGene(0, "input"), 1: NodeGene(1, "bias"), 2: NodeGene(2, "output")}

[n.id for n in nodes.values() if n.type == "input"]      # list -> [0]
{n.type for n in nodes.values()}                         # set
{i: 0.0 for i in nodes}                                  # dict -> {0: 0.0, 1: 0.0, 2: 0.0}
{i: NodeGene(n.id, n.type) for i, n in nodes.items()}    # dict of copies
[(x, y) for x in [1, 2] for y in [3, 4]]                 # nested -> 4 pairs
sorted(i for i, n in nodes.items() if n.type != "bias")  # no brackets inside a call
```
A comprehension is a loop in one line. The first one means:
```python
out = []
for n in nodes.values():
    if n.type == "input":
        out.append(n.id)
```

---

## 6. Sorting and `lambda`

`lambda m: m[1]` is a small nameless function: takes `m`, returns `m[1]`.
```python
members = [("a", 5), ("b", 9), ("c", 5)]

sorted(members, key=lambda m: m[1], reverse=True)   # biggest first
sorted(members, key=lambda m: (-m[1], m[0]))        # biggest first, ties A->Z
max(members, key=lambda m: m[1])                    # -> ('b', 9)
```
- `sorted(x)` returns a **new** list. Save it: `x = sorted(x)`.
- `x.sort()` changes `x` and returns `None`.

Seen in: `cut` and `allocate_offspring` in `population.py`

---

## 7. Conditions and loops

```python
x, y = 3, 8
big = x if x > y else y                        # one-line if/else
fit, weak = (x, y) if x >= y else (y, x)       # pick two at once

if not []: pass            # empty list / dict / set / deque, 0 and None count as False
if 5 not in [1, 2]: pass

if x > y and x > 0:        # and / or / not  (not && || !)
    pass
elif x == y or x != 3:     # checked only if the first was False
    pass
else:                      # none of the above
    pass

while True:                # loop until break or return
    x += 1
    if x > 5: break

for i, w in zip([0, 1], [0.5, 0.7]): pass      # two lists side by side
for i, w in enumerate([0.5, 0.7]): pass        # index + value, instead of i += 1

for v in [1, 2, 3]:
    if v == 1: continue    # skip to the next one
    if v == 2: break       # leave the loop
```

---

## 8. Random, math, errors, imports

```python
import math
import random

rng = random.Random(42)          # own generator: same seed = same results
rng.random()                     # 0 <= x < 1
rng.uniform(-2.0, 2.0)           # float in a range
rng.choice([1, 2, 3])            # one item; needs a list, not a set or dict
if rng.random() < 0.8: pass      # "80% of the time"

math.floor(3.7)                  # -> 3
math.ceil(5 / 2)                 # -> 3   half, rounded up
math.exp(-1)                     # e^-1
5 / 2, 5 // 2, 5 % 2             # -> (2.5, 2, 1)
abs(-3)                          # -> 3
```
```python
def activate(inputs):
    if len(inputs) != 3:
        raise ValueError("wrong number of inputs")   # stop with an error
```
`raise NotImplementedError` = "not written yet". Delete it once the function works.

```text
from neat.genes import NodeGene, ConnectionGene    # folder neat, file genes.py
from neat.mutation import (mutate_weights,
                           mutate_add_node)        # brackets allow several lines
```
The folder needs `__init__.py` (it can be empty). Run from the project root, not inside `neat/`.

---

## 9. Reading the tests (new)

```python
import pytest

@pytest.fixture
def tracker():                   # any test with a parameter named `tracker` gets this
    return {"next": 0}

def test_starts_at_zero(tracker):
    assert tracker["next"] == 0

def test_floats():
    assert 0.1 + 0.2 == pytest.approx(0.3)      # never compare floats with plain ==

def test_bad_input():
    with pytest.raises(ValueError):             # passes only if the error happens
        activate([1.0])

all(x > 0 for x in [1, 2])       # -> True   every one
any(x > 5 for x in [1, 2])       # -> False  at least one
```
```bash
python -m pytest -q                          # all tests
python -m pytest -q tests/test_species.py    # one file
```

---

## 10. Mistakes fixed in this code

All of these are already fixed in `neat/`. Watch for them next time.

| Where | It was | Now |
|---|---|---|
| `Genome.activate` | `sorted(input_nodes)` (result thrown away) | `input_nodes = sorted(input_nodes)` |
| `Genome.activate` | `q=deque` (the class, not a queue) | deleted; `q = deque(...)` is set later |
| `shared_fitness` | `sum=0` (hides built-in `sum`) | `total=0` |
| `distance` | `{x for x in g1.connections}` | `set(g1.connections)` |
| `mutate_add_node` | `if conn.enabled==True` | `if conn.enabled` |
| `population.py` | `;` at the end of a line | removed |
| `allocate_offspring` | `i=0` ... `i+=1` | `for i, s in enumerate(species_list):` |
| `next_generation` | `for i in range(len(species_list)):` | `for s, n in zip(species_list, counts):` |
| `breed_species` | unused `co_poss`, `copy_poss` | deleted |
| several files | `raise NotImplementedError` after `return` | deleted; it never ran |
| `breed_species` | crossover even with only 1 member | checks `len(species.members)>=2` first |
