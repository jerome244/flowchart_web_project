from app.models.code_line import CodeLine

class CodeNode:
    def __init__(self, file_id: str, code: list):
        self.id = file_id
        self.code = code
        self.expanded = False
        self.x = 0
        self.y = 0
        self.defined_functions = set()
        self.called_functions = set()
        self.imported_symbols = {}  # name → module
        self.builtin_functions = set()
        self.unresolved_functions = set()

    def get_targets(self):
        return [line.target for line in self.code if line.target]

    def __repr__(self):
        return f"CodeNode({self.id!r}, lines={len(self.code)})"
