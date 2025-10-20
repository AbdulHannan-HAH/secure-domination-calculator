import matplotlib
matplotlib.use('Agg')
from flask import Flask, request, jsonify, send_file, render_template
from io import BytesIO
import matplotlib.pyplot as plt
import networkx as nx
from graph_module import (
    generate_semigroup,
    compute_apery_set,
    build_apery_graph,
    secure_domination_number,
    get_layout
)

app = Flask(__name__, template_folder='templates')

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.get_json()
    generators = sorted(set(data.get("generators", [])))

    try:
        # Generate semigroup and Apéry set
        S = generate_semigroup(generators)
        m = min(generators)
        apery = compute_apery_set(S, m)
        
        # Build graph
        G = build_apery_graph(apery, S)
        
        # Compute secure domination number using exact algorithm
        gamma_s, D = secure_domination_number(G)

        result = {
            "generators": generators,
            "modulus": m,
            "apery_set": apery,
            "num_nodes": len(apery),
            "num_edges": G.number_of_edges(),
            "secure_domination_number": gamma_s,
            "secure_dominating_set": sorted(D) if D else [],
        }

        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/plot", methods=["POST"])
def plot_graph():
    data = request.get_json()
    generators = sorted(set(data.get("generators", [])))

    try:
        # Generate semigroup and Apéry set
        S = generate_semigroup(generators)
        m = min(generators)
        apery = compute_apery_set(S, m)
        
        # Build graph
        G = build_apery_graph(apery, S)
        
        # Compute secure domination number using exact algorithm
        gamma_s, D = secure_domination_number(G)
        
        # Create layout and plot
        pos = get_layout(G)
        
        plt.figure(figsize=(10, 8))
        
        # Draw non-dominating nodes
        non_dominating = list(set(G.nodes()) - set(D)) if D else list(G.nodes())
        nx.draw_networkx_nodes(G, pos, nodelist=non_dominating,
                             node_color="lightblue", node_size=500,
                             edgecolors="black")
        
        # Draw dominating nodes
        if D:
            nx.draw_networkx_nodes(G, pos, nodelist=list(D),
                                 node_color="lightgreen", node_size=600,
                                 edgecolors="black", linewidths=2)
        
        # Draw edges and labels
        nx.draw_networkx_edges(G, pos, edge_color="gray", alpha=0.6)
        nx.draw_networkx_labels(G, pos, font_size=8, font_weight="bold")

        title = f"Apéry Graph for S = <{', '.join(map(str, generators))}>\n"
        if gamma_s is not None:
            title += f"Secure Domination Number γₛ(G) = {gamma_s}"
        else:
            title += "No Secure Dominating Set Found"
            
        plt.title(title)
        plt.axis('off')
        plt.tight_layout()

        buf = BytesIO()
        plt.savefig(buf, format="png", dpi=150)
        plt.close()
        buf.seek(0)

        return send_file(buf, mimetype="image/png")
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/chatbot", methods=["POST"])
def chatbot():
    data = request.get_json()
    user_msg = data.get("message", "").lower()

    # Comprehensive responses for Secure Domination
    if any(word in user_msg for word in ["secure", "domination", "gamma", "γ"]):
        response = (
            "Secure Domination Number (γₛ):\n"
            "1. Minimum size of a secure dominating set\n"
            "2. A set D where every node not in D has a neighbor in D\n"
            "3. AND for every u not in D, there exists v in D such that swapping u and v still dominates\n"
            "4. Measures network security and robustness\n"
            "5. Computed using exact brute-force search algorithm"
        )
    
    elif any(word in user_msg for word in ["apéry", "apery", "set"]):
        response = (
            "Apéry Set:\n"
            "1. For modulus m, the set {a₀, a₁, ..., a₍m₋₁₎} where aᵢ ≡ i (mod m)\n"
            "2. Each aᵢ is the smallest element in S congruent to i modulo m\n"
            "3. Forms vertices of the Apéry graph\n"
            "4. Uniquely determines the numerical semigroup"
        )
    
    elif any(word in user_msg for word in ["edge", "edges", "rule"]):
        response = (
            "Edge Rule in Apéry Graphs:\n"
            "1. Connect two Apéry elements a and b if |a - b| ∈ S\n"
            "2. Represents distance relationships within the semigroup\n"
            "3. Example: If |4-7|=3 ∈ S, then edge between 4 and 7\n"
            "4. Edge count affects graph connectivity and domination properties"
        )
    
    elif any(word in user_msg for word in ["graph", "structure"]):
        response = (
            "Apéry Graph Properties:\n"
            "1. Vertices = Apéry set elements\n"
            "2. Edges = {(a,b) | |a-b| ∈ S}\n"
            "3. Undirected simple graph\n"
            "4. Secure domination measures protection capability\n"
            "5. Layout adapts to graph size automatically"
        )
    
    elif any(word in user_msg for word in ["algorithm", "compute", "calculation"]):
        response = (
            "Secure Domination Algorithm:\n"
            "1. Exact brute-force search algorithm\n"
            "2. Checks all subsets from smallest to largest\n"
            "3. Uses is_secure_dominating_set() verification\n"
            "4. Guaranteed to find optimal solution\n"
            "5. Best for graphs with up to ~20 vertices"
        )
    
    elif any(word in user_msg for word in ["application", "use", "practical"]):
        response = (
            "Applications of Secure Domination:\n"
            "1. Network security - placing guards/sensors\n"
            "2. Facility location problems\n"
            "3. Social network analysis\n"
            "4. Wireless sensor networks\n"
            "5. Emergency service placement"
        )
    
    elif any(word in user_msg for word in ["semigroup", "numerical"]):
        response = (
            "Numerical Semigroups:\n"
            "1. Additive submonoids of ℕ with finite complement\n"
            "2. Generated by coprime positive integers\n"
            "3. Apéry sets encode modular structure\n"
            "4. Applications in algebraic geometry and coding theory"
        )
    
    elif any(word in user_msg for word in ["hi", "hello", "how are you"]):
        response = "Hello! I can explain Secure Domination, Apéry graphs, numerical semigroups, and related concepts. What would you like to know?"
    
    elif any(word in user_msg for word in ["generator", "input"]):
        response = (
            "Generator Requirements:\n"
            "1. Positive integers (e.g., 3,5 or 4,7,9)\n"
            "2. Should be coprime for interesting structure\n"
            "3. Modulus = smallest generator\n"
            "4. Typical examples: <3,5>, <4,7>, <5,6,7>"
        )
    
    else:
        response = (
            "I can explain these topics:\n"
            "1. Secure Domination Number (γₛ)\n"
            "2. Apéry Set definition and properties\n"
            "3. Edge formation rules\n"
            "4. Graph structure and algorithms\n"
            "5. Numerical semigroup theory\n"
            "6. Applications in network security\n"
            "7. Computation methods\n"
            "Ask me anything about secure domination in Apéry graphs!"
        )

    return jsonify({"response": response})

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)