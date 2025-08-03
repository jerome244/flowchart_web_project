# /app/routes/graph_routes.py

from flask import Blueprint, request, jsonify, render_template
from app.utils.backend.zip_parser import get_graph_from_zip, graph_to_dict, hash_bytes
from app.persistence.memory_store import get_code
import difflib
import os
import zipfile
from collections import defaultdict
from app.utils.backend import state
import tempfile
from app.parsers.python_parser import PythonCodeParser
from app.persistence.memory_store import get_graph
from flask import render_template_string
from app.utils.highlighter import highlight_functions

graph_bp = Blueprint('graph', __name__, url_prefix='/api/graph')



def build_folder_tree(zip_file_path):
    tree = lambda: defaultdict(tree)
    file_tree = tree()

    with zipfile.ZipFile(zip_file_path, 'r') as zip_ref:
        for path in zip_ref.namelist():
            if path.endswith("/"):
                continue
            parts = path.strip("/").split("/")
            current = file_tree
            for part in parts[:-1]:
                current = current[part]
            current[parts[-1]] = None  # Mark as file

    def simplify(t):
        return {k: simplify(v) if isinstance(v, dict) else None for k, v in t.items()}

    return simplify(file_tree)


@graph_bp.route('/upload', methods=['POST'])
def upload_zip():
    file = request.files.get("file")
    if not file or not file.filename.endswith(".zip"):
        return jsonify({"error": "Please upload a valid ZIP file."}), 400

    try:
        zip_bytes = file.read()
        zip_hash = hash_bytes(zip_bytes)
        graph = get_graph_from_zip(zip_bytes)

        if not graph.nodes:
            return jsonify({"error": "No valid Python or JavaScript files were parsed from the ZIP."}), 400

        # ✅ Extract ZIP to a temp directory you have access to
        import tempfile
        import os
        import zipfile
        from app.utils.backend import state

        extract_root = os.path.join(tempfile.gettempdir(), f"project_{zip_hash}")
        os.makedirs(extract_root, exist_ok=True)

        # 💡 DEBUG LOG
        print(f"[UPLOAD] Extracting to: {extract_root}")

        with zipfile.ZipFile(file, 'r') as zip_ref:
            zip_ref.extractall(extract_root)

        # ✅ Save this for the /api/tree route
        state.current_extracted_path = extract_root

        # 💡 DEBUG LOG
        print(f"[UPLOAD] Set current_extracted_path = {state.current_extracted_path}")

        return jsonify(graph_to_dict(graph, zip_hash)), 200

    except Exception as e:
        print(f"⚠️ Upload error: {e}")
        return jsonify({"error": str(e)}), 500
    
    
    
@graph_bp.route('/code/<string:zip_hash>/<path:filename>', methods=['GET'])
def get_code_file(zip_hash, filename):
    file_map = get_code(zip_hash)
    if not file_map or filename not in file_map:
        return jsonify({"error": f"File not found: {filename}"}), 404

    graph = get_graph(zip_hash)
    node = graph.nodes.get(filename) if graph else None

    highlighted = render_template_string(
        '{{ code | highlight_functions(called_functions=called, defined_functions=defined) | safe }}',
        code=file_map[filename],
        called=node.called_functions if node else set(),
        defined=node.defined_functions if node else set(),
        function_colors=graph.function_colors if graph else {},
    )


    return jsonify({"filename": filename, "source": highlighted})

@graph_bp.route('/files/<string:zip_hash>', methods=['GET'])
def list_files(zip_hash):
    file_map = get_code(zip_hash)
    if not file_map:
        return jsonify({"error": "ZIP hash not found"}), 404
    return jsonify({"files": list(file_map.keys())})


@graph_bp.route('/download/<string:zip_hash>/<path:filename>', methods=['GET'])
def download_file(zip_hash, filename):
    file_map = get_code(zip_hash)
    if not file_map or filename not in file_map:
        return jsonify({"error": f"File not found: {filename}"}), 404
    return file_map[filename], 200, {"Content-Type": "text/plain"}


@graph_bp.route('/diff/<string:zip_hash1>/<string:zip_hash2>/<path:filename>', methods=['GET'])
def diff_files(zip_hash1, zip_hash2, filename):
    files1 = get_code(zip_hash1)
    files2 = get_code(zip_hash2)

    if not files1 or not files2:
        return jsonify({"error": "One or both ZIP hashes not found"}), 404

    src1 = files1.get(filename)
    src2 = files2.get(filename)

    if src1 is None or src2 is None:
        return jsonify({"error": f"'{filename}' not found in both ZIPs"}), 404

    diff = list(difflib.unified_diff(
        src1.splitlines(),
        src2.splitlines(),
        fromfile=f"{zip_hash1}/{filename}",
        tofile=f"{zip_hash2}/{filename}",
        lineterm=""
    ))

    return jsonify({"diff": diff})



@graph_bp.route("/code_preview", methods=["POST"])
def code_preview():
    data = request.get_json()
    code = data.get("source", "")
    zip_hash = data.get("zip_hash", "")
    filename = data.get("filename", "temp.py")

    parser = PythonCodeParser()
    code_node = parser.parse(filename, code)

    graph = get_graph(zip_hash)
    function_colors = graph.function_colors if graph and hasattr(graph, "function_colors") else {}

    return render_template(
        "code_block.html",
        code=code,
        called_functions=code_node.called_functions,
        defined_functions=code_node.defined_functions,
        function_colors=function_colors
    )

def build_folder_tree(zip_file):
    import zipfile
    from collections import defaultdict
    import os

    tree = lambda: defaultdict(tree)
    file_tree = tree()

    with zipfile.ZipFile(zip_file) as z:
        for file in z.namelist():
            if file.endswith("/"):  # Skip directory entries
                continue
            parts = file.strip("/").split("/")
            current = file_tree
            for part in parts[:-1]:
                current = current[part]
            current[parts[-1]] = None  # None = file

    def dictify(t):
        result = {}
        for key, val in t.items():
            result[key] = dictify(val) if isinstance(val, dict) else val
        return result

    return dictify(file_tree)
