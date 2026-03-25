/* ─────────────────────────────────────────
   Tab Switching
───────────────────────────────────────── */
function switchTab(tab) {
  document.querySelectorAll('.tab-btn').forEach(b => {
    b.classList.remove('active');
    b.setAttribute('aria-selected', 'false');
  });
  document.querySelectorAll('.panel').forEach(p => p.classList.remove('active'));

  document.getElementById(`tab-${tab}-btn`).classList.add('active');
  document.getElementById(`tab-${tab}-btn`).setAttribute('aria-selected', 'true');
  document.getElementById(`panel-${tab}`).classList.add('active');
}

/* ─────────────────────────────────────────
   vis.js Network Options Helpers
───────────────────────────────────────── */
const BASE_NODE_OPTS = {
  shape: 'box',
  color: { background: '#112240', border: '#1e6fa5', highlight: { background: '#1a3560', border: '#22d3ee' } },
  font: { color: '#e2eaf4', size: 13, face: 'Inter, sans-serif' },
  borderWidth: 1.5,
  borderWidthSelected: 2.5,
  margin: 10,
  shadow: { enabled: true, color: 'rgba(0,0,0,0.4)', size: 8 },
};

const BASE_EDGE_OPTS = {
  color: { color: '#1e6fa5', highlight: '#22d3ee' },
  width: 1.5,
  smooth: { type: 'curvedCW', roundness: 0.15 },
  font: { color: '#7fa7cc', size: 11, face: 'Inter, sans-serif', background: '#0d1b2e' },
  arrows: { to: { enabled: true, scaleFactor: 0.7 } },
};

const NETWORK_OPTIONS = {
  nodes: BASE_NODE_OPTS,
  edges: BASE_EDGE_OPTS,
  physics: {
    enabled: true,
    solver: 'hierarchicalRepulsion',
    hierarchicalRepulsion: { centralGravity: 0.1, springLength: 140, nodeDistance: 170 },
    stabilization: { iterations: 200 },
  },
  layout: { hierarchical: { enabled: true, direction: 'LR', sortMethod: 'directed', levelSeparation: 200, nodeSpacing: 140 } },
  interaction: { hover: true, tooltipDelay: 150, zoomView: true, dragView: true },
};

const NETWORK_OPTIONS_FORCE = {
  nodes: { ...BASE_NODE_OPTS, shape: 'circle', size: 40, font: { color: '#e2eaf4', size: 18, face: 'Inter, sans-serif' } },
  edges: { ...BASE_EDGE_OPTS, smooth: { type: 'curvedCW', roundness: 0.2 }, font: { color: '#7fa7cc', size: 12, background: '#0d1b2e' } },
  physics: {
    enabled: true,
    solver: 'repulsion',
    repulsion: { nodeDistance: 200, springLength: 200, springConstant: 0.05, damping: 0.09, centralGravity: 0.1 },
    stabilization: { iterations: 400, fit: true },
  },
  interaction: { hover: true, zoomView: true, dragView: true },
};

/* ─────────────────────────────────────────
   CASE 1 – Prerequisites Graph
───────────────────────────────────────── */
let case1Network = null;
let case1Nodes = null;
let case1Edges = null;
let currentCase1Data = null;
let case1Anim = null;
let case1Step = 0;

function animateCase1(step) {
  if (!currentCase1Data || !case1Nodes || !case1Edges) return;
  const lp = currentCase1Data.longest_path.path;
  
  const nodeUpdates = [];
  currentCase1Data.nodes.forEach(n => {
    const pathIdx = lp.indexOf(n.label);
    if (pathIdx !== -1 && pathIdx <= step) {
      nodeUpdates.push({
        id: n.id,
        color: { background: '#f59e0b', border: '#d97706' },
        font: { color: '#000000' },
        borderWidth: 3
      });
    } else {
      nodeUpdates.push({
        id: n.id,
        color: BASE_NODE_OPTS.color,
        font: BASE_NODE_OPTS.font,
        borderWidth: BASE_NODE_OPTS.borderWidth
      });
    }
  });
  case1Nodes.update(nodeUpdates);

  const edgeUpdates = [];
  currentCase1Data.edges.forEach(e => {
    const fromLabel = currentCase1Data.courses[e.from];
    const toLabel = currentCase1Data.courses[e.to];
    let inPathIndex = -1;
    for (let i = 0; i < lp.length - 1; i++) {
      if (lp[i] === fromLabel && lp[i+1] === toLabel) {
        inPathIndex = i;
        break;
      }
    }
    
    if (inPathIndex !== -1 && inPathIndex < step) {
      edgeUpdates.push({
        id: e.id,
        color: { color: '#f59e0b', highlight: '#fbbf24' },
        width: 3
      });
    } else {
      edgeUpdates.push({
        id: e.id,
        color: BASE_EDGE_OPTS.color,
        width: BASE_EDGE_OPTS.width
      });
    }
  });
  case1Edges.update(edgeUpdates);
}

function playCase1Animation() {
  if (case1Anim) {
    clearInterval(case1Anim);
    case1Anim = null;
    const btn = document.getElementById('btn-play-case1');
    if (btn) btn.textContent = '▶ Animar camino';
    return;
  }
  
  if (!currentCase1Data) return;
  const lp = currentCase1Data.longest_path.path;
  case1Step = 0;
  resetCase1Animation(); // clear to base
  animateCase1(case1Step); // show step 0
  
  const btn = document.getElementById('btn-play-case1');
  if (btn) btn.textContent = '⏹ Detener';
  
  case1Anim = setInterval(() => {
    case1Step++;
    animateCase1(case1Step);
    if (case1Step >= lp.length) {
      clearInterval(case1Anim);
      case1Anim = null;
      if (btn) btn.textContent = '▶ Animar camino';
    }
  }, 600);
}

function resetCase1Animation() {
  if (case1Anim) { clearInterval(case1Anim); case1Anim = null; }
  const btn = document.getElementById('btn-play-case1');
  if (btn) btn.textContent = '▶ Animar camino';
  if (!currentCase1Data) return;
  
  const nodeUpdates = currentCase1Data.nodes.map(n => ({
    id: n.id,
    color: n.color || BASE_NODE_OPTS.color,
    font: n.font || BASE_NODE_OPTS.font,
    borderWidth: n.borderWidth || BASE_NODE_OPTS.borderWidth
  }));
  case1Nodes.update(nodeUpdates);
  
  const edgeUpdates = currentCase1Data.edges.map(e => ({
    id: e.id,
    color: e.color || BASE_EDGE_OPTS.color,
    width: e.width || BASE_EDGE_OPTS.width
  }));
  case1Edges.update(edgeUpdates);
}

async function loadCase1() {
  const data = await fetch('/api/case1?t=' + Date.now()).then(r => r.json());
  
  // Assign ids explicitly
  data.edges.forEach((e, i) => { if (e.id === undefined) e.id = 'e' + i; });
  data.nodes.forEach((n, i) => { if (n.id === undefined) n.id = i; });
  currentCase1Data = data;

  // Render graph
  const container = document.getElementById('graph1');
  case1Nodes = new vis.DataSet(data.nodes);
  case1Edges = new vis.DataSet(data.edges);
  case1Network = new vis.Network(
    container,
    { nodes: case1Nodes, edges: case1Edges },
    NETWORK_OPTIONS
  );

  // Fit after stabilization (with fallback timeout)
  case1Network.once('stabilized', () => case1Network.fit({ animation: { duration: 600, easingFunction: 'easeInOutQuad' } }));
  setTimeout(() => case1Network.fit({ animation: { duration: 800, easingFunction: 'easeInOutQuad' } }), 1500);

  // Result Cards
  renderCase1Cards(data);

  // Topological Layers
  renderLayers(data.layers);

  // Adjacency Matrix
  renderAdjMatrix(data.courses, data.adj_matrix);
}

function renderCase1Cards(data) {
  const lp = data.longest_path;
  const sched2 = data.schedule_2;
  const sched3 = data.schedule_3;

  document.getElementById('card-longest').outerHTML = makeCard({
    id: 'card-longest',
    icon: '🛤️',
    title: 'Camino más largo',
    value: `${lp.length} materias`,
    desc: 'Ruta crítica que no debes reprobar',
    accent: '#f59e0b',
    list: lp.path.map((c, i) => ({ idx: i + 1, text: c })),
  });

  document.getElementById('card-minsem').outerHTML = makeCard({
    id: 'card-minsem',
    icon: '📅',
    title: 'Semestres mínimos',
    value: `${data.min_semesters} sem.`,
    desc: `Sin límite de materias: ${data.layers.map((l, i) => `S${i + 1}(${l.length})`).join(', ')}`,
    accent: '#22d3ee',
  });

  document.getElementById('card-maxpar').outerHTML = makeCard({
    id: 'card-maxpar',
    icon: '⚡',
    title: 'Máx. materias simultáneas',
    value: `${data.max_parallel}`,
    desc: 'Mayor capa en el grafo topológico',
    accent: '#a78bfa',
  });

  document.getElementById('card-sched2').outerHTML = makeCard({
    id: 'card-sched2',
    icon: '📖',
    title: '2 materias/semestre',
    value: `${sched2.length} sem.`,
    desc: 'Semestres necesarios respetando cadena de prerrequisitos',
    accent: '#34d399',
    list: sched2.map((s, i) => ({ idx: `S${i + 1}`, text: s.join(', ') })),
  });

  document.getElementById('card-sched3').outerHTML = makeCard({
    id: 'card-sched3',
    icon: '📚',
    title: '3 materias/semestre',
    value: `${sched3.length} sem.`,
    desc: 'Semestres necesarios respetando cadena de prerrequisitos',
    accent: '#f472b6',
    list: sched3.map((s, i) => ({ idx: `S${i + 1}`, text: s.join(', ') })),
  });
}

function makeCard({ id, icon, title, value, desc, accent, list }) {
  const listHtml = list
    ? `<ul class="card-list">${list.map(l =>
        `<li><span class="idx">${l.idx}.</span>${escHtml(l.text)}</li>`
      ).join('')}</ul>`
    : '';

  return `<div class="result-card" id="${id}" style="--accent-color:${accent}">
    <div class="card-icon">${icon}</div>
    <div class="card-title">${title}</div>
    <div class="card-value">${value}</div>
    <div class="card-desc">${escHtml(desc)}</div>
    ${listHtml}
  </div>`;
}

function renderLayers(layers) {
  const container = document.getElementById('layers-container');
  container.innerHTML = layers.map((layer, i) => `
    <div class="layer-col">
      <div class="layer-label">Semestre ${i + 1}</div>
      <ul>${layer.map(c => `<li>${escHtml(c)}</li>`).join('')}</ul>
    </div>
  `).join('');
}

function renderAdjMatrix(courses, matrix) {
  const short = courses.map(c => abbrev(c));
  const n = courses.length;

  let html = '<table class="matrix-table">';
  // Header row
  html += '<thead><tr><th>↓ origen / destino →</th>';
  short.forEach(s => { html += `<th title="${s}">${s}</th>`; });
  html += '</tr></thead><tbody>';

  // Data rows
  matrix.forEach((row, i) => {
    html += `<tr><td title="${courses[i]}">${short[i]}</td>`;
    row.forEach(val => {
      html += val === 1
        ? `<td class="one">1</td>`
        : `<td class="zero">0</td>`;
    });
    html += '</tr>';
  });

  html += '</tbody></table>';
  document.getElementById('adj-matrix-container').innerHTML = html;
}

/* ─────────────────────────────────────────
   CASE 2 – Sums & Products Graph
───────────────────────────────────────── */

let case2Network = null;
let case2Edges = null;
let case2Nodes = null;
let currentCase2Data = null;
let extraEdgesVisible = true;
let rowEdgesVisible = true;
let colEdgesVisible = true;
let isSequentialLayout = false;
let case2Anim = null;
let case2Step = 0;

function updateCase2EdgesVisibility() {
  if (!case2Edges || !currentCase2Data) return;
  const updates = [];
  currentCase2Data.edges.forEach(e => {
    let isHidden = false;
    if (e.edge_type === 'extra') isHidden = !extraEdgesVisible;
    if (e.edge_type === 'row') isHidden = !rowEdgesVisible;
    if (e.edge_type === 'col') isHidden = !colEdgesVisible;
    updates.push({ id: e.id, hidden: isHidden });
  });
  case2Edges.update(updates);
}

function toggleCase2EdgeType(type) {
  if (!case2Edges) return;
  if (type === 'row') rowEdgesVisible = !rowEdgesVisible;
  if (type === 'col') colEdgesVisible = !colEdgesVisible;
  updateCase2EdgesVisibility();
  
  const btn = document.getElementById('toggle-' + type + '-btn');
  if (btn) btn.style.opacity = (type === 'row' ? rowEdgesVisible : colEdgesVisible) ? '1' : '0.5';
}

function toggleExtraEdges() {
  if (!case2Edges) return;
  extraEdgesVisible = !extraEdgesVisible;
  updateCase2EdgesVisibility();
  
  const btn = document.getElementById('toggle-edges-btn');
  if (btn) {
    btn.textContent = extraEdgesVisible ? 'Ocultar otras aristas' : 'Mostrar otras aristas';
  }
}

function animateCase2(step) {
  if (!currentCase2Data || !case2Nodes || !case2Edges) return;
  const ham = currentCase2Data.hamiltonian_cycle;
  
  const nodeUpdates = [];
  currentCase2Data.nodes.forEach(n => {
    const pathIdx = ham.indexOf(n.id);
    if (pathIdx !== -1 && pathIdx <= step) {
      const stepColor = HAM_STEP_COLORS[pathIdx % HAM_STEP_COLORS.length];
      nodeUpdates.push({
        id: n.id,
        color: { background: stepColor.color, border: stepColor.highlight },
        font: { color: '#091524', size: 16, bold: true, face: 'Inter, sans-serif' },
        borderWidth: 3
      });
    } else {
      nodeUpdates.push({ id: n.id, color: n.color, font: n.font, borderWidth: n.borderWidth });
    }
  });
  case2Nodes.update(nodeUpdates);
  
  const edgeUpdates = [];
  currentCase2Data.edges.forEach(e => {
    let inPathIndex = -1;
    for (let i = 0; i < ham.length - 1; i++) {
      if ((ham[i] === e.from && ham[i+1] === e.to) || (ham[i] === e.to && ham[i+1] === e.from)) {
        inPathIndex = i;
        break;
      }
    }
    
    let isHidden = false;
    if (e.edge_type === 'extra') isHidden = !extraEdgesVisible;
    if (e.edge_type === 'row') isHidden = !rowEdgesVisible;
    if (e.edge_type === 'col') isHidden = !colEdgesVisible;

    if (inPathIndex !== -1 && inPathIndex < step) {
      const stepColor = HAM_STEP_COLORS[inPathIndex % HAM_STEP_COLORS.length];
      edgeUpdates.push({
        id: e.id,
        color: { color: stepColor.color, highlight: stepColor.highlight },
        width: 5,
        hidden: isHidden
      });
    } else {
      edgeUpdates.push({ id: e.id, color: e.color, width: e.width, hidden: isHidden });
    }
  });
  case2Edges.update(edgeUpdates);
}

function playCase2Animation() {
  if (case2Anim) {
    clearInterval(case2Anim);
    case2Anim = null;
    const btn = document.getElementById('btn-play-case2');
    if (btn) btn.textContent = '▶ Animar recorrido';
    return;
  }
  if (!currentCase2Data || !currentCase2Data.hamiltonian_cycle) return;
  const ham = currentCase2Data.hamiltonian_cycle;
  
  resetCase2Animation(true);
  case2Step = 0;
  animateCase2(case2Step);
  
  const btn = document.getElementById('btn-play-case2');
  if (btn) btn.textContent = '⏹ Detener';
  
  case2Anim = setInterval(() => {
    case2Step++;
    animateCase2(case2Step);
    if (case2Step >= ham.length) {
      clearInterval(case2Anim);
      case2Anim = null;
      if (btn) btn.textContent = '▶ Animar recorrido';
    }
  }, 600);
}

function resetCase2Animation(keepLayout = false) {
  if (case2Anim) { clearInterval(case2Anim); case2Anim = null; }
  const btn = document.getElementById('btn-play-case2');
  if (btn) btn.textContent = '▶ Animar recorrido';
  if (!currentCase2Data) return;
  
  const nodeUpdates = currentCase2Data.nodes.map(n => ({
    id: n.id, color: n.color, font: n.font, borderWidth: n.borderWidth
  }));
  case2Nodes.update(nodeUpdates);
  
  const edgeUpdates = currentCase2Data.edges.map(e => {
    let isHidden = false;
    if (e.edge_type === 'extra') isHidden = !extraEdgesVisible;
    if (e.edge_type === 'row') isHidden = !rowEdgesVisible;
    if (e.edge_type === 'col') isHidden = !colEdgesVisible;
    return { id: e.id, color: e.color, width: e.width, hidden: isHidden };
  });
  case2Edges.update(edgeUpdates);
  
  if (isSequentialLayout) {
     isSequentialLayout = false;
     toggleLayout();
  }
}

function toggleLayout() {
  if (!case2Network || !case2Nodes || !currentCase2Data) return;
  isSequentialLayout = !isSequentialLayout;
  
  const updates = [];
  const R = 340;
  
  if (isSequentialLayout) {
    const ham = currentCase2Data.hamiltonian_cycle;
    if (ham && ham.length > 0) {
      const n = ham.length - 1; // last node is same as first
      for (let i = 0; i < n; i++) {
        // Create an angle that starts from top (-Math.PI / 2) and goes clockwise
        const angle = (2 * Math.PI * i) / n - Math.PI / 2;
        const stepColor = HAM_STEP_COLORS[i % HAM_STEP_COLORS.length];
        updates.push({
          id: ham[i],
          x: R * Math.cos(angle),
          y: R * Math.sin(angle),
          color: { background: stepColor.color, border: stepColor.highlight },
          font: { color: '#091524', size: 16, bold: true, face: 'Inter, sans-serif' }
        });
      }
    }
  } else {
    // Original circular layout based on index in nodes array
    const total = currentCase2Data.nodes.length;
    currentCase2Data.nodes.forEach((node, i) => {
      const angle = (2 * Math.PI * i) / total - Math.PI / 2;
      updates.push({
        id: node.id,
        x: R * Math.cos(angle),
        y: R * Math.sin(angle),
        color: node.color,
        font: node.font
      });
    });
  }
  
  case2Network.setOptions({ physics: { enabled: false } });
  case2Nodes.update(updates);
  case2Network.fit({ animation: { duration: 600, easingFunction: 'easeInOutQuad' } });
  
  const btn = document.getElementById('toggle-layout-btn');
  if (btn) {
    btn.textContent = isSequentialLayout ? 'Diseño original' : 'Ver secuencial';
  }
}


// Vivid palette for each step of the Hamiltonian cycle (6 steps)
const HAM_STEP_COLORS = [
  { color: '#22d3ee', highlight: '#67e8f9' },  // step 1 – cyan
  { color: '#34d399', highlight: '#6ee7b7' },  // step 2 – emerald
  { color: '#a3e635', highlight: '#d9f99d' },  // step 3 – lime
  { color: '#fbbf24', highlight: '#fde68a' },  // step 4 – amber
  { color: '#fb923c', highlight: '#fdba74' },  // step 5 – orange
  { color: '#c084fc', highlight: '#e9d5ff' },  // step 6 – violet
];

async function loadCase2() {
  const data = await fetch('/api/case2?t=' + Date.now()).then(r => r.json());
  currentCase2Data = data;

  renderPuzzleGrid(data.puzzle);
  renderPuzzleOps(data.puzzle);

  // Circular initial positions
  const R = 320; // Increased radius for 16 nodes
  data.nodes.forEach((node, i) => {
    // Separate nodes into two groups roughly for better bipartite layout
    const total = data.nodes.length;
    const angle = (2 * Math.PI * i) / total - Math.PI / 2;
    node.x = R * Math.cos(angle);
    node.y = R * Math.sin(angle);
  });

  // Apply step-based colors to Hamiltonian cycle edges & nodes
  const ham = data.hamiltonian_cycle;
  if (ham && ham.length > 1) {
    // Map each directed pair to its step index
    const stepMap = {};
    for (let i = 0; i < ham.length - 1; i++) {
      stepMap[`${ham[i]}-${ham[i + 1]}`] = i;
      stepMap[`${ham[i + 1]}-${ham[i]}`] = i;
    }

    data.edges.forEach(e => {
      const step = stepMap[`${e.from}-${e.to}`] !== undefined
        ? stepMap[`${e.from}-${e.to}`]
        : stepMap[`${e.to}-${e.from}`] !== undefined
          ? stepMap[`${e.to}-${e.from}`]
          : null;

      if (step !== null) {
        const c = HAM_STEP_COLORS[step % HAM_STEP_COLORS.length];
        e.color = { color: c.color, highlight: c.highlight };
        e.width = 5;
        e.label = (e.label ? e.label + '  ' : '') + `[${step + 1}]`;
        e.font = { color: c.color, size: 13, background: '#0a1828' };
      } else {
        e.color = { color: '#1e3a5f' };
        e.width = 1;
        e.font = { color: '#2d4a6a', size: 10, background: '#0a1828' };
      }
    });

    // Tint each node with its departing cycle step color
    const nodeColor = {};
    for (let i = 0; i < ham.length - 1; i++) {
      nodeColor[ham[i]] = HAM_STEP_COLORS[i % HAM_STEP_COLORS.length];
    }
    data.nodes.forEach(node => {
      const c = nodeColor[node.id];
      if (c) {
        node.color = {
          background: c.color + '28',
          border: c.color,
          highlight: { background: c.highlight + '55', border: c.highlight },
        };
        node.font = { color: c.color, size: 18, face: 'Inter, sans-serif' };
        node.borderWidth = 3;
      }
    });
  }

  const container = document.getElementById('graph2');
  case2Nodes = new vis.DataSet(data.nodes);
  case2Edges = new vis.DataSet(data.edges);
  case2Network = new vis.Network(
    container,
    { nodes: case2Nodes, edges: case2Edges },
    NETWORK_OPTIONS_FORCE
  );
  case2Network.once('stabilized', () => {
    case2Network.setOptions({ physics: { enabled: false } });
    case2Network.fit({ animation: { duration: 600, easingFunction: 'easeInOutQuad' } });
  });

  renderHamResult(data);
}

function renderPuzzleGrid(puzzle) {
  const grid = puzzle.grid;
  const rowRes = puzzle.row_results;
  const colRes = puzzle.col_results;
  const rows = puzzle.n_rows;
  const cols = puzzle.n_cols;
  const totalCols = cols + 1; // +1 for row result

  const container = document.getElementById('puzzle-grid');
  container.style.gridTemplateColumns = `repeat(${totalCols}, 1fr)`;

  let cells = [];
  // Data rows
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const val = grid[r][c];
      if (val !== null) {
        cells.push(`<div class="pg-cell number">${val}</div>`);
      } else {
        cells.push(`<div class="pg-cell empty">—</div>`);
      }
    }
    // Row result
    const rr = rowRes[r];
    cells.push(`<div class="pg-cell result-row" title="${escHtml(rr.desc)}">${rr.value}</div>`);
  }
  // Column results row
  for (let c = 0; c < cols; c++) {
    const cr = colRes[c];
    cells.push(`<div class="pg-cell result-col" title="${escHtml(cr.desc)}">${cr.value}</div>`);
  }
  cells.push(`<div class="pg-cell empty"></div>`);

  container.innerHTML = cells.join('');
}

function renderPuzzleOps(puzzle) {
  const container = document.getElementById('puzzle-ops');
  const rows = puzzle.row_results;
  const cols = puzzle.col_results;

  const opClass = op => op === '+' ? 'plus' : 'times';
  const opSymbol = op => op === '+' ? '+' : '×';

  let html = '<div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:var(--text-muted);margin-bottom:0.5rem;">Filas</div>';
  rows.forEach((r, i) => {
    html += `<div class="op-item"><span class="op-badge ${opClass(r.op)} row">F${i+1}</span><span class="op-badge ${opClass(r.op)}">${opSymbol(r.op)}</span>${escHtml(r.desc)}</div>`;
  });
  html += '<div style="font-size:0.7rem;font-weight:700;text-transform:uppercase;letter-spacing:0.1em;color:var(--text-muted);margin:0.75rem 0 0.5rem;">Columnas</div>';
  cols.forEach((c, i) => {
    html += `<div class="op-item"><span class="op-badge ${opClass(c.op)} col">C${i+1}</span><span class="op-badge ${opClass(c.op)}">${opSymbol(c.op)}</span>${escHtml(c.desc)}</div>`;
  });

  container.innerHTML = html;
}

function renderHamResult(data) {
  const ham = data.hamiltonian_cycle;
  const detail = data.ham_edges_detail;
  const card = document.getElementById('ham-result');
  card.classList.remove('skeleton');

  if (!ham || ham.length === 0) {
    card.innerHTML = '<p style="color:var(--text-muted)">No se encontró ciclo Hamiltoniano en el grafo.</p>';
    return;
  }

  const pathHtml = ham.map((n, i) => {
    const isLast = i === ham.length - 1;
    const nodeHtml = `<span class="ham-node">${n}</span>`;
    return isLast ? nodeHtml : nodeHtml + `<span class="ham-arrow">→</span>`;
  }).join('');

  const detailHtml = detail.map(e =>
    `<li>${e.from} → ${e.to}: <strong>${escHtml(e.label)}</strong></li>`
  ).join('');

  card.innerHTML = `
    <div style="margin-bottom:0.75rem;">
      <div class="card-title">Ciclo Hamiltoniano encontrado</div>
      <div class="card-desc" style="color:var(--text-secondary)">Visita cada nodo exactamente una vez y regresa al origen</div>
    </div>
    <div class="ham-cycle-path">${pathHtml}</div>
    <ul class="ham-detail-list">${detailHtml}</ul>
  `;
}

/* ─────────────────────────────────────────
   Utilities
───────────────────────────────────────── */
function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// Abbreviate long course names for the matrix
function abbrev(name) {
  const map = {
    'Precálculo': 'Pre',
    'Cálculo Diferencial': 'CalcD',
    'Estadística y Probabilidad': 'EstP',
    'Álgebra Lineal': 'ÁlgL',
    'Cálculo Multivariado': 'CalcM',
    'Matemáticas Especiales': 'MatE',
    'Prefísica': 'PreF',
    'Física Mecánica': 'FísM',
    'Lógica': 'Lóg',
    'Programación I': 'Prog1',
    'Circuitos Eléctricos I': 'CE1',
    'Circuitos Eléctricos II': 'CE2',
    'Electricidad y Magnetismo': 'EyM',
    'Oscilaciones y Ondas': 'OyO',
    'Análisis de Señales y Sistemas': 'AxS',
  };
  return map[name] || name.substring(0, 5);
}

/* ─────────────────────────────────────────
   Init
───────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  loadCase1();
  loadCase2();
});
