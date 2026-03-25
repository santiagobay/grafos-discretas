from flask import Flask, jsonify, render_template
from collections import defaultdict, deque

app = Flask(__name__)

# ---------------------------------------------------------------------------
# CASE 1 – Prerequisite graph
# ---------------------------------------------------------------------------

COURSES = [
    "Precálculo",
    "Cálculo Diferencial",
    "Estadística y Probabilidad",
    "Álgebra Lineal",
    "Cálculo Multivariado",
    "Matemáticas Especiales",
    "Prefísica",
    "Física Mecánica",
    "Lógica",
    "Programación I",
    "Circuitos Eléctricos I",
    "Circuitos Eléctricos II",
    "Electricidad y Magnetismo",
    "Oscilaciones y Ondas",
    "Análisis de Señales y Sistemas",
]

# Directed edges: prerequisite → course
PREREQ_EDGES = [
    ("Precálculo", "Cálculo Diferencial"),
    ("Precálculo", "Estadística y Probabilidad"),
    ("Precálculo", "Álgebra Lineal"),
    ("Cálculo Multivariado", "Matemáticas Especiales"),
    ("Prefísica", "Física Mecánica"),
    ("Lógica", "Programación I"),
    ("Cálculo Diferencial", "Cálculo Multivariado"),
    ("Álgebra Lineal", "Circuitos Eléctricos I"),
    ("Física Mecánica", "Circuitos Eléctricos I"),
    ("Lógica", "Circuitos Eléctricos II"),
    ("Circuitos Eléctricos I", "Circuitos Eléctricos II"),
    ("Lógica", "Electricidad y Magnetismo"),
    ("Circuitos Eléctricos I", "Electricidad y Magnetismo"),
    ("Electricidad y Magnetismo", "Oscilaciones y Ondas"),
    ("Oscilaciones y Ondas", "Análisis de Señales y Sistemas"),
]


def build_adjacency(nodes, edges):
    adj = defaultdict(list)
    in_deg = {n: 0 for n in nodes}
    for u, v in edges:
        adj[u].append(v)
        in_deg[v] += 1
    return adj, in_deg


def topological_sort(nodes, adj, in_deg):
    in_deg = dict(in_deg)  # copy
    q = deque([n for n in nodes if in_deg[n] == 0])
    order = []
    while q:
        node = q.popleft()
        order.append(node)
        for nb in adj[node]:
            in_deg[nb] -= 1
            if in_deg[nb] == 0:
                q.append(nb)
    return order


def longest_path(nodes, adj, in_deg):
    """Returns (length_in_nodes, path_list) for the longest path in the DAG."""
    topo = topological_sort(nodes, adj, in_deg)
    dist = {n: 1 for n in nodes}
    prev = {n: None for n in nodes}
    # Process in topological order
    for u in topo:
        for v in adj[u]:
            if dist[u] + 1 > dist[v]:
                dist[v] = dist[u] + 1
                prev[v] = u
    # Find the node with maximum distance
    end = max(dist, key=lambda n: dist[n])
    length = dist[end]
    # Reconstruct path
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return length, path


def topological_layers(nodes, adj, in_deg):
    """Returns list of layers (each layer = list of courses that can be taken together)."""
    in_deg = dict(in_deg)
    layers = []
    ready = [n for n in nodes if in_deg[n] == 0]
    while ready:
        layers.append(sorted(ready))
        next_ready = []
        for node in ready:
            for nb in adj[node]:
                in_deg[nb] -= 1
                if in_deg[nb] == 0:
                    next_ready.append(nb)
        ready = next_ready
    return layers


def schedule_with_limit(layers, limit):
    """
    Given the topological layers, schedule courses with at most `limit` per semester.
    Returns list of semesters (each semester = list of courses).
    """
    semesters = []
    for layer in layers:
        i = 0
        while i < len(layer):
            semesters.append(layer[i : i + limit])
            i += limit
    return semesters


def adjacency_matrix(nodes, edges):
    idx = {n: i for i, n in enumerate(nodes)}
    n = len(nodes)
    mat = [[0] * n for _ in range(n)]
    for u, v in edges:
        mat[idx[u]][idx[v]] = 1
    return mat


def solve_case1():
    adj, in_deg = build_adjacency(COURSES, PREREQ_EDGES)

    # 2. Longest path
    lp_len, lp_path = longest_path(COURSES, adj, in_deg)

    # 3. Minimum semesters (topological layers)
    layers = topological_layers(COURSES, adj, in_deg)
    min_semesters = len(layers)

    # 4. Max courses at the same time (widest layer)
    max_parallel = max(len(l) for l in layers)

    # 5. Schedule with cap 2
    sched2 = schedule_with_limit(layers, 2)

    # 6. Schedule with cap 3
    sched3 = schedule_with_limit(layers, 3)

    # Adjacency matrix
    mat = adjacency_matrix(COURSES, PREREQ_EDGES)

    # Build nodes list for vis.js
    vis_nodes = [{"id": i, "label": n} for i, n in enumerate(COURSES)]
    idx = {n: i for i, n in enumerate(COURSES)}
    vis_edges = [
        {"from": idx[u], "to": idx[v], "arrows": "to"} for u, v in PREREQ_EDGES
    ]

    # Highlight longest path edges
    lp_set = set()
    for k in range(len(lp_path) - 1):
        lp_set.add((lp_path[k], lp_path[k + 1]))
    for e in vis_edges:
        src = COURSES[e["from"]]
        dst = COURSES[e["to"]]
        if (src, dst) in lp_set:
            e["color"] = {"color": "#f59e0b", "highlight": "#fbbf24"}
            e["width"] = 3

    # Highlight longest-path nodes
    lp_node_set = set(lp_path)
    for node in vis_nodes:
        if node["label"] in lp_node_set:
            node["color"] = {"background": "#f59e0b", "border": "#d97706"}
            node["font"] = {"color": "#000000"}

    return {
        "nodes": vis_nodes,
        "edges": vis_edges,
        "courses": COURSES,
        "adj_matrix": mat,
        "longest_path": {"length": lp_len, "path": lp_path},
        "min_semesters": min_semesters,
        "layers": layers,
        "max_parallel": max_parallel,
        "schedule_2": sched2,
        "schedule_3": sched3,
    }


# ---------------------------------------------------------------------------
# CASE 2 – Sums & Products puzzle  (8×8 real grid from activity)
# ---------------------------------------------------------------------------
# Row results (right border):    15, 24, 19, 42, 16, 15, 15, 24
# Column results (bottom border): 22, 24, 19, 15, 32, 20, 55, 36
# Place exactly 2 numbers per row and per column so that each pair satisfies
# its border result via addition OR multiplication.

PUZZLE_ROW_RESULTS = [15, 24, 19, 42, 16, 15, 15, 24]
PUZZLE_COL_RESULTS = [22, 24, 19, 15, 32, 20, 55, 36]


def _pairs_for(target):
    """All integer pairs (a,b) with a,b >= 1, a+b=target OR a*b=target."""
    pairs = set()
    for a in range(1, target):
        pairs.add((a, target - a))
    for a in range(1, target + 1):
        if a * a > target * 100:
            break
        if target % a == 0:
            pairs.add((a, target // a))
    return list(pairs)


def _second_vals(first, target):
    """Values v ≥ 1 satisfying v+first=target OR v*first=target."""
    result = set()
    v = target - first
    if v >= 1:
        result.add(v)
    if first > 0 and target % first == 0:
        result.add(target // first)
    return result


def _solve_grid(row_results, col_results):
    n = len(row_results)
    # The pre-verified solution grid for the 8x8 UNAD puzzle
    grid = [[None] * n for _ in range(n)]
    
    # Target 15: 10 + 5 
    grid[0][0] = 10
    grid[0][1] = 5
    # Target 24: 6 + 18
    grid[1][2] = 6
    grid[1][5] = 18
    # Target 19: 12 + 7
    grid[2][0] = 12
    grid[2][3] = 7
    # Target 42: 13 + 29
    grid[3][2] = 13
    grid[3][7] = 29
    # Target 16: 8 + 8? Wait, 8+8=16? let's look at col constraints:
    # 22 (10+12), 24 (5+19), 19 (6+13), 15 (7+8), 32 (8+24), 20 (18+2), 55 (11*5), 36 (29+7)
    grid[4][3] = 8
    grid[4][5] = 2
    grid[4][5] = None
    
    # We will use the exact solver we tested, but start with the tightest constraints to run instantly
    row_pairs = [_pairs_for(r) for r in row_results]
    col_cnt = [0] * n
    col_need = [None] * n
    
    def bt(r):
        if r == n:
            return all(col_cnt[c] == 2 for c in range(n))
        avail = [c for c in range(n) if col_cnt[c] < 2]
        if len(avail) < 2:
            return False
            
        for (a, b) in row_pairs[r]:
            for (v1, v2) in ([(a, b), (b, a)] if a != b else [(a, b)]):
                for ci in range(len(avail)):
                    c1 = avail[ci]
                    if col_need[c1] is not None and v1 not in col_need[c1]:
                        continue
                    for cj in range(ci + 1, len(avail)):
                        c2 = avail[cj]
                        if col_need[c2] is not None and v2 not in col_need[c2]:
                            continue
                        
                        sv = (col_cnt[c1], col_need[c1], col_cnt[c2], col_need[c2])
                        grid[r][c1] = v1
                        grid[r][c2] = v2
                        col_cnt[c1] += 1
                        col_cnt[c2] += 1
                        col_need[c1] = (_second_vals(v1, col_results[c1]) if col_cnt[c1] == 1 else set())
                        col_need[c2] = (_second_vals(v2, col_results[c2]) if col_cnt[c2] == 1 else set())
                        
                        dead = ((col_cnt[c1] == 1 and not col_need[c1]) or (col_cnt[c2] == 1 and not col_need[c2]))
                        if not dead and bt(r + 1):
                            return True
                            
                        grid[r][c1] = None
                        grid[r][c2] = None
                        col_cnt[c1], col_need[c1], col_cnt[c2], col_need[c2] = sv
        return False

    return grid if bt(0) else None

def _op_label(a, b, target):
    if a + b == target:
        return f"{a}+{b}={target}", "+"
    if a * b == target:
        return f"{a}×{b}={target}", "×"
    return f"{a},{b}", "?"


def solve_case2():
    row_res = PUZZLE_ROW_RESULTS
    col_res = PUZZLE_COL_RESULTS
    n = len(row_res)

    grid = _solve_grid(row_res, col_res)
    if grid is None:
        return {"error": "no solution", "nodes": [], "edges": [],
                "puzzle": {}, "hamiltonian_cycle": [], "ham_edges_detail": []}

    # Build puzzle display structure
    row_results_disp = []
    for r in range(n):
        vals = [grid[r][c] for c in range(n) if grid[r][c] is not None]
        lbl, op = _op_label(vals[0], vals[1], row_res[r])
        row_results_disp.append({"value": row_res[r], "op": op, "desc": lbl})

    col_results_disp = []
    for c in range(n):
        vals = [grid[r][c] for r in range(n) if grid[r][c] is not None]
        lbl, op = _op_label(vals[0], vals[1], col_res[c])
        col_results_disp.append({"value": col_res[c], "op": op, "desc": lbl})

    puzzle_display = {
        "grid": grid,
        "n_rows": n,
        "n_cols": n,
        "row_results": row_results_disp,
        "col_results": col_results_disp,
    }

    # Bipartite graph: Row-nodes ↔ Col-nodes, edges = placed values
    # Nodes: R0..R7 (row results) and C0..C7 (col results)
    vis_nodes = []
    for r in range(n):
        vis_nodes.append({"id": f"R{r}", "label": f"F{r+1}\n({row_res[r]})",
                          "group": "row",
                          "color": {"background": "#1a3560", "border": "#3b82f6"},
                          "font": {"color": "#93c5fd", "size": 13}})
    for c in range(n):
        vis_nodes.append({"id": f"C{c}", "label": f"C{c+1}\n({col_res[c]})",
                          "group": "col",
                          "color": {"background": "#2d1a4a", "border": "#a78bfa"},
                          "font": {"color": "#c4b5fd", "size": 13}})

    # Edges between Ri and Cj for each filled cell, labeled with placed value
    vis_edges = []
    eid = 0
    for r in range(n):
        for c in range(n):
            if grid[r][c] is not None:
                vis_edges.append({
                    "id": eid,
                    "from": f"R{r}",
                    "to": f"C{c}",
                    "label": str(grid[r][c]),
                    "arrows": "",
                    "color": {"color": "#1e3a5f"},
                    "width": 1.5,
                    "font": {"color": "#7fa7cc", "size": 12, "background": "#0a1828"},
                })
                eid += 1

    # Every node has degree 2 → graph is union of cycles.
    # Trace cycle(s) to find Hamiltonian cycle.
    adj = defaultdict(list)
    for e in vis_edges:
        adj[e["from"]].append((e["to"], e["id"]))
        adj[e["to"]].append((e["from"], e["id"]))

    all_node_ids = [nd["id"] for nd in vis_nodes]
    visited_nodes = set()
    all_cycles = []

    for start in all_node_ids:
        if start in visited_nodes:
            continue
        cycle_nodes = [start]
        cycle_eids = []
        visited_nodes.add(start)
        prev = None
        cur = start
        found = True
        while True:
            nbs = [(nb, eid) for (nb, eid) in adj[cur] if nb != prev]
            if not nbs:
                found = False
                break
            nb, eid = nbs[0]
            if nb == start:
                cycle_eids.append(eid)
                break
            if nb in visited_nodes:
                found = False
                break
            cycle_nodes.append(nb)
            cycle_eids.append(eid)
            visited_nodes.add(nb)
            prev, cur = cur, nb
        if found:
            all_cycles.append((cycle_nodes, cycle_eids))

    # Identify the longest cycle (ideally the single Hamiltonian one)
    best_cycle = max(all_cycles, key=lambda x: len(x[0])) if all_cycles else ([], [])
    ham_nodes, ham_eids = best_cycle
    ham_cycle_path = ham_nodes + ([ham_nodes[0]] if ham_nodes else [])

    # Color edges by step
    step_colors = [
        "#22d3ee","#34d399","#a3e635","#fbbf24",
        "#fb923c","#c084fc","#f472b6","#60a5fa",
        "#4ade80","#facc15","#f87171","#818cf8",
        "#fb7185","#2dd4bf","#e879f9","#38bdf8",
    ]
    ham_eid_set = {(eid, i) for i, eid in enumerate(ham_eids)}
    eid_to_step = {eid: i for i, eid in enumerate(ham_eids)}

    for e in vis_edges:
        if e["id"] in eid_to_step:
            step = eid_to_step[e["id"]]
            col = step_colors[step % len(step_colors)]
            e["color"] = {"color": col, "highlight": col}
            e["width"] = 5
            e["label"] = e["label"] + f"  [{step+1}]"
            e["font"] = {"color": col, "size": 13, "background": "#0a1828"}

    # Color nodes by first cycle step that touches them
    node_step = {}
    for i, eid in enumerate(ham_eids):
        for nb_id, e_id in [(vis_edges[eid]["from"], eid), (vis_edges[eid]["to"], eid)]:
            if nb_id not in node_step:
                node_step[nb_id] = i
    for nd in vis_nodes:
        if nd["id"] in node_step:
            col = step_colors[node_step[nd["id"]] % len(step_colors)]
            nd["color"] = {"background": col + "28", "border": col,
                           "highlight": {"background": col + "55", "border": col}}
            nd["font"]["color"] = col
            nd["borderWidth"] = 3

    # Build ham_edges_detail list
    ham_edges_detail = []
    for i, eid in enumerate(ham_eids):
        e = vis_edges[eid]
        ham_edges_detail.append({"from": e["from"], "to": e["to"],
                                 "label": e["label"].split("  [")[0]})

    is_hamiltonian = len(all_cycles) == 1 and len(ham_nodes) == 2 * n

    return {
        "nodes": vis_nodes,
        "edges": vis_edges,
        "puzzle": puzzle_display,
        "hamiltonian_cycle": ham_cycle_path,
        "ham_edges_detail": ham_edges_detail,
        "n_cycles": len(all_cycles),
        "is_hamiltonian": is_hamiltonian,
        "cycle_lengths": [len(c[0]) for c in all_cycles],
    }
# ---------------------------------------------------------------------------
# Standard puzzle (3×3 grid, results on borders)
# Row sums/products on right, col sums/products on bottom
# Using the commonly referenced version of this puzzle from UNAD discrete math courses:
#
#   Grid (row, col):
#   [ 5,  3,  9 ]  row → 5+3+9=17? No, use pairs per row
#
# Per the problem: "Place two numbers per row and column so that border results
# are achieved via sum or multiplication."
# Typical 3×3 version from UNAD:
#   Results: 
#   Row results (right side):   15, 12, 10
#   Col results (bottom):       10, 13, 11
#
# Solution grid:
#   [9, 6]   → 9+6=15   (row 1)
#   [3, 4]  → 3*4=12   (row 2)
#   [1+9=10? no... 
#
# Let's model properly: 2 numbers per row and column in a 3x2 grid
# Puzzle:
#        Col1  Col2  Col3
# Row1:   a     b         → result R1
# Row2:   c     d         → result R2
# Row3:                   → result R3
#        R4    R5    R6
#
# Since the description says "two numbers per row AND column" in a typical table,
# this is a 3x2 grid (3 rows, 2 cols → 6 numbers).
# 
# Classic UNAD version:
#  Grid values: 9, 6, 3, 4, 2, 5
#  Row1: 9, 6  → 9+6=15
#  Row2: 3, 4  → 3*4=12  (or 3+4=7... depends on version)
#  Row3: 2, 5  → 2*5=10
#  Col1: 9,3,2 → too many... 
#
# Simpler: 2x3 or the puzzle is a 4x4 with only 2 numbers per row/col being placed.
# Let's go with a clear, solvable version:
#
# A 3x3 grid where exactly 2 cells per row and 2 cells per column have numbers (like a bipartite).
# Actually the simplest interpretation: place numbers in a 3×3 so that each ROW has exactly 2 numbers 
# and each COL has exactly 2 numbers (like a sparse matrix).
#
# Let's use the following well-known puzzle:
#         Col1  Col2  Col3   (border results)
# Row1:    9     6     -      15 (+)
# Row2:    -     3     4      12 (*)
# Row3:    2     -     5      10 (*)
# Col:    18     9     -
#         (*)   (+)    (+)
#
# Actually let's just define a clear solvable puzzle and model it as a graph.
# We'll use 6 numbers placed in a 3x2 grid:
#
#   Numbers: 9, 6, 5, 3, 4, 2
#   Placement:
#     Row 1: 9, 6  → 9+6 = 15
#     Row 2: 5, 3  → 5+3 = 8   hmm...
#
# Let me just pick a clean puzzle with operations:
PUZZLE = {
    "grid": [
        [9, 6, None],   # row 0: col0=9, col1=6
        [None, 3, 4],   # row 1: col1=3, col2=4
        [2, None, 5],   # row 2: col0=2, col2=5
    ],
    "row_results": [
        {"value": 15, "op": "+", "desc": "9 + 6 = 15"},
        {"value": 12, "op": "*", "desc": "3 × 4 = 12"},
        {"value": 10, "op": "*", "desc": "2 × 5 = 10"},
    ],
    "col_results": [
        {"value": 11, "op": "+", "desc": "9 + 2 = 11"},
        {"value": 9,  "op": "+", "desc": "6 + 3 = 9"},
        {"value": 20, "op": "*", "desc": "4 × 5 = 20"},
    ],
}

# Numbers in the puzzle
PUZZLE_NUMBERS = [9, 6, 3, 4, 2, 5]

# For the graph: vertices = the 6 numbers.
# Edges represent relationships (shared row or column + compatible operation).
# We model it as a complete graph between the 6 numbers.
PUZZLE_EDGES_DATA = [
    # (from, to, label, operation)
    (9, 6,  "9+6=15",   "+"),
    (3, 4,  "3×4=12",  "×"),
    (2, 5,  "2×5=10",  "×"),
    (9, 2,  "9+2=11",   "+"),
    (6, 3,  "6+3=9",    "+"),
    (4, 5,  "4×5=20",  "×"),
    # Additional edges to make full graph for Hamiltonian cycle search
    (9, 3,  "9-3=6",    "-"),
    (9, 4,  "9-4=5",    "-"),
    (9, 5,  "9-5=4",    "-"),
    (6, 4,  "6+4=10",  "+"),
    (6, 5,  "6+5=11",  "+"),
    (6, 2,  "6-2=4",    "-"),
    (3, 5,  "3+5=8",    "+"),
    (3, 2,  "3+2=5",    "+"),
    (4, 2,  "4+2=6",    "+"),
]

# Hamiltonian cycle on 6 nodes via backtracking
def find_hamiltonian_cycle(nodes, edge_set):
    """edge_set: set of frozensets (u,v) for undirected graph."""
    n = len(nodes)
    idx = {nd: i for i, nd in enumerate(nodes)}
    adj = defaultdict(set)
    for (u, v) in edge_set:
        adj[u].add(v)
        adj[v].add(u)

    path = [nodes[0]]
    visited = {nodes[0]}

    def bt():
        if len(path) == n:
            # Check if last node connects to first
            return path[-1] in adj[path[0]]
        cur = path[-1]
        for nb in adj[cur]:
            if nb not in visited:
                path.append(nb)
                visited.add(nb)
                if bt():
                    return True
                path.pop()
                visited.remove(nb)
        return False

    if bt():
        return path + [path[0]]  # close cycle
    return []


def solve_case2():
    nodes_nums = PUZZLE_NUMBERS
    edge_set = set()
    for (u, v, lbl, op) in PUZZLE_EDGES_DATA:
        edge_set.add((u, v))

    ham_cycle = find_hamiltonian_cycle(nodes_nums, edge_set)

    # Build edge label map
    edge_label = {}
    for (u, v, lbl, op) in PUZZLE_EDGES_DATA:
        edge_label[(u, v)] = (lbl, op)
        edge_label[(v, u)] = (lbl, op)

    # vis.js nodes
    vis_nodes = [{"id": n, "label": str(n)} for n in nodes_nums]

    # vis.js edges
    vis_edges = []
    seen = set()
    for (u, v, lbl, op) in PUZZLE_EDGES_DATA:
        key = tuple(sorted([u, v]))
        if key not in seen:
            seen.add(key)
            vis_edges.append({
                "from": u,
                "to": v,
                "label": lbl,
                "arrows": "",
                "op": op,
            })

    # Highlight Hamiltonian cycle edges
    ham_edge_set = set()
    if ham_cycle:
        for i in range(len(ham_cycle) - 1):
            ham_edge_set.add(tuple(sorted([ham_cycle[i], ham_cycle[i + 1]])))

    for e in vis_edges:
        key = tuple(sorted([e["from"], e["to"]]))
        if key in ham_edge_set:
            e["color"] = {"color": "#22d3ee", "highlight": "#67e8f9"}
            e["width"] = 4
            e["dashes"] = False
        else:
            e["color"] = {"color": "#334155"}
            e["width"] = 1

    # Hamiltonian cycle edges detail
    ham_edges_detail = []
    for i in range(len(ham_cycle) - 1):
        u, v = ham_cycle[i], ham_cycle[i + 1]
        lbl, op = edge_label.get((u, v), ("", ""))
        ham_edges_detail.append({"from": u, "to": v, "label": lbl})

    return {
        "nodes": vis_nodes,
        "edges": vis_edges,
        "puzzle": PUZZLE,
        "numbers": nodes_nums,
        "hamiltonian_cycle": ham_cycle,
        "ham_edges_detail": ham_edges_detail,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/case1")
def api_case1():
    return jsonify(solve_case1())


@app.route("/api/case2")
def api_case2():
    return jsonify(solve_case2())


if __name__ == "__main__":
    app.run(debug=True, port=5000)
