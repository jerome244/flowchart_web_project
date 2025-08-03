# app/persistence/memory_store.py

_graph_cache = {}  # zip_hash -> CodeGraph
_code_store = {}   # zip_hash -> {filename: code_string}

def get_graph(zip_hash):
    return _graph_cache.get(zip_hash)

def save_graph(zip_hash, graph):
    _graph_cache[zip_hash] = graph

def get_code(zip_hash):
    return _code_store.get(zip_hash)

def save_code(zip_hash, file_map):
    _code_store[zip_hash] = file_map
