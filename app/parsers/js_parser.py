import re
from app.models.code_line import CodeLine
from app.models.code_node import CodeNode
from .base_parser import BaseCodeParser

IMPORT_REGEX = re.compile(r"(?:import\s+['\"](\./[^'\"]+)['\"]|require\(['\"](\./[^'\"]+)['\"]\))")
FUNC_DEF_REGEX = re.compile(r"\bfunction\s+(\w+)|\bconst\s+(\w+)\s*=\s*\(?.*?\)?\s*=>")
FUNC_CALL_REGEX = re.compile(r"\b(\w+)\s*\(")

class JSCodeParser(BaseCodeParser):
    def parse(self, filepath, content):
        code_lines = []
        defined = set()
        called = set()

        for line in content.splitlines():
            match = IMPORT_REGEX.search(line)
            target = None
            if match:
                raw = match.group(1) or match.group(2)
                target = raw[2:] if raw.startswith("./") else raw
            code_lines.append(CodeLine(line, target))

            for m in FUNC_DEF_REGEX.finditer(line):
                name = m.group(1) or m.group(2)
                if name:
                    defined.add(name)

            for m in FUNC_CALL_REGEX.finditer(line):
                called.add(m.group(1))

        node = CodeNode(filepath, code_lines)
        node.defined_functions = defined
        node.called_functions = called
        return node
