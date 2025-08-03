from app.models.code_node import CodeNode

class CodeGraph:
    def __init__(self):
        self.nodes = {}  # id -> CodeNode
        self.edges = set()  # (source, target, type)

    def add_node(self, node: CodeNode):
        self.nodes[node.id] = node

    def add_edge(self, source: str, target: str, edge_type: str = "call"):
        self.edges.add((source, target, edge_type))

    def infer_import_links(self):
        for node in self.nodes.values():
            for target in node.get_targets():
                self.add_edge(node.id, target, "import")

    def infer_function_links(self):
        for src in self.nodes.values():
            for func in src.called_functions:
                linked = False

                # Prefer imported symbols
                module = getattr(src, "imported_symbols", {}).get(func)
                if module:
                    for tgt in self.nodes.values():
                        if tgt.id.endswith(f"{module}.py") and src.id != tgt.id:
                            self.add_edge(src.id, tgt.id, "call")
                            linked = True

                if not linked:
                    for tgt in self.nodes.values():
                        if func in tgt.defined_functions and src.id != tgt.id:
                            self.add_edge(src.id, tgt.id, "call")

    def get_links(self):
        return [
            {"source": source, "target": target, "type": edge_type}
            for source, target, edge_type in self.edges
        ]

    def get_orphaned_nodes(self):
        targets = {target for _, target, _ in self.edges}
        return [node_id for node_id in self.nodes if node_id not in targets]

    def has_cycles(self):
        visited = set()
        stack = set()

        adj = {}
        for src, tgt, _ in self.edges:
            adj.setdefault(src, []).append(tgt)

        def dfs(node_id):
            if node_id in stack:
                return True
            if node_id in visited:
                return False

            visited.add(node_id)
            stack.add(node_id)

            for neighbor in adj.get(node_id, []):
                if dfs(neighbor):
                    return True

            stack.remove(node_id)
            return False

        return any(dfs(node) for node in self.nodes)

    def merge(self, other):
        self.nodes.update(other.nodes)
        self.edges.update(other.edges)
