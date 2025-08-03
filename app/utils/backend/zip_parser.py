import zipfile
import io
import re
import hashlib
from app.models.code_line import CodeLine
from app.models.code_node import CodeNode
from app.models.code_graph import CodeGraph
from app.parsers.parser_manager import get_parser
from app.persistence.memory_store import get_graph, save_graph, get_code, save_code

# Regex for JS import/call detection
IMPORT_REGEX = re.compile(
    r"(?:import\s+[\'\"](\./[^\'\"]+)[\'\"]|require\([\'\"](\./[^\'\"]+)[\'\"]\))"
)
FUNCTION_DEF_REGEX = re.compile(r"\bfunction\s+(\w+)|\bconst\s+(\w+)\s*=\s*\(?.*?\)?\s*=>")
FUNCTION_CALL_REGEX = re.compile(r"\b(\w+)\s*\(")

# Hash function for identifying uploads
def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def parse_imports(line: str) -> str | None:
    match = IMPORT_REGEX.search(line)
    if match:
        raw = match.group(1) or match.group(2)
        return raw[2:] if raw.startswith("./") else raw
    return None

def build_graph_from_zip(zip_bytes: bytes) -> CodeGraph:
    import hashlib

    def get_color(func_name):
        # Generate a consistent color per function
        return f"#{hashlib.md5(func_name.encode()).hexdigest()[:6]}"

    zip_hash = hash_bytes(zip_bytes)
    cached = get_graph(zip_hash)
    if cached:
        return cached

    graph = CodeGraph()
    file_sources = {}
    global_function_map = {}  # 🔗 func_name → file
    function_colors = {}      # 🎨 func_name → color

    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        for filepath in archive.namelist():
            if filepath.endswith("/") or "__MACOSX" in filepath:
                continue
            if not filepath.endswith((".py", ".js")):
                continue  # skip non-code files

            try:
                with archive.open(filepath) as file:
                    content = file.read().decode("utf-8")
            except (UnicodeDecodeError, zipfile.BadZipFile):
                continue  # Skip problematic files

            file_sources[filepath] = content
            parser = get_parser(filepath)

            if parser:
                try:
                    parsed_node = parser.parse(filepath, content)
                    if parsed_node:
                        graph.nodes[filepath] = parsed_node

                        # ✅ Collect defined functions from this node
                        if hasattr(parsed_node, "function_to_file"):
                            for func, origin_file in parsed_node.function_to_file.items():
                                global_function_map[func] = origin_file
                except Exception as e:
                    print(f"Parser error in {filepath}: {e}")
                    continue

    # 🎨 Assign colors after all parsing is complete
    for func in global_function_map:
        function_colors[func] = get_color(func)

    graph.function_colors = function_colors  # ✅ Attach to graph
    print("✅ Assigned function colors:")
    for func, color in function_colors.items():
        print(f"  {func}: {color}")

    save_graph(zip_hash, graph)
    save_code(zip_hash, file_sources)

    return graph

def get_graph_from_zip(zip_bytes: bytes) -> CodeGraph:
    zip_hash = hash_bytes(zip_bytes)
    cached = get_graph(zip_hash)
    if cached:
        return cached
    return build_graph_from_zip(zip_bytes)

def graph_to_dict(graph: CodeGraph, zip_hash: str) -> dict:
    return {
        "nodes": list(graph.nodes.keys()),
        "links": graph.get_links(),
        "orphans": graph.get_orphaned_nodes(),
        "has_cycles": graph.has_cycles(),
        "zip_hash": zip_hash
    }

