// Set up dynamic link syncing on scroll and resize
document.addEventListener('DOMContentLoaded', () => {
  resizeLinkLayer();

  const mainContent = document.getElementById('main-content');
  if (!mainContent) return;

  // Resize SVG when content grows or scrolls
  window.addEventListener('resize', resizeLinkLayer);
  mainContent.addEventListener('scroll', () => {
    resizeLinkLayer();
    if (typeof connectMatchingFunctions === 'function') {
      setTimeout(connectMatchingFunctions, 100);
    }
  });
});



function rgbToArr(rgb) {
    const match = rgb.match(/\d+/g);
    return match ? match.slice(0, 3).map(Number) : [0, 0, 0];
}

function colorDistance(c1, c2) {
    const [r1, g1, b1] = rgbToArr(c1);
    const [r2, g2, b2] = rgbToArr(c2);
    return Math.sqrt((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2);
}

function colorsAreClose(c1, c2, threshold = 50) {
    return colorDistance(c1, c2) < threshold;
}


function isVisible(el) {
  // Checks if the element is visible in the DOM
  return !!(el.offsetWidth || el.offsetHeight || el.getClientRects().length);
}

function connectMatchingFunctions() {
  const svg = d3.select("#link-layer");
  svg.selectAll("*").remove(); // Clear existing links

  const container = document.querySelector("#main-content");
  if (!container) return;
  const containerRect = container.getBoundingClientRect();

  const callNodes = document.querySelectorAll(".function-call");
  const defNodes = document.querySelectorAll(".function-def");

  callNodes.forEach(call => {
    // 🛑 Skip hidden or invisible call nodes
    if (
      !isVisible(call) ||
      (!importLinesVisible && call.classList.contains("import-line"))
    ) return;

    const callColor = getComputedStyle(call).color;
    const callRect = call.getBoundingClientRect();
    const startX = callRect.left + callRect.width / 2 - containerRect.left;
    const startY = callRect.top + callRect.height / 2 - containerRect.top + container.scrollTop;

    defNodes.forEach(def => {
      // 🛑 Skip hidden or invisible def nodes
      if (
        !isVisible(def) ||
        (!importLinesVisible && def.classList.contains("import-line"))
      ) return;

      const defColor = getComputedStyle(def).color;

      if (colorsAreClose(callColor, defColor)) {
        const defRect = def.getBoundingClientRect();
        const endX = defRect.left + defRect.width / 2 - containerRect.left;
        const endY = defRect.top + defRect.height / 2 - containerRect.top + container.scrollTop;

        const path = svg.append("path")
          .attr("d", `M${startX},${startY} L${startX},${endY} L${endX},${endY}`)
          .attr("fill", "none")
          .attr("stroke", callColor)
          .attr("stroke-width", 2)
          .attr("stroke-opacity", 0.8)
          .attr("marker-end", "url(#arrow)")
          .style("cursor", "pointer");

        // 🟡 Hover effect
        path
          .on("mouseenter", () => {
            call.classList.add("highlight");
            def.classList.add("highlight");
          })
          .on("mouseleave", () => {
            call.classList.remove("highlight");
            def.classList.remove("highlight");
          });
      }
    });
  });
}



// Debounce wrapper
function debounce(fn, delay = 100) {
    let timeout;
    return () => {
        clearTimeout(timeout);
        timeout = setTimeout(fn, delay);
    };
}

function waitForFunctionElementsAndLink() {
    const check = () => {
        const calls = document.querySelectorAll('.function-call');
        const defs = document.querySelectorAll('.function-def');
        if (calls.length && defs.length) {
            connectMatchingFunctions();
        } else {
            setTimeout(check, 200);
        }
    };
    check();
}

waitForFunctionElementsAndLink();

const debouncedLink = debounce(connectMatchingFunctions, 100);
window.addEventListener("resize", debouncedLink);
window.addEventListener("scroll", debouncedLink);
document.querySelector('#main-content')?.addEventListener("scroll", debouncedLink);


// Resize the SVG overlay to match the scroll height of its container
function resizeLinkLayer() {
  const content = document.getElementById('main-content');
  const svg = document.getElementById('link-layer');
  if (content && svg) {
    svg.style.height = content.scrollHeight + 'px';
  }
}
