// === Toggle graph node visibility ===
function toggleGraphNodeVisibility(filePath) {
  const cy = window.cyGraph;
  if (!cy) {
    console.warn("[SIDEBAR] Cytoscape instance not available");
    return;
  }

  const node = cy.getElementById(filePath);
  if (!node || node.empty()) {
    console.warn("[SIDEBAR] Graph node not found:", filePath);
    return;
  }

  if (node.visible()) {
    node.hide();
  } else {
    node.show();
  }
}

// === Render the folder tree ===
function renderTree(nodes, parent, currentPath = "") {
  if (!Array.isArray(nodes)) {
    console.error("[SIDEBAR] Invalid tree format:", nodes);
    return;
  }

  nodes.forEach(node => {
    const item = document.createElement("li");
    item.textContent = node.name;

    const fullPath = currentPath ? `${currentPath}/${node.name}` : node.name;
    item.dataset.path = fullPath;

    if (node.type === "folder") {
      item.classList.add("folder");

      const children = document.createElement("ul");
      children.classList.add("nested");

      renderTree(node.children, children, fullPath);

      item.addEventListener("click", e => {
        e.stopPropagation();
        children.classList.toggle("active");
      });

      item.appendChild(children);
    } else {
      item.classList.add("file");

      item.addEventListener("click", e => {
        e.stopPropagation();

        // ✅ Only show/hide node, no code box
        toggleGraphNodeVisibility(fullPath);

        // Optional visual cue
        item.classList.toggle("hidden-file");
      });
    }

    parent.appendChild(item);
  });
}


// === Sidebar resizing logic ===
document.addEventListener("DOMContentLoaded", () => {
  const resizer = document.getElementById("sidebar-resizer");
  const sidebar = document.getElementById("sidebar");

  let isResizing = false;

  resizer.addEventListener("mousedown", () => {
    isResizing = true;
    document.body.style.cursor = "ew-resize";
  });

  document.addEventListener("mousemove", (e) => {
    if (!isResizing) return;

    const newWidth = e.clientX;
    if (newWidth > 150 && newWidth < 400) {
      sidebar.style.width = `${newWidth}px`;
    }
  });

  document.addEventListener("mouseup", () => {
    isResizing = false;
    document.body.style.cursor = "default";
  });
});



  function toggleSidebar() {
    const sidebar = document.getElementById("sidebar");
    const resizer = document.getElementById("sidebar-resizer");

    if (!sidebar) return;

    const isHidden = sidebar.style.display === "none";

    // Show or hide sidebar and resizer
    sidebar.style.display = isHidden ? "flex" : "none";
    if (resizer) resizer.style.display = isHidden ? "block" : "none";
  }


function toggleFullscreen() {
  const elem = document.getElementById("container");

  if (!document.fullscreenElement) {
    elem.requestFullscreen().catch(err => {
      alert(`Error trying to enable full-screen mode: ${err.message}`);
    });
  } else {
    document.exitFullscreen();
  }
}

