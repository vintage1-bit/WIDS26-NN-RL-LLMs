### SOLUTIONS FOR `would_create_cycle `:


(pls take care of indentation while pasting this, or just ask chatgpt if shit goes wrong)
def would_create_cycle(self, in_node: int, out_node: int) -> bool:
    """Return True if adding a connection in_node -> out_node would create
    a cycle in the network graph. Considers enabled connections only.
    Self-loops (in_node == out_node) count as cycles."""
    # ===== YOUR CODE HERE =====
    
    #self loops
    if in_node==out_node: return True

    adj={}
    dis={}
    for conn in self.connections.values():
        if conn.enabled: adj.setdefault(conn.in_node, []).append(conn.out_node)
        dis[conn.in_node]= False
        dis[conn.out_node]=False

    #all of this asuming innode outndoe 0indeed else screewd
    q=deque()
    q.append(out_node)
    
    dis[out_node]=True
    while q:
        u=q.popleft()
        if u==in_node: return True

        for v in adj.get(u, []):
            if dis.get(v, False): continue 
            dis[v]=True
            q.append(v)

    return False



### SOLUTIONS FOR  `acivate` :

def activate(self, inputs: list[float]) -> list[float]:
        """Run the network on inputs (bias = 1.0 added automatically).
        Return output node values, ordered by output node id.
        Raise ValueError if len(inputs) != number of input nodes."""
        # ===== YOUR CODE HERE =====

        input_nodes=[x.id for x in self.nodes.values() if x.type=="input"]
        #if len(inputs)!=len(input_nodes): Raise ValueError
        if len(inputs) != len(input_nodes): raise ValueError("wrong number of inputs")
        input_nodes = sorted(input_nodes)

        adj={}
        #dis={}
        for conn in self.connections.values():
            if conn.enabled: adj.setdefault(conn.in_node, []).append([conn.out_node, conn.weight])
        incoming={}
        output={}
        for conn in self.connections.values():
            if(conn.enabled): incoming.setdefault(conn.out_node,[]).append(conn.in_node)
        acts = {n: 0.0 for n in self.nodes}  # every node starts at 0
        for n, x in zip(input_nodes, inputs):
            acts[n] = x
        for n, node in self.nodes.items():
            if node.type == "bias":
                acts[n] = 1.0
        q = deque(n for n in self.nodes if not incoming.get(n))

        while(q):
            u=q.popleft()
            for v,w in adj.get(u,[]):
                #if v not in acts: acts[v]=w*acts[u]
                acts[v]+=w*acts[u]
                incoming[v].remove(u)
                if not incoming[v]:
                    # all prereqs of v completed
                    acts[v]=activation(acts[v])
                    if self.nodes[v].type=="hidden": q.append(v)
                    #else output[v]=acts[v]

        output_ids = sorted(n for n, node in self.nodes.items() if node.type == "output")
        return [acts[n] for n in output_ids]

        # ==========================
