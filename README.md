# 🧠 Code Dependency Graph Builder

This tool parses ZIP archives containing JavaScript, TypeScript, and Python source code files and builds a function-level dependency graph.

It identifies:
- Imported and called functions
- Links between modules/files
- Orphaned modules (no inbound links)
- Cycles in the import/function call graph

Supports:
✅ JavaScript/TypeScript  
✅ Python  
✅ ZIP file input  
✅ Extendable parsers  
✅ CLI + backend support

---

## 📦 Project Structure

```mermaid
graph TD
    A[app] --> B[models]
    A --> C[parsers]
    A --> D[utils/backend]

    B --> B1[CodeLine]
    B --> B2[CodeNode]
    B --> B3[CodeGraph]

    C --> C1[CodeParser]
    C --> C2[JavaScriptParser]
    C --> C3[PythonCodeParser]
    C --> C4[parser_manager]

    D --> D1[zip_parser]
```

---

## 🧱 Class Diagram

```mermaid
classDiagram
    class CodeLine {
        -text: str
        -target: str | None
    }

    class CodeNode {
        +id: str
        +code_lines: list[CodeLine]
        +defined_functions: set[str]
        +called_functions: set[str]
        +imported_symbols: dict[str, str]
        +get_targets(): list[str]
    }

    class CodeGraph {
        +nodes: dict[str, CodeNode]
        +add_node(node: CodeNode)
        +get_node(id: str)
        +get_links(): list[tuple[str, str]]
        +get_orphaned_nodes(): list[str]
        +has_cycles(): bool
        +infer_function_links()
    }

    class CodeParser {
        +parse(filepath: str, content: str): CodeNode
    }

    class JavaScriptParser {
        +parse(filepath: str, content: str): CodeNode
    }

    class PythonCodeParser {
        +parse(filepath: str, content: str): CodeNode
    }

    CodeGraph --> CodeNode
    CodeNode --> CodeLine
    JavaScriptParser --|> CodeParser
    PythonCodeParser --|> CodeParser
```

---

## 🔁 Sequence Diagram: ZIP Parsing to Graph

```mermaid
sequenceDiagram
    participant Client
    participant ZipParser
    participant ParserManager
    participant CodeParser
    participant CodeGraph

    Client->>ZipParser: build_graph_from_zip(zip_bytes)
    ZipParser->>ParserManager: get_parser(file.ext)
    ParserManager-->>ZipParser: return Python/JS parser
    ZipParser->>CodeParser: parse(filepath, content)
    CodeParser-->>ZipParser: return CodeNode
    ZipParser->>CodeGraph: add_node(CodeNode)
    ZipParser->>CodeGraph: infer_function_links()
    ZipParser-->>Client: return CodeGraph
```

---

## 🧪 Testing

Use `unittest`:

```bash
python3 -m unittest discover -s tests
```

Tests include:
- JS and Python linking
- Orphan detection
- Cycle detection
- Shadowed function names
- Nested imports

---

## 📤 Output

You can export the `CodeGraph` to JSON or visualize it in the browser with Mermaid.js, D3.js, or Graphviz.

---

## 🧩 Coming Soon

- Web UI for uploading ZIPs
- JSON API via FastAPI
- Live graph visualization

## 📸 Screenshots

### 🔍 Graph with Function & Import Links
![Graph view with links](https://github.com/jerome244/flowchart_web_project/raw/main/screenshots/Screenshot%202025-08-03%20151017.png)

### 🧩 Node Code View with Highlighted Functions
![Node code preview](https://github.com/jerome244/flowchart_web_project/raw/main/screenshots/Screenshot%202025-08-03%20151036.png)

---

## 👤 Author

- GitHub: [jerome244](https://github.com/jerome244)
