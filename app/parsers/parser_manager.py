from .js_parser import JSCodeParser
from .python_parser import PythonCodeParser

PARSER_MAP = {
    ".js": JSCodeParser(),
    ".ts": JSCodeParser(),
    ".py": PythonCodeParser(),
}

def get_parser(filepath: str):
    for ext, parser in PARSER_MAP.items():
        if filepath.endswith(ext):
            return parser
    return None
