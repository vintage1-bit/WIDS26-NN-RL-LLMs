# Graphs from Zero 🕸️

Read this before the two TODOs in `neat/genome.py`:

| TODO | What you need | Parts |
|---|---|---|
| `would_create_cycle` | what a cycle is, how to walk through a graph | 1 to 5 |
| `activate` | visiting nodes in the right order | 1 to 3, then 6 and 7 |

You need no graph knowledge at all, just Week 1 Python (loops, lists, dictionaries).

**How to use it:** draw the graphs on paper as you go. Type out the code and run it. Do each ✋ question before opening the answer.

The examples use cities and clothes, not NEAT. Turning the ideas into NEAT code is your job.

---

## Part 1: What is a graph?

A graph is **dots joined by arrows**.

- A dot is called a **node**.
- An arrow is called an **edge**.

(This has nothing to do with x-y graphs from maths class.)

Example: one-way flights between cities.

```text
A ──► B ──► D
│           ▲
└───► C ────┘
```

There are 4 nodes (A, B, C, D) and 4 edges: `A→B`, `A→C`, `B→D`, `C→D`.

Direction matters. You can fly `A→B`, but there is no flight `B→A`. A graph with one-way arrows is called a **directed graph**.

### Your neural network is a graph

| Graph word | In NEAT |
|---|---|
| node | a neuron (`NodeGene`) |
| edge | a connection (`ConnectionGene`) |
| edge `u → v` | `in_node = u`, `out_node = v` |

One extra rule: a connection with `enabled = False` is switched off. **Treat it as if the arrow isn't there.**

✋ **Question:** connections are `0→4` (enabled), `4→3` (enabled), `1→4` (disabled). Which arrows do you draw?

<details><summary>Answer</summary>

Only `0→4` and `4→3`. The disabled one is not drawn.

</details>

---

## Part 2: Paths and cycles

A **path** is a trip that follows the arrows. In the flights graph, `A → B → D` is a path. We say D is **reachable** from A.

A is *not* reachable from D, because no arrow leaves D.

A **cycle** is a path that comes back to where it started:

```text
A ──► B
▲     │
│     ▼
└──── C
```

`A → B → C → A` is a cycle. You can go round forever.

The smallest cycle is a node with an arrow to itself, `A → A`. This is called a **self-loop**.

### Why are cycles a problem for us?

To calculate a neuron's value, you first need the values of the neurons that feed into it. In the cycle above:

- B needs A
- C needs B
- A needs C, which needs B, which needs A...

Nobody can go first, so the calculation never starts. That's why we refuse any connection that would make a cycle.

✋ **Question:** the edges are `A→B`, `B→C`, `A→C`. Is there a cycle?

<details><summary>Answer</summary>

No. There are two ways to get from A to C, but no way to come *back* to A. Two paths to the same place is not a cycle.

</details>

---

## Part 3: Storing a graph in Python

We often ask: **"I'm at this node. Where can I go next?"**

So we use a dictionary: each node → a list of the nodes its arrows point to. This is called an **adjacency list**. The nodes you can go to next are called **neighbours**.

```python
edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D")]

neighbours = {}
for start, end in edges:
    if start not in neighbours:
        neighbours[start] = []        # first arrow leaving this node
    neighbours[start].append(end)

print(neighbours)
# {'A': ['B', 'C'], 'B': ['D'], 'C': ['D']}
```

D is missing, because no arrow leaves D. So `neighbours["D"]` crashes with a `KeyError`. Use `.get` with a default instead:

```python
print(neighbours.get("A", []))   # ['B', 'C']
print(neighbours.get("D", []))   # []    nowhere to go, but no crash
```

✋ **Question:** what is the dictionary for the edges `X→Y`, `Y→Z`, `X→Z`?

<details><summary>Answer</summary>

`{'X': ['Y', 'Z'], 'Y': ['Z']}`

</details>

---

## Part 4: Walking through a graph (BFS)

**Goal:** start at one node and find every node you can reach.

Looking at a drawing, you can just see it. A computer sees one node at a time, so it needs a method.

### The idea

Keep two things:

1. A **to-do line**: nodes we've found but not explored yet.
2. A **seen** set: every node we've ever found, so we never add one twice.

Then:

1. Put the start node in the line, and mark it seen.
2. Take the node at the **front** of the line.
3. Look at each of its neighbours. If it's not seen, mark it seen and put it at the **back** of the line.
4. Repeat steps 2 and 3 until the line is empty.

This is called **breadth-first search**, or **BFS**.

### By hand

Same flights graph, starting at A:

| Step | Take out | Neighbours | Line after | Seen after |
|---|---|---|---|---|
| start | | | A | A |
| 1 | A | B, C (both new) | B, C | A, B, C |
| 2 | B | D (new) | C, D | A, B, C, D |
| 3 | C | D (already seen, skip) | D | A, B, C, D |
| 4 | D | none | empty | A, B, C, D |

The line is empty, so we stop. From A you can reach B, C and D.

### Queue: the to-do line in Python

A line where you join at the back and leave from the front is called a **queue**. Python has one called `deque` (say "deck"):

```python
from collections import deque

line = deque()
line.append("first")      # join at the back
line.append("second")
print(line.popleft())     # first     (leaves from the front)
print(len(line))          # 1
```

`while line:` means "while the line is not empty".

### BFS in code

```python
from collections import deque

def explore(neighbours, start):
    line = deque()
    line.append(start)
    seen = {start}                              # a set with one item

    while line:
        node = line.popleft()
        print("visiting", node)
        for nxt in neighbours.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                line.append(nxt)

    return seen

flights = {"A": ["B", "C"], "B": ["D"], "C": ["D"]}
explore(flights, "A")     # visits A, B, C, D
explore(flights, "B")     # visits B, D
```

### Why do we need `seen`?

Without it, a graph with a cycle keeps you going round forever: A, B, C, A, B, C... With `seen`, each node joins the line only once, so BFS always finishes.

✋ **Question:** the graph is `{"P": ["Q"], "Q": ["R"], "S": ["P"]}`. Which nodes does `explore(graph, "P")` visit?

<details><summary>Answer</summary>

P, Q, R. Not S: the arrow goes `S→P`, and you can't travel along it backwards.

</details>

---

## Part 5: Would a new edge create a cycle?

This is what `would_create_cycle` must answer. The graph has no cycle right now. Someone wants to add **one** new arrow. Is it safe?

Say we have `A → B → C`.

**Try adding `C → A`:**

```text
A ──► B ──► C
▲           ┊
└┄┄┄ new ┄┄┄┘
```

This makes a cycle: `A → B → C → A`. ❌

**Try adding `A → C`:**

```text
A ──► B ──► C
┊           ▲
└┄┄┄ new ┄┄┄┘
```

No way back to A, so no cycle. ✅

### Find the rule

Any new cycle must use the new arrow, because there was no cycle before it. Imagine you have just travelled along the new arrow `u → v`. You are now standing at `v`.

✋ **Question:** to complete a cycle, where must you get to from `v`, using only the *old* arrows?

<details><summary>Answer</summary>

Back to `u`. So the rule is:

> Adding `u → v` creates a cycle **exactly when `u` is already reachable from `v`.**

Check it: adding `C → A`, can A already reach C? Yes, so it's a cycle. Adding `A → C`, can C already reach A? No, so it's safe.

</details>

✋ **Question:** the edges are `1→2`, `2→3`, `4→3`. Which of these new edges are safe: `3→1`, `1→4`, `3→4`, `2→2`?

<details><summary>Answer</summary>

- `3→1`: cycle. 1 already reaches 3 (`1→2→3`).
- `1→4`: safe. From 4 you only reach 3.
- `3→4`: cycle. 4 already reaches 3.
- `2→2`: cycle. It's a self-loop.

</details>

### Now write `would_create_cycle`

You have every piece. Before coding, answer these:

1. Where does your BFS **start**: `in_node` or `out_node`? (Most common mistake! Use the rule above.)
2. Which node are you **looking for**, and what do you return when you find it?
3. What do you return if the line runs out and you never found it?
4. Which connections must you skip when building `neighbours`?
5. What about self-loops?

`self.connections` is a dictionary, so loop over `self.connections.values()` to get the connections. Each one has `.in_node`, `.out_node` and `.enabled`.

---

## Part 6: Doing things in the right order

Now for `activate`. Forget networks for a moment and think about getting dressed:

```text
socks ────► shoes
              ▲
trousers ─────┤
   │
   └──────► belt
```

An arrow `u → v` means "**u must be done before v**". Shoes must wait for both socks and trousers.

One valid order is: socks, trousers, shoes, belt. An order where every arrow is respected is called a **topological order**. There can be more than one. It always exists if the graph has **no cycles**, which is why Part 5 mattered.

### How to find the order

For each node, count **how many arrows point into it**. That's how many things it's still waiting for:

| Node | Waiting for |
|---|---|
| socks | 0 |
| trousers | 0 |
| shoes | 2 |
| belt | 1 |

Then:

1. Put every node with count **0** in a line. They're ready now.
2. Take a node from the front. It's done.
3. For each node it points to, reduce that node's count by 1. If the count reaches **0**, it's ready, so add it to the line.
4. Repeat steps 2 and 3 until the line is empty.

By hand:

| Take out | Counts that change | Line after |
|---|---|---|
| (start) | | socks, trousers |
| socks | shoes 2 → 1 | trousers |
| trousers | shoes 1 → 0 ✅, belt 1 → 0 ✅ | shoes, belt |
| shoes | none | belt |
| belt | none | empty |

### In code

```python
from collections import deque

def find_order(nodes, edges):
    neighbours = {}
    waiting = {}
    for node in nodes:
        neighbours[node] = []
        waiting[node] = 0
    for start, end in edges:
        neighbours[start].append(end)
        waiting[end] += 1                 # one more arrow into `end`

    line = deque()
    for node in nodes:
        if waiting[node] == 0:
            line.append(node)

    order = []
    while line:
        node = line.popleft()
        order.append(node)
        for nxt in neighbours[node]:
            waiting[nxt] -= 1
            if waiting[nxt] == 0:
                line.append(nxt)
    return order

nodes = ["shoes", "belt", "socks", "trousers"]
edges = [("socks", "shoes"), ("trousers", "shoes"), ("trousers", "belt")]
print(find_order(nodes, edges))
# ['socks', 'trousers', 'shoes', 'belt']
```

It looks a lot like BFS. The difference is when a node joins the line:

- **BFS:** the first time we see it.
- **Here:** when *everything* it waits for is done.

✋ **Question:** the edges are `0→5`, `5→4`, `4→3`. What's the order? Would going by node number (0, 3, 4, 5) work?

<details><summary>Answer</summary>

0, 5, 4, 3. Going by number does **not** work: you'd calculate 3 before 4, and 4 before 5. In NEAT, node numbers only tell you when a node was *created*, not where it sits in the network.

</details>

---

## Part 7: Running a neural network by hand

In NEAT, `u → v` means "v needs u's value first". So we go through the neurons in topological order.

**Each neuron's value:**

- **Input:** the number you're given.
- **Bias:** always `1.0`.
- **Hidden and output:** for every enabled arrow coming in, multiply *the value of the node it comes from* by *the arrow's weight*. Add these up. Then put the total through `activation(...)`, which is already written for you and squashes any number to between -1 and 1.

### Example

Node 0 is an input with value `1.0`, node 4 is hidden, node 3 is the output.

```text
0 ──(0.5)──► 4 ──(1.0)──► 3
│                         ▲
└─────────(0.2)───────────┘
```

The order is 0, 4, 3.

| Node | Total coming in | Value |
|---|---|---|
| 0 | (input) | 1.0 |
| 4 | 1.0 × 0.5 = 0.5 | activation(0.5) ≈ 0.841 |
| 3 | 1.0 × 0.2 + 0.841 × 1.0 = 1.041 | activation(1.041) ≈ 0.988 |

The network's answer is about **0.988**.

Node 3 had to wait for node 4. If we had calculated it early, we would have missed the 0.841.

✋ **Question:** same network, but the connection `4→3` is disabled. What's the total coming into node 3?

<details><summary>Answer</summary>

Just 1.0 × 0.2 = 0.2. Its value is activation(0.2) ≈ 0.454. Node 3 also no longer waits for node 4.

</details>

### Now write `activate`

Start from the idea in Part 6, and calculate values as you go. Before coding, answer these:

1. When you take a node out of the line, its value is final. What should it send along each of its arrows?
2. Your dictionary of neighbours now needs the **weight** of each arrow too. How will you store it?
3. At what moment is a node's total complete, so you can apply `activation`?
4. Which kinds of node should **not** go through `activation`?
5. A hidden or output node with no enabled arrows coming in has a total of 0, and `activation(0)` is 0. Does your code give 0 for it?

Also from the docstring:

- If the number of inputs is wrong, use `raise ValueError("...")`.
- Return only the output nodes' values, as a list, ordered by node id.

---

## If your test fails

| What you see | Likely reason |
|---|---|
| `KeyError` | that node has no outgoing arrows. Use `.get(node, [])` |
| the program never ends | you're not checking `seen` before adding to the line |
| `test_direct_back_edge` or `test_indirect_cycle` fails | your BFS starts from the wrong end |
| `test_disabled_connections_ignored` fails | you included disabled connections when building `neighbours` |
| `test_disabled_connection_ignored` fails | a disabled connection was added to a total, or counted in `waiting` |
| `test_order_follows_topology_not_ids` fails | you went through nodes by id instead of topological order |
| `test_multiple_outputs_ordered_by_id` fails | sort the output node ids before building the list you return |
| right the first time, wrong the second | you changed the genome itself. Use your own new dictionaries |

Still stuck? Draw the failing test's graph on paper, and go through your code line by line with it.

---

## Word list

| Word | Meaning |
|---|---|
| node | a dot |
| edge | an arrow between two dots |
| directed graph | a graph where arrows are one-way |
| neighbours | the nodes a node's arrows point to |
| path | a trip that follows the arrows |
| reachable | there is a path to it |
| cycle | a path that returns to its start |
| self-loop | an arrow from a node to itself |
| adjacency list | dictionary: node → its neighbours |
| queue | a line: join at the back, leave from the front |
| BFS | exploring a graph with a queue and a `seen` set |
| topological order | an order where every arrow is respected |
| DAG | "directed acyclic graph": one-way arrows, no cycles. Your network is one. |

## Want a second explanation?

- [VisuAlgo: graph traversal](https://visualgo.net/en/dfsbfs) animates BFS step by step.
- [Python Tutor](https://pythontutor.com/) runs your own code one line at a time.
