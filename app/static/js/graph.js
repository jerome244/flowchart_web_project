let importLinesVisible = true;

function renderGraph(data) {
  const normalizeNodeId = n => typeof n === 'string' ? n : n.id;
  const nodeIds = (data.nodes || []).map(normalizeNodeId);
  const zipHash = data.zip_hash || nodeIds?.[0]?.split('/')?.[0] || 'unknown';

  const nodes = nodeIds.map(id => ({
    data: { id, label: id.split('/').pop() }
  }));

  const edges = (data.links || []).map((link, i) => {
    if (Array.isArray(link) && link.length === 2) {
      return { data: { source: normalizeNodeId(link[0]), target: normalizeNodeId(link[1]) } };
    } else if (typeof link === 'object' && link.source && link.target) {
      return { data: { source: normalizeNodeId(link.source), target: normalizeNodeId(link.target) } };
    } else {
      console.warn(`⚠️ Invalid edge at index ${i}:`, link);
      return null;
    }
  }).filter(Boolean);

  const elements = [...nodes, ...edges];

  const style = [
    {
      selector: 'node',
      style: {
        'label': 'data(label)',
        'background-color': '#0074D9',
        'color': '#fff',
        'text-valign': 'center',
        'text-halign': 'center',
        'font-size': '10px',
        'text-outline-color': '#0074D9',
        'text-outline-width': '2px'
      }
    },
    {
      selector: 'node.hidden',
      style: {
        'display': 'none'
      }
    },
    {
      selector: 'edge',
      style: {
        'width': 2,
        'line-color': '#aaa',
        'target-arrow-shape': 'triangle',
        'target-arrow-color': '#aaa',
        'curve-style': 'bezier'
      }
    }
  ];


  try {
    // ✅ Expose Cytoscape instance globally
    window.cyGraph = cytoscape({
      container: document.getElementById('graph'),
      elements: elements,
      style: style,
      layout: { name: 'dagre' }
    });

    const cy = window.cyGraph;

    
    const container = document.getElementById('graph');
    window.codeBoxes = {};


    // 📦 Code preview logic
    cy.on('tap', 'node', async function (evt) {
      const node = evt.target;
      const nodeId = node.id();

      if (codeBoxes[nodeId]) {
        codeBoxes[nodeId].remove();
        delete codeBoxes[nodeId];

        if (typeof connectMatchingFunctions === 'function') {
          setTimeout(connectMatchingFunctions, 100);
        }
        return;
      }

      if (typeof resizeLinkLayer === 'function') {
        resizeLinkLayer();
      }

      try {
        const res = await fetch(`/api/graph/code/${zipHash}/${encodeURIComponent(nodeId)}`);
        if (!res.ok) throw new Error("Network error");
        const json = await res.json();
        const source = json.source;

        const lines = source.split("\n");

        const pre = document.createElement("pre");
        pre.className = "code-preview";

        lines.forEach(lineText => {
          const lineDiv = document.createElement("div");
          lineDiv.classList.add("code-line");

          // ✅ Render trusted pre-highlighted HTML
          lineDiv.innerHTML = lineText;

          // 🔴 Handle import lines
          if (lineText.trim().startsWith("import") || lineText.trim().startsWith("from")) {
            lineDiv.classList.add("import-line");
            if (!importLinesVisible) {
              lineDiv.classList.add("hide-import-line");
            }
          }

          pre.appendChild(lineDiv);
        });

        const box = document.createElement("div");
        box.className = "code-box";
        box.appendChild(pre);

        container.appendChild(box);
        codeBoxes[nodeId] = box;

        if (typeof connectMatchingFunctions === 'function') {
          setTimeout(connectMatchingFunctions, 100);
        }

        const updatePosition = () => {
          const pos = node.renderedPosition();
          box.style.left = `${pos.x + 20}px`;
          box.style.top = `${pos.y}px`;
          box.style.transform = `scale(${cy.zoom()})`;
          box.style.transformOrigin = 'top left';
        };

        updatePosition();
        node.on('position', updatePosition);

      } catch (err) {
        console.error("Code fetch error:", err);
      }
    });

    cy.on('cxttap', 'node', function (evt) {
      const node = evt.target;
      const nodeId = node.id();

      // 1. Hide the node from the graph
      node.addClass('hidden');

      // 2. Remove its code box if it exists
      if (codeBoxes[nodeId]) {
        codeBoxes[nodeId].remove();
        delete codeBoxes[nodeId];
      }

      // 3. Redraw links
      if (typeof connectMatchingFunctions === 'function') {
        setTimeout(connectMatchingFunctions, 100);
      }

      // Prevent default right-click menu
      evt.originalEvent.preventDefault();
    });


    cy.on('render', () => {
      for (const nodeId in codeBoxes) {
        const node = cy.getElementById(nodeId);
        const box = codeBoxes[nodeId];
        const pos = node.renderedPosition();
        box.style.left = `${pos.x + 20}px`;
        box.style.top = `${pos.y}px`;
        box.style.transform = `scale(${cy.zoom()})`;
        box.style.transformOrigin = 'top left';
      }

      // 🔁 Redraw function links after graph movement
      if (typeof connectMatchingFunctions === 'function') {
        setTimeout(connectMatchingFunctions, 100);
      }
    });


  } catch (err) {
    console.error("❌ Cytoscape render failed:", err);
    alert("Render error: " + err.message);
  }
}


function hideAllGraphNodes() {
  console.log("[DEBUG] hideAllGraphNodes called");

  const cy = window.cyGraph;
  if (!cy) {
    console.warn("cyGraph is not initialized yet");
    return;
  }

  cy.nodes().addClass('hidden');

  if (typeof clearAllCodeBoxes === 'function') {
    clearAllCodeBoxes();
  }
}



async function toggleCodeBoxFromTree(nodeId) {
  const cy = window.cyGraph;
  const container = document.getElementById("graph");
  if (!cy || !container || !nodeId) return;
  if (!window.codeBoxes) window.codeBoxes = {};

  if (window.codeBoxes[nodeId]) {
    window.codeBoxes[nodeId].remove();
    delete window.codeBoxes[nodeId];
    if (typeof connectMatchingFunctions === 'function') setTimeout(connectMatchingFunctions, 100);
    return;
  }

  // 🚫 Don't open a box if the node is not visible
  const cyNode = cy.getElementById(nodeId);
  if (!cyNode || !cyNode.visible()) {
    return;
  }

  try {
    const res = await fetch(`/api/graph/code/${window.currentZipHash}/${encodeURIComponent(nodeId)}`);
    if (!res.ok) throw new Error("Code fetch failed");
    const { source } = await res.json();

    const previewRes = await fetch('/api/graph/code_preview', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ source, filename: nodeId, zip_hash: window.currentZipHash })
    });

    const html = await previewRes.text();
    const box = document.createElement('div');
    box.className = 'code-box';
    box.innerHTML = html;

    container.appendChild(box);
    window.codeBoxes[nodeId] = box;

    if (typeof connectMatchingFunctions === 'function') {
      setTimeout(connectMatchingFunctions, 100);
    }
    if (typeof resizeLinkLayer === 'function') {
      resizeLinkLayer();
    }

    const node = cy.getElementById(nodeId);
    if (node && node.renderedPosition) {
      const pos = node.renderedPosition();
      box.style.left = `${pos.x + 20}px`;
      box.style.top = `${pos.y}px`;
      box.style.transform = `scale(${cy.zoom()})`;
      box.style.transformOrigin = 'top left';
    }
  } catch (err) {
    console.error("Sidebar file click error:", err);
  }
}




function clearAllCodeBoxes() {
  for (const id in codeBoxes) {
    codeBoxes[id].remove();        // 🗑️ Remove the HTML element
    delete codeBoxes[id];          // ❌ Remove it from the cache
  }

  // 🔁 Recalculate function links (none should show now)
  if (typeof connectMatchingFunctions === 'function') {
    connectMatchingFunctions();
  }

  // 📏 Resize SVG overlay in case height changed
  if (typeof resizeLinkLayer === 'function') {
    resizeLinkLayer();
  }
}

function toggleImportLines() {
  importLinesVisible = !importLinesVisible;
  Object.keys(codeBoxes).forEach(nodeId => {
    const box = codeBoxes[nodeId];
    const pre = box.querySelector('pre');
    if (!pre) return;

    const lines = pre.querySelectorAll('.import-line');
    lines.forEach(line => {
      if (importLinesVisible) {
        line.classList.remove("hide-import-line");
      } else {
        line.classList.add("hide-import-line");
      }

    });
  });

  if (typeof connectMatchingFunctions === 'function') {
    setTimeout(connectMatchingFunctions, 100);
  }
}


window.hideAllGraphNodes = hideAllGraphNodes;



