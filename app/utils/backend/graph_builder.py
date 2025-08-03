import re
import hashlib
from app.models.code_line import CodeLine
from app.models.code_node import CodeNode
from app.models.code_graph import CodeGraph

IMPORT_REGEX = re.compile(
    r"(?:import\s+['\"](\./[^'\"]+)['\"]|require\(['\"](\./[^'\"]+)['\"]\))"
)

def build_graph_from_js_files(files: dict[str, str]) -> CodeGraph:
    graph = CodeGraph()
    for path, content in files.items():
        code_lines = []
        for line in content.splitlines():
            match = IMPORT_REGEX.search(line)
            target = None
            if match:
                raw = match.group(1) or match.group(2)
                target = raw[2:] if raw.startswith("./") else raw
            code_lines.append(CodeLine(line, target))
        graph.add_node(CodeNode(path, code_lines))
    return graph


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
