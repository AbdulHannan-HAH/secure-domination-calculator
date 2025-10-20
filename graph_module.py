import networkx as nx
from itertools import combinations

# -----------------------------
# Generate the numerical semigroup
# -----------------------------
def generate_semigroup(generators, max_check=3000):
    S = set()
    frontier = [0]
    while frontier:
        current = frontier.pop(0)
        if current > max_check:
            continue
        if current not in S:
            S.add(current)
            for g in generators:
                frontier.append(current + g)
    return S

# -----------------------------
# Compute the Apéry Set
# -----------------------------
def compute_apery_set(S, m):
    apery = {}
    for i in range(m):
        k = i
        while k <= max(S) + m:
            if k in S:
                apery[i] = k
                break
            k += m
    return sorted(apery.values())

# -----------------------------
# Build Apéry Graph: vertices = Apéry set; edge if |a - b| ∈ S
# -----------------------------
def build_apery_graph(apery_set, S):
    G = nx.Graph()
    for a in apery_set:
        G.add_node(a)
    for i, j in combinations(apery_set, 2):
        if abs(i - j) in S:
            G.add_edge(i, j)
    return G

# -----------------------------
# Check if a set is a dominating set
# -----------------------------
def is_dominating_set(G, D):
    dominated = set(D)
    for v in D:
        dominated.update(G.neighbors(v))
    return dominated == set(G.nodes())

# -----------------------------
# Check if a set is a secure dominating set
# -----------------------------
def is_secure_dominating_set(G, D):
    if not is_dominating_set(G, D):
        return False
    for u in set(G.nodes()) - set(D):
        ok = False
        for v in set(D) & set(G.neighbors(u)):
            newD = (set(D) - {v}) | {u}
            if is_dominating_set(G, newD):
                ok = True
                break
        if not ok:
            return False
    return True

# -----------------------------
# Find minimum secure dominating set
# -----------------------------
def secure_domination_number(G):
    nodes = list(G.nodes())
    n = len(nodes)
    for r in range(1, n + 1):
        for subset in combinations(nodes, r):
            if is_secure_dominating_set(G, subset):
                return r, subset
    return None, None

# -----------------------------
# Choose Layout
# -----------------------------
def get_layout(G):
    n = len(G.nodes())
    if n <= 25:
        return nx.circular_layout(G)
    elif n <= 60:
        return nx.kamada_kawai_layout(G)
    else:
        return nx.spring_layout(G, seed=42)