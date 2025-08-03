import ast
import builtins
from app.models.code_line import CodeLine
from app.models.code_node import CodeNode
from .base_parser import BaseCodeParser

class PythonCodeParser(BaseCodeParser):
    def parse(self, filepath, content):
        defined = {}  # function_name → file
        called = set()
        imported_symbols = {}

        try:
            tree = ast.parse(content)
        except SyntaxError:
            return CodeNode(filepath, [])

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                defined[node.name] = filepath
            elif isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    called.add(node.func.id)
                elif isinstance(node.func, ast.Attribute):
                    called.add(node.func.attr)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    for alias in node.names:
                        imported_symbols[alias.name] = node.module
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imported_symbols[alias.name] = alias.name

        builtin_funcs = set(dir(builtins))
        resolved = set(defined.keys()) | set(imported_symbols.keys()) | builtin_funcs
        unresolved = {func for func in called if func not in resolved}

        code_lines = [CodeLine(line.strip()) for line in content.splitlines()]
        node = CodeNode(filepath, code_lines)
        node.defined_functions = set(defined.keys())
        node.called_functions = called
        print(f"Called functions for {filepath}: {called}")

        node.imported_symbols = imported_symbols
        node.function_to_file = defined

        node.builtin_functions = called & builtin_funcs
        node.unresolved_functions = unresolved

        print(f"📄 {filepath}")
        print(f"  Defined: {defined}")
        print(f"  Called: {called}")
        print(f"  Builtins: {node.builtin_functions}")
        print(f"  Unresolved: {node.unresolved_functions}")

        return node
