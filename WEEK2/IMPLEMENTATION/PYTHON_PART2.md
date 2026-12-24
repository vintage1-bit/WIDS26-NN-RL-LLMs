# Week 2 — Python Part 2: The Syntax NEAT Needs 🐍

Week 1 gave you variables, functions, `if`, loops, lists, basic dicts, slicing, f-strings and basic `random`. Our NEAT code needs more. This page covers **only what the `neat/` code uses**, in the order you should learn it.

**Time:** about 3 hours. Part 0 is a 10-minute setup, Part A (~2 h) is a must. Part B (~1 h) is "recognise it when you see it".

**How to use this page:** open a file `practice.py` in VS Code, **type** each example yourself (don't copy-paste) and run it with `python practice.py`. Every section ends with a ✅ **Check**. Do it before moving on.

---

# Part 0 — Setup for Week 2 (~10 min) ⚙️

Do this once, before anything else. It installs the packages this week needs (like **pytest**, for running tests).

In your terminal (Ubuntu on Windows, Terminal on Mac):

```bash
cd ~/WIDS26-NN-RL-LLMs
git pull                              # first sync your fork on GitHub (Sync fork → Update branch)
sudo apt install -y python3-venv      # Windows/WSL only. Mac users skip this line
python -m venv .venv                  # Mac: python3 -m venv .venv
source .venv/bin/activate
pip install pytest
```

You should now see `(.venv)` at the start of your prompt. ✅

Check it worked:
```bash
pytest --version
```

**What's a `.venv`?** A private folder of Python packages just for this project. On WSL's Ubuntu, a plain `pip install` outside one fails with an "externally managed environment" error. The `.venv` avoids that, and it works the same on Mac.

> **Every time you open a new terminal** for this project, run this first:
> ```bash
> cd ~/WIDS26-NN-RL-LLMs
> source .venv/bin/activate
> ```
> No `(.venv)` in your prompt means `pytest` and the other packages won't be found.

**VS Code:** press `Ctrl + Shift + P` (Mac: `Cmd + Shift + P`), choose **Python: Select Interpreter**, and pick the one with `.venv` in its path. Then VS Code's ▶ button and its terminal use the same packages.

---

# Part A — Must know (used everywhere in `neat/`)

## 1. Classes (~40 min) ⭐ most important

A **class** bundles related data, and the functions that work on it, into one thing. Every gene, genome and species in NEAT is an object made from a class.

**Read:** [CS50P — Lecture 8: Object-Oriented Programming](https://cs50.harvard.edu/python/2022/weeks/8/) notes, up to and including **methods**, and the part on **class methods**. Skip `@property`, inheritance and operator overloading.

### The pattern

```python
class Species:
    def __init__(self, species_id):
        # __init__ runs when you create a Species.
        # self is "this particular species".
        self.id = species_id
        self.members = []
        self.best_fitness = 0

    def add(self, genome_name):
        # A method: a function that belongs to the object.
        self.members.append(genome_name)

    def size(self):
        return len(self.members)


s = Species(1)          # create an object
s.add("g1")             # call a method (don't pass self!)
s.add("g2")
print(s.size())         # 2
print(s.members)        # ['g1', 'g2']
```

- Every method's first parameter is `self`, but you **don't pass it**: `s.add("g1")`, not `s.add(s, "g1")`.
- `self.x = ...` changes **that** object only.

### Attributes that count up

Objects often keep a counter that hands out new IDs:

```python
class Tracker:
    def __init__(self):
        self.next_node_id = 0

    def new_node(self):
        node_id = self.next_node_id
        self.next_node_id += 1        # same as: self.next_node_id = self.next_node_id + 1
        return node_id


t = Tracker()
print(t.new_node(), t.new_node(), t.new_node())   # 0 1 2
```

### `@dataclass`: Python writes `__init__` for you

For small classes that mostly just **hold data** (like genes), `@dataclass` saves typing:

```python
from dataclasses import dataclass

@dataclass
class NodeGene:
    node_id: int
    kind: str          # "input", "hidden" or "output"
    bias: float = 0.0  # default value


n = NodeGene(3, "hidden")
print(n)               # NodeGene(node_id=3, kind='hidden', bias=0.0)
print(n.kind)          # hidden
```

That's the same as writing `__init__(self, node_id, kind, bias=0.0)` with three `self.x = x` lines. You also get a readable `print` for free.

### `@classmethod` and `cls`: another way to build an object

Sometimes you want a **named shortcut** for creating objects in a common setup. A class method gets the **class itself** (`cls`) instead of an object (`self`):

```python
class Genome:
    def __init__(self, nodes):
        self.nodes = nodes

    @classmethod
    def minimal(cls, num_inputs, num_outputs):
        # build the simplest possible genome: just inputs and outputs
        nodes = []
        for i in range(num_inputs + num_outputs):
            nodes.append(i)
        return cls(nodes)          # cls(...) is the same as Genome(...)


g = Genome.minimal(2, 1)           # called on the CLASS, not an object
print(g.nodes)                     # [0, 1, 2]
```

✅ **Check:** write a `@dataclass` called `ConnGene` with `in_node`, `out_node`, `weight`, `innovation` and `enabled: bool = True`. Create one and print it.

---

## 2. References and copying (~20 min) ⚠️ don't skip

This causes the nastiest NEAT bug. Run this:

```python
parent = Species(1)
parent.add("g1")

child = parent          # looks like a copy... it isn't
child.add("g2")

print(parent.members)   # ['g1', 'g2']  ← the parent changed too!
```

`b = a` **doesn't copy**. It gives the same object a second name, so a change through either name shows up in both.

That's why our NEAT code has `.copy()` methods. A child genome must get its **own** genes, or mutating the child secretly mutates the parent. Nothing crashes, and evolution just quietly stops working.

```python
import copy

parent = Species(1)
parent.add("g1")

child = copy.deepcopy(parent)   # a real, fully separate copy
child.add("g2")

print(parent.members)   # ['g1']           ✅ untouched
print(child.members)    # ['g1', 'g2']
```

In `neat/`, `conn.copy()` and `Genome.copy()` do this job.

### In place vs. returns a new one

Watch for **which kind** a function is:

```python
nums = [3, 1, 2]

nums.sort()             # IN PLACE: changes nums, returns None
print(nums)             # [1, 2, 3]

nums = [3, 1, 2]
new = sorted(nums)      # RETURNS A NEW list, nums unchanged
print(nums, new)        # [3, 1, 2] [1, 2, 3]
```

In our code, some functions change the object they're given (e.g. **cutting** a species down to its best members), while others build and return a brand-new object (e.g. **crossover** returns a new child genome). Read the docstring to see which.

> Classic mistake: `nums = nums.sort()` sets `nums` to `None`.

✅ **Check:** make a `ConnGene`, do `c2 = c1`, set `c2.enabled = False` and print `c1.enabled`. Repeat with `c2 = copy.deepcopy(c1)`. Explain the difference in one sentence.

---

## 3. Data structures (~30 min)

### Tuples and unpacking

A **tuple** is like a list in round brackets that can't be changed. A function can **return several values** as a tuple, and you can **unpack** them into separate names in one line:

```python
def get_split():
    return 5, 12, 13            # returns the tuple (5, 12, 13)

new_node_id, innov_in, innov_out = get_split()
print(new_node_id, innov_in, innov_out)     # 5 12 13
```

### Tuples as dict keys

Lists can't be dict keys, but tuples can. NEAT uses `(in_node, out_node)` as a key to remember which innovation number a connection got:

```python
conn_innovations = {}
conn_innovations[(3, 7)] = 1
conn_innovations[(2, 7)] = 2

print(conn_innovations[(3, 7)])    # 1
print((3, 7) in conn_innovations)  # True
```

### Dict methods

```python
genes = {1: "a", 2: "b", 5: "c"}

for innov, gene in genes.items():   # key AND value together
    print(innov, gene)

print(list(genes.values()))         # ['a', 'b', 'c']
print(genes.get(9, "missing"))      # 'missing', no KeyError

groups = {}
groups.setdefault("species1", []).append("g1")   # create the list if needed, then append
groups.setdefault("species1", []).append("g2")
print(groups)                       # {'species1': ['g1', 'g2']}
```

`.setdefault(k, []).append(x)` means "if `k` isn't there yet, start it with an empty list, then append `x`". It's handy for grouping.

### Sets

A **set** holds unique items with no order, and it's fast to check `in`. In NEAT, sets of innovation numbers let you compare two genomes:

```python
A = {1, 2, 3, 5}
B = {1, 2, 4}

A.add(6)
print(A | B)     # union: in either    → {1, 2, 3, 4, 5, 6}
print(A & B)     # intersection: in both → {1, 2}
print(A - B)     # in A but not B      → {3, 5, 6}

empty = set()    # NOT {} — that makes an empty dict!
```

### `deque` as a queue

A `deque` ("deck") is a list that's fast to take items off the **front**. It's used for "visit everything reachable" searches, like checking whether a new connection would create a loop:

```python
from collections import deque

q = deque([0])            # start at node 0
seen = {0}
edges = {0: [1, 2], 1: [3], 2: [3], 3: []}

while q:                  # while the queue isn't empty
    node = q.popleft()    # take from the front
    print("visit", node)
    for nxt in edges[node]:
        if nxt not in seen:
            seen.add(nxt)
            q.append(nxt)
```

✅ **Check:** given `A = {1, 2, 3, 4}` (genome A's innovation numbers) and `B = {1, 2, 5}`, use set operations to print the genes they **share**, and the genes **only A has**.

---

## 4. Compact syntax (~30 min)

These are shortcuts. You can always write the long version, but you need to **read** these in our code.

### Comprehensions

A one-line way to build a list, set or dict from a loop:

```python
nums = [1, 2, 3, 4, 5, 6]

evens = [n for n in nums if n % 2 == 0]       # list → [2, 4, 6]
squares = {n * n for n in nums}               # set
double = {n: n * 2 for n in nums}             # dict → {1: 2, 2: 4, ...}
```

Read `[s for s in species_list if s.members]` as: "every `s` in `species_list`, **keeping only** those whose `members` isn't empty". The long version is:

```python
result = []
for s in species_list:
    if s.members:
        result.append(s)
```

### One-line if/else

```python
fitness = 7
label = "good" if fitness > 5 else "bad"      # x = a if cond else b
```

### `lambda` with `key=`

A `lambda` is a tiny one-line function. With `sorted` it says **what to sort by**:

```python
class G:
    def __init__(self, name, fitness):
        self.name = name
        self.fitness = fitness

members = [G("a", 3), G("b", 9), G("c", 5)]

ranked = sorted(members, key=lambda m: m.fitness, reverse=True)
print([m.name for m in ranked])               # ['b', 'c', 'a']

best = max(members, key=lambda m: m.fitness)  # max/min take key= too
```

`key=lambda m: m.fitness` means "for each `m`, compare using `m.fitness`".

### `zip`: walk two lists side by side

```python
input_nodes = [0, 1, 2]
inputs = [0.5, -1.0, 1.0]

for n, x in zip(input_nodes, inputs):
    print(f"node {n} gets value {x}")
```

### Truthiness

Empty things count as `False`, and non-empty things count as `True`:

```python
q = []
if not q:
    print("queue is empty")      # runs

possible = [3, 4]
if possible:
    print("we have options")     # runs
```

So `while q:` means "while the queue isn't empty", and `if not possible:` means "if the list is empty".

✅ **Check:** from `members` above, use **one comprehension** to make a list of the names of members with fitness above 4. Then rewrite it as a normal loop.

---

# Part B — You'll also see these (~1 hour)

Learn to **recognise** these. You don't need to master them yet.

## 5. Type hints

```python
def size(g: Genome) -> int:           # g should be a Genome; returns an int
    ...

genomes: list[Genome] = []
nodes: dict[int, NodeGene] = {}
```

They're **labels for humans** (and VS Code). Python doesn't enforce them: the code runs the same without them.

## 6. Default, keyword and `**` arguments

```python
def mutate(g, p_perturb: float = 0.9, enable=True):
    ...

mutate(g)                          # uses the defaults
mutate(g, p_perturb=0.5)           # keyword argument: name it explicitly
```

`**kwargs` **collects** any extra keyword arguments into a dict and can **pass them on**:

```python
def distance(a, b, c1=1.0, c2=1.0, c3=0.4):
    return c1 + c2 + c3

def speciate(population, **coeffs):
    print(coeffs)                   # {'c1': 2.0}
    return distance(1, 2, **coeffs) # passes c1=2.0 on to distance

speciate([], c1=2.0)
```

## 7. Your own modules and `__init__.py`

A `.py` file is a **module**, and a folder of them is a **package**. That's how `neat/` is split up:

```text
WEEK2/
└── IMPLEMENTATION/        ← run your code and tests from HERE
    └── neat/
        ├── __init__.py    # marks neat/ as a package (can be empty)
        ├── genes.py
        └── genome.py
```

```python
from neat.genes import NodeGene    # "from the file neat/genes.py, take NodeGene"
```

Run your code from the folder **containing** `neat/`, which is `WEEK2/IMPLEMENTATION`, or the import won't be found:
```bash
cd ~/WIDS26-NN-RL-LLMs/WEEK2/IMPLEMENTATION
```

## 8. `raise`: stop with an error on purpose

```python
def set_weight(w):
    if w > 100:
        raise ValueError("weight is way too big")

def activate(x):
    raise NotImplementedError    # "this function isn't written yet"
```

## 9. Seeded randomness

A **seed** makes "random" numbers repeat exactly. That's very useful for debugging, because you can rerun the exact same evolution:

```python
import random

rng = random.Random(42)            # its own random generator, seed 42
print(rng.uniform(-1, 1))          # same number every time you run this
print(rng.choice(["a", "b", "c"]))
print(rng.random())
```

## 10. `math`

```python
import math

math.exp(1)      # 2.718... (used in sigmoid: 1 / (1 + math.exp(-x)))
math.floor(2.7)  # 2  (round down)
math.ceil(2.1)   # 3  (round up)
```

## 11. Reading pytest tests

Our tests use **pytest** (you installed it in Part 0). With `(.venv)` active, run the tests from `WEEK2/IMPLEMENTATION`:

```bash
cd ~/WIDS26-NN-RL-LLMs/WEEK2/IMPLEMENTATION
pytest
```

What you'll see inside test files:

```python
import pytest

@pytest.fixture
def small_genome():
    # a fixture builds something many tests reuse;
    # a test asks for it by having a parameter with the same name
    return Genome.minimal(2, 1)

def test_size(small_genome):
    assert len(small_genome.nodes) == 3          # fails if not true

def test_sigmoid():
    assert sigmoid(0) == pytest.approx(0.5)      # "equal, allowing tiny float errors"

def test_bad_weight():
    with pytest.raises(ValueError):              # passes only if a ValueError happens
        set_weight(1000)
```

---

## Done? Final check ✅

Without looking back, you should be able to:

1. Write a class with `__init__` and a method, and a `@dataclass`.
2. Explain why `child = parent` is a bug, and fix it.
3. Say whether `list.sort()` and `sorted()` change the list in place or return a new one.
4. Unpack a function's 3 return values in one line.
5. Use a dict with tuple keys, `.items()`, `.get()` and `.setdefault()`.
6. Find what two sets share and what only one has.
7. Read `[s for s in species if s.members]` aloud in plain English.
8. Sort objects by an attribute with `key=lambda ...`.

If you can do all eight, you're ready for the NEAT primer. 🎉

**Stuck?** Paste your code into [Python Tutor](https://pythontutor.com/). It draws arrows from names to objects, which makes Section 2 click.