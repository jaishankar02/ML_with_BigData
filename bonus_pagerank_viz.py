import matplotlib
# FORCE HEADLESS MODE (Must be before importing pyplot)
matplotlib.use('Agg') 
import matplotlib.pyplot as plt
import os
import re
import pandas as pd
import networkx as nx

print("--- SCRIPT STARTED ---")

# --- CONFIGURATION ---
BOOK_DIR = "D184MB" 
TIME_WINDOW = 5

# --- CHECK DIRECTORY ---
if not os.path.exists(BOOK_DIR):
    print(f"ERROR: The folder '{BOOK_DIR}' was not found.")
    exit()

# 1. Metadata Extraction
def get_edges(book_dir):
    data = []
    files = [f for f in os.listdir(book_dir) if f.endswith(".txt")]
    print(f"Found directory. Scanning {len(files)} text files...")
    
    for file in files:
        try:
            with open(os.path.join(book_dir, file), "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(2000)
                auth = re.search(r"Author:\s+([^\r\n]+)", content)
                year = re.search(r"Release Date:\s+.*?(\d{4})", content)
                
                if auth and year:
                    data.append({"Author": auth.group(1).strip(), "Year": int(year.group(1))})
        except:
            continue
            
    # Build Edges
    authors = data 
    edges = []
    print("Building influence connections...")
    
    for a in authors:
        for b in authors:
            if a["Author"] == b["Author"]: continue
            diff = b["Year"] - a["Year"]
            # Logic: A influenced B if A is older/same age within 5 years
            if 0 <= diff <= TIME_WINDOW:
                edges.append((a["Author"], b["Author"]))
    return edges

# --- MAIN EXECUTION ---
try:
    # 2. Build Graph
    edges = get_edges(BOOK_DIR)
    
    if not edges:
        print("WARNING: No edges found.")
        exit()
        
    G = nx.DiGraph()
    G.add_edges_from(edges)

    print(f"Graph Built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges.")

    # 3. Calculate PageRank
    print("Calculating PageRank...")
    pagerank = nx.pagerank(G, alpha=0.85)
    
    # Sort and Print Top 5
    pr_sorted = sorted(pagerank.items(), key=lambda x: x[1], reverse=True)[:5]

    print("\n" + "="*40)
    print(" TOP 5 AUTHORS BY PAGERANK (True Influence)")
    print("="*40)
    for rank, (auth, score) in enumerate(pr_sorted, 1):
        print(f"{rank}. {auth}: {score:.4f}")

    # 4. Visualize
    print("\nGenerating Network Visualization...")
    
    # Filter: Take Top 30 nodes only (to avoid hairball)
    top_nodes = [n for n, s in pr_sorted[:30]] 
    subgraph = G.subgraph(top_nodes)

    plt.figure(figsize=(12, 12), dpi=150)
    
    # Layout - use circular or spring
    pos = nx.circular_layout(subgraph)

    # Draw Nodes (Size based on PageRank)
    node_sizes = [pagerank[n] * 80000 for n in subgraph.nodes()]
    nx.draw_networkx_nodes(subgraph, pos, node_size=node_sizes, node_color='#61dafb', alpha=0.9)
    
    # Draw Edges (Make them thin and transparent)
    nx.draw_networkx_edges(subgraph, pos, edge_color='grey', alpha=0.2, arrows=True, width=0.5)
    
    # Draw Labels
    nx.draw_networkx_labels(subgraph, pos, font_size=8, font_weight="bold", font_family="sans-serif")

    plt.title(f"Author Influence Network (Top {len(top_nodes)} Influencers)", fontsize=16)
    plt.axis('off')
    
    output_file = "bonus_network_viz.png"
    plt.savefig(output_file, bbox_inches='tight')
    print(f"SUCCESS: Visualization saved as '{output_file}'")

except Exception as e:
    print(f"\nCRITICAL ERROR: {e}")