import os
from flask import Blueprint, jsonify, current_app
from app.utils.backend.tree_builder import get_project_tree
from app.utils.backend import state

tree_bp = Blueprint("tree", __name__)

@tree_bp.route("/api/tree", methods=["GET"])
def tree_view():
    root_path = state.current_extracted_path
    current_app.logger.info(f"[TREE] Requested project tree for: {root_path}")

    if not root_path or not os.path.exists(root_path):
        current_app.logger.warning("[TREE] No project zip uploaded or invalid path.")
        return jsonify({"error": "No project zip uploaded yet or invalid path."}), 400

    try:
        tree = get_project_tree(root_path)
        current_app.logger.info(f"[TREE] Tree built with {len(tree)} top-level items.")
        return jsonify(tree)

    except Exception as e:
        current_app.logger.error(f"[TREE] Error building tree: {e}")
        return jsonify({"error": str(e)}), 500
