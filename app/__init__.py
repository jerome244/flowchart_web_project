import os
from flask import Flask, render_template, Blueprint
from flask_restx import Api
from app.api.graph import api as graph_ns
from app.routes.graph_routes import graph_bp
from app.routes.tree_routes import tree_bp
from jinja2 import pass_context
from app.utils.highlighter import highlight_functions

def create_app():
    root_path = os.path.abspath(os.path.dirname(__file__))
    template_path = os.path.join(root_path, "templates")

    print(f"📁 Using template folder: {template_path}")  # ✅ Debug output

    app = Flask(__name__, template_folder=template_path)

    app.jinja_env.filters['highlight_functions'] = highlight_functions


    api = Api(app, doc="/docs", title="CodeGraph API")
    api.add_namespace(graph_ns, path="/graph")

    frontend = Blueprint('frontend', __name__)

    @app.route("/index")
    def index():
        return render_template("index.html")

    app.register_blueprint(graph_bp)
    app.register_blueprint(tree_bp)

    return app
