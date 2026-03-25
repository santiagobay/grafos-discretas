from flask import Flask, jsonify, render_template
from collections import defaultdict, deque

app = Flask(__name__)

# ---------------------------------------------------------------------------
# CASE 1 – Prerequisite graph
# ---------------------------------------------------------------------------

COURSES = [
    "Precálculo", "Cálculo Diferencial", "Estadística y Probabilidad",
    "Álgebra Lineal", "Cálculo Multivariado", "Matemáticas Especiales",
    "Prefísica", "Física Mecánica", "Lógica", "Programación I",
    "Circuitos Eléctricos I", "Circuitos Eléctricos II",
    "Electricidad y Magnetismo", "Oscilaciones y Ondas",
    "Análisis de Señales y Sistemas",
]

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
    in_deg = dict(in_deg)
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
    topo = topological_sort(nodes, adj, in_deg)
    dist = {n: 1 for n in nodes}
    prev = {n: None for n in nodes}
    for u in topo:
        for v in adj[u]:
            if dist[u] + 1 > dist[v]:
                dist[v] = dist[u] + 1
                prev[v] = u
    end = max(dist, key=lambda n: dist[n])
    path = []
    cur = end
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return dist[end], path


def topological_layers(nodes, adj, in_deg):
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
    """Schedule courses respecting topological layer order, max `limit` per semester."""
    semesters = []
    for layer in layers:
        i = 0
        while i < len(layer):
            semesters.append(layer[i: i + limit])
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
    lp_len, lp_path = longest_path(COURSES, adj, in_deg)
    layers = topological_layers(COURSES, adj, in_deg)
    min_semesters = len(layers)
    max_parallel = max(len(l) for l in layers)
    sched2 = schedule_with_limit(layers, 2)
    sched3 = schedule_with_limit(layers, 3)
    mat = adjacency_matrix(COURSES, PREREQ_EDGES)

    vis_nodes = [{"id": i, "label": n} for i, n in enumerate(COURSES)]
    idx = {n: i for i, n in enumerate(COURSES)}
    vis_edges = [{"from": idx[u], "to": idx[v], "arrows": "to"} for u, v in PREREQ_EDGES]

    lp_set = set()
    for k in range(len(lp_path) - 1):
        lp_set.add((lp_path[k], lp_path[k + 1]))
    for e in vis_edges:
        src, dst = COURSES[e["from"]], COURSES[e["to"]]
        if (src, dst) in lp_set:
            e["color"] = {"color": "#f59e0b", "highlight": "#fbbf24"}
            e["width"] = 3

    lp_node_set = set(lp_path)
    for node in vis_nodes:
        if node["label"] in lp_node_set:
            node["color"] = {"background": "#f59e0b", "border": "#d97706"}
            node["font"] = {"color": "#000000"}

    return {
        "nodes": vis_nodes, "edges": vis_edges, "courses": COURSES,
        "adj_matrix": mat,
        "longest_path": {"length": lp_len, "path": lp_path},
        "min_semesters": min_semesters, "layers": layers,
        "max_parallel": max_parallel,
        "schedule_2": sched2, "schedule_3": sched3,
    }


# ---------------------------------------------------------------------------
# CASE 2 – Sums & Products puzzle (8x8 grid — exact data from the activity)
# ---------------------------------------------------------------------------
# Row results  (right border):    15, 24, 19, 42, 16, 15, 15, 24
# Column results (bottom border): 22, 24, 19, 15, 32, 20, 55, 36
#
# Verified solution:
#   Row 1: V11=1,  V12=15  →  1×15 = 15  ✓
#   Row 2: V21=22, V23=2   →  22+2 = 24  ✓
#   Row 3: V32=9,  V34=10  →  9+10 = 19  ✓
#   Row 4: V43=17, V45=25  →  17+25 = 42 ✓
#   Row 5: V54=5,  V57=11  →  5+11 = 16  ✓
#   Row 6: V65=7,  V66=8   →  7+8 = 15   ✓
#   Row 7: V77=5,  V78=3   →  5×3 = 15   ✓
#   Row 8: V86=12, V88=12  →  12+12 = 24 ✓
#   Col 1: V11=1,  V21=22  →  1×22 = 22  ✓
#   Col 2: V12=15, V32=9   →  15+9 = 24  ✓
#   Col 3: V23=2,  V43=17  →  2+17 = 19  ✓
#   Col 4: V34=10, V54=5   →  10+5 = 15  ✓
#   Col 5: V45=25, V65=7   →  25+7 = 32  ✓
#   Col 6: V66=8,  V86=12  →  8+12 = 20  ✓
#   Col 7: V57=11, V77=5   →  11×5 = 55  ✓
#   Col 8: V78=3,  V88=12  →  3×12 = 36  ✓

PUZZLE_ROW_RESULTS = [15, 24, 19, 42, 16, 15, 15, 24]
PUZZLE_COL_RESULTS = [22, 24, 19, 15, 32, 20, 55, 36]

PUZZLE_GRID = [
    [1,    15,   None, None, None, None, None, None],
    [22,   None, 2,    None, None, None, None, None],
    [None, 9,    None, 10,   None, None, None, None],
    [None, None, 17,   None, 25,   None, None, None],
    [None, None, None, 5,    None, None, 11,   None],
    [None, None, None, None, 7,    8,    None, None],
    [None, None, None, None, None, None, 5,    3   ],
    [None, None, None, None, None, 12,   None, 12  ],
]

ROW_OPS = ['x', '+', '+', '+', '+', '+', 'x', '+']
COL_OPS = ['x', '+', '+', '+', '+', '+', 'x', 'x']

# Hamiltonian cycle (verified: traverses all 16 vertices exactly once)
HAMILTONIAN_CYCLE = [
    'V11', 'V21', 'V23', 'V43', 'V45', 'V65', 'V66', 'V86',
    'V88', 'V78', 'V77', 'V57', 'V54', 'V34', 'V32', 'V12', 'V11'
]

STEP_COLORS = [
    "#22d3ee", "#34d399", "#a3e635", "#fbbf24",
    "#fb923c", "#c084fc", "#f472b6", "#60a5fa",
    "#4ade80", "#facc15", "#f87171", "#818cf8",
    "#fb7185", "#2dd4bf", "#e879f9", "#38bdf8",
]

NODE_ROW_COLORS = [
    "#60a5fa", "#34d399", "#f472b6", "#c084fc",
    "#fb923c", "#22d3ee", "#a3e635", "#facc15",
]


def _op_label(a, b, target, op):
    sym = '×' if op == 'x' else '+'
    return f"{a}{sym}{b}={target}"


def solve_case2():
    n = 8
    grid = PUZZLE_GRID
    row_res = PUZZLE_ROW_RESULTS
    col_res = PUZZLE_COL_RESULTS

    row_results_disp = []
    for r in range(n):
        vals = [grid[r][c] for c in range(n) if grid[r][c] is not None]
        a, b = vals[0], vals[1]
        lbl = _op_label(a, b, row_res[r], ROW_OPS[r])
        row_results_disp.append({"value": row_res[r], "op": ROW_OPS[r], "desc": lbl})

    col_results_disp = []
    for c in range(n):
        vals = [grid[r][c] for r in range(n) if grid[r][c] is not None]
        a, b = vals[0], vals[1]
        lbl = _op_label(a, b, col_res[c], COL_OPS[c])
        col_results_disp.append({"value": col_res[c], "op": COL_OPS[c], "desc": lbl})

    puzzle_display = {
        "grid": grid, "n_rows": n, "n_cols": n,
        "row_results": row_results_disp,
        "col_results": col_results_disp,
    }

    # Build ham edge step lookup
    ham_step_map = {}
    for i in range(len(HAMILTONIAN_CYCLE) - 1):
        key = frozenset([HAMILTONIAN_CYCLE[i], HAMILTONIAN_CYCLE[i + 1]])
        ham_step_map[key] = i

    # Vis.js nodes
    vis_nodes = []
    for r in range(n):
        col_fill = NODE_ROW_COLORS[r]
        for c in range(n):
            if grid[r][c] is not None:
                nid = f"V{r+1}{c+1}"
                vis_nodes.append({
                    "id": nid,
                    "label": f"{nid}\n({grid[r][c]})",
                    "group": f"row{r}",
                    "color": {
                        "background": col_fill + "33",
                        "border": col_fill,
                        "highlight": {"background": col_fill + "77", "border": col_fill},
                    },
                    "font": {"color": col_fill, "size": 14, "bold": True},
                    "borderWidth": 2,
                    "shape": "circle",
                    "size": 28,
                    "title": f"Vértice {nid}, valor: {grid[r][c]}",
                })

    vis_edges = []
    eid = 0

    # Row edges
    for r in range(n):
        row_nodes = [(c, grid[r][c]) for c in range(n) if grid[r][c] is not None]
        if len(row_nodes) == 2:
            (c1, v1), (c2, v2) = row_nodes
            a, b = f"V{r+1}{c1+1}", f"V{r+1}{c2+1}"
            lbl = _op_label(v1, v2, row_res[r], ROW_OPS[r])
            key = frozenset([a, b])
            step = ham_step_map.get(key)
            is_ham = step is not None
            color = STEP_COLORS[step % len(STEP_COLORS)] if is_ham else "#1e3a5f"
            vis_edges.append({
                "id": eid, "from": a, "to": b,
                "label": lbl + (f" [{step+1}]" if is_ham else ""),
                "arrows": "", "edge_type": "row",
                "color": {"color": color, "highlight": color},
                "width": 4 if is_ham else 1,
                "dashes": not is_ham,
                "font": {"color": color, "size": 11, "background": "#050d1a"},
                "ham_step": step,
            })
            eid += 1

    # Col edges
    for c in range(n):
        col_nodes = [(r, grid[r][c]) for r in range(n) if grid[r][c] is not None]
        if len(col_nodes) == 2:
            (r1, v1), (r2, v2) = col_nodes
            a, b = f"V{r1+1}{c+1}", f"V{r2+1}{c+1}"
            lbl = _op_label(v1, v2, col_res[c], COL_OPS[c])
            key = frozenset([a, b])
            step = ham_step_map.get(key)
            is_ham = step is not None
            color = STEP_COLORS[step % len(STEP_COLORS)] if is_ham else "#1e3a5f"
            vis_edges.append({
                "id": eid, "from": a, "to": b,
                "label": lbl + (f" [{step+1}]" if is_ham else ""),
                "arrows": "", "edge_type": "col",
                "color": {"color": color, "highlight": color},
                "width": 4 if is_ham else 1,
                "dashes": not is_ham,
                "font": {"color": color, "size": 11, "background": "#050d1a"},
                "ham_step": step,
            })
            eid += 1

    # Extra edges (Otras aristas)
    existing_edges = set()
    for e in vis_edges:
        existing_edges.add(frozenset([e["from"], e["to"]]))
        
    for i in range(len(vis_nodes)):
        for j in range(i + 1, len(vis_nodes)):
            a = vis_nodes[i]["id"]
            b = vis_nodes[j]["id"]
            key = frozenset([a, b])
            if key not in existing_edges:
                vis_edges.append({
                    "id": eid, "from": a, "to": b,
                    "label": "",
                    "arrows": "", "edge_type": "extra",
                    "color": {"color": "#1e3a5f55", "highlight": "#1e3a5f88"},
                    "width": 1,
                    "dashes": False,
                })
                eid += 1

    ham_edges_detail = []
    for i in range(len(HAMILTONIAN_CYCLE) - 1):
        a, b = HAMILTONIAN_CYCLE[i], HAMILTONIAN_CYCLE[i + 1]
        edge = next((e for e in vis_edges
                     if frozenset([e["from"], e["to"]]) == frozenset([a, b])), None)
        if edge:
            lbl_clean = edge["label"].split(" [")[0]
            ham_edges_detail.append({
                "from": a, "to": b, "label": lbl_clean,
                "step": i + 1,
                "color": STEP_COLORS[i % len(STEP_COLORS)],
            })

    return {
        "nodes": vis_nodes,
        "edges": vis_edges,
        "puzzle": puzzle_display,
        "hamiltonian_cycle": HAMILTONIAN_CYCLE,
        "ham_edges_detail": ham_edges_detail,
        "n_cycles": 1,
        "is_hamiltonian": True,
        "cycle_lengths": [16],
        "row_ops": ROW_OPS,
        "col_ops": COL_OPS,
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
    app.run(debug=True, port=5500)
