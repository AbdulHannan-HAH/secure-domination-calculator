import networkx as nx
import matplotlib.pyplot as plt
from itertools import combinations
from collections import deque

# ========================================
# 1️⃣ Generate the Numerical Semigroup
# ========================================
def generate_semigroup(generators, max_check=3000):
    """Generate numerical semigroup S = <generators> up to max_check."""
    S = set()
    frontier = deque([0])

    while frontier:
        current = frontier.popleft()
        if current > max_check:
            continue
        if current not in S:
            S.add(current)
            for g in generators:
                frontier.append(current + g)
    return S

# ========================================
# 2️⃣ Compute the Apéry Set
# ========================================
def compute_apery_set(S, m):
    """Compute Apéry set of S modulo m."""
    apery = {}
    for i in range(m):
        k = i
        while k <= max(S) + m:
            if k in S:
                apery[i] = k
                break
            k += m
    return sorted(apery.values())

# ========================================
# 3️⃣ Build Apéry Graph (|a - b| ∈ S)
# ========================================
def build_apery_graph(apery_set, S):
    """Build Apéry graph where edge (a,b) exists if |a-b| ∈ S."""
    G = nx.Graph()
    G.add_nodes_from(apery_set)
    for i, j in combinations(apery_set, 2):
        if abs(i - j) in S:
            G.add_edge(i, j)
    return G

# ========================================
# 4️⃣ Dominating Set Functions
# ========================================
def is_dominating_set(G, D):
    """Check if D is a dominating set of G."""
    dominated = set(D)
    for v in D:
        dominated.update(G.neighbors(v))
    return dominated == set(G.nodes())

def is_secure_dominating_set(G, D):
    """Check secure domination property."""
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

# ========================================
# 5️⃣ Greedy Secure Domination (Fast Approx)
# ========================================
def greedy_secure_domination(G):
    """Greedy heuristic for secure dominating set."""
    D = set()
    uncovered = set(G.nodes())
    while uncovered:
        best = max(G.nodes(), key=lambda v: len(set(G.neighbors(v)) & uncovered))
        D.add(best)
        uncovered -= {best} | set(G.neighbors(best))
    return len(D), D

# ========================================
# 6️⃣ Hybrid Exact + Greedy (Fast + Accurate)
# ========================================
def secure_domination_number(G):
    """Hybrid: greedy upper bound + exact search for minimum."""
    greedy_size, greedy_D = greedy_secure_domination(G)
    nodes = list(G.nodes())

    for r in range(1, greedy_size + 1):
        for subset in combinations(nodes, r):
            if is_secure_dominating_set(G, subset):
                return r, subset
    return greedy_size, greedy_D

# ========================================
# 7️⃣ Auto Layout for Graphs
# ========================================
def get_layout(G):
    n = len(G.nodes())
    if n <= 25:
        return nx.circular_layout(G)
    elif n <= 60:
        return nx.kamada_kawai_layout(G)
    else:
        return nx.spring_layout(G, seed=42)

# ========================================
# 8️⃣ Main Program (from first code)
# ========================================
def main():
    print("Secure Domination Number of Apéry Poset Graph")
    print("Edge rule: |a - b| ∈ S")
    print("Enter generators separated by commas (e.g., '4,7' or '5,6,7') or 'q' to quit")

    while True:
        user_input = input("\n> ").strip().lower()
        if user_input == 'q':
            break

        try:
            generators = sorted({int(x.strip()) for x in user_input.split(',') if x.strip().isdigit()})
            if not generators or min(generators) <= 0:
                print("Please enter valid positive integers.")
                continue

            m = min(generators)
            S = generate_semigroup(generators)
            apery = compute_apery_set(S, m)
            G = build_apery_graph(apery, S)

            print("\n" + "=" * 60)
            print(f"Numerical Semigroup S = <{', '.join(map(str, generators))}>")
            print(f"Apéry set (mod {m}): {apery}")
            print(f"Number of vertices: {len(apery)}")
            print(f"Number of edges: {G.number_of_edges()}")

            # Secure domination number using the improved algorithm
            gamma_s, D = secure_domination_number(G)
            if gamma_s is not None:
                print(f"\nSecure Domination Number γ_s(G) = {gamma_s}")
                print(f"One minimal Secure Dominating Set: {sorted(D)}")
            else:
                print("\nNo secure dominating set found.")

            # Plotting
            pos = get_layout(G)
            fig, ax = plt.subplots(figsize=(8, 8))
            nx.draw_networkx_nodes(G, pos, ax=ax,
                                   node_color=['lightgreen' if node in D else 'lightblue' for node in G.nodes()],
                                   node_size=800, edgecolors='black')
            nx.draw_networkx_edges(G, pos, ax=ax, edge_color='black', alpha=0.7)
            nx.draw_networkx_labels(G, pos, ax=ax, font_size=11, font_weight='bold')
            ax.set_title(f"Apéry Graph for S = <{', '.join(map(str, generators))}>\n"
                         f"Secure Domination Number = {gamma_s}", pad=20)
            plt.axis('off')
            plt.show()

        except Exception as e:
            print(f"Error: {e}\nTry format like: 4,7 or 5,6,7")

# ========================================
if __name__ == "__main__":
    main()