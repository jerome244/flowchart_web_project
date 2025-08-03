let folderTreeData = null;

document.getElementById('uploadForm').addEventListener('submit', async function (e) {
  e.preventDefault();
  const fileInput = document.getElementById('zipFile');
  const status = document.getElementById('status');

  if (!fileInput.files.length) return;

  const formData = new FormData();
  formData.append('file', fileInput.files[0]);

  status.textContent = 'Uploading and processing...';

  try {
    const response = await fetch('/api/graph/upload', {
      method: 'POST',
      body: formData
    });

    const result = await response.json();
    window.currentZipHash = result.zip_hash; // ✅ store globally

    if (!response.ok) {
      throw new Error(result?.error || 'Upload failed');
    }

    console.log("🟡 Raw graph data:", result);

    status.textContent = 'Graph generated!';

    // Refresh folder tree from backend
fetch("/api/tree")
  .then(res => {
    if (!res.ok) throw new Error("Failed to fetch /api/tree");
    return res.json();
  })
  .then(tree => {
    console.log("[SIDEBAR] Tree loaded after upload:", tree);
    const folderTree = document.getElementById("folderTree");
    folderTree.innerHTML = ""; // clear old content
    renderTree(tree, folderTree); // ⬅ same renderTree from sidebar.js
  })
  .catch(err => {
    console.error("[SIDEBAR] Error loading tree after upload:", err);
  });

    // Render the graph
    renderGraph(result);

  } catch (err) {
    console.error("❌ Upload error:", err);
    status.textContent = 'Error: ' + err.message;
  }
});
