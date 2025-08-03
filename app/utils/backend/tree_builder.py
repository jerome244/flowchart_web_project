import os

def get_project_tree(root_path):
    def walk_dir(path):
        tree = []
        for entry in sorted(os.listdir(path)):
            if entry.startswith("."):
                continue  # Skip hidden files
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                tree.append({
                    "name": entry,
                    "type": "folder",
                    "children": walk_dir(full_path)
                })
            else:
                tree.append({
                    "name": entry,
                    "type": "file"
                })
        return tree

    return walk_dir(root_path)
