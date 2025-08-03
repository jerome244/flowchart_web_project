from flask import request
from flask_restx import Namespace, Resource, fields, reqparse
from werkzeug.datastructures import FileStorage
from app.utils.backend.zip_parser import build_graph_from_zip, get_graph_from_zip, graph_to_dict, hash_bytes
from app.persistence.memory_store import get_code

api = Namespace("graph", description="Code graph operations")

upload_parser = reqparse.RequestParser()
upload_parser.add_argument(
    'file', location='files',
    type=FileStorage, required=True,
    help='ZIP file to upload'
)

link_model = api.model("Link", {
    "source": fields.String,
    "target": fields.String
})

graph_response = api.model("GraphResponse", {
    "links": fields.List(fields.List(fields.String), description="Edges between files"),
    "nodes": fields.List(fields.String, description="All file/module names"),
    "orphans": fields.List(fields.String, description="Files not used anywhere"),
    "has_cycles": fields.Boolean(description="Does the graph contain cycles?")
})


@api.route("/upload")
@api.expect(upload_parser)
class UploadGraph(Resource):
    @api.doc("upload_zip")
    @api.marshal_with(graph_response)
    def post(self):
        args = upload_parser.parse_args()
        zip_file = args['file']
        if not zip_file:
            api.abort(400, "No file uploaded")

        zip_bytes = zip_file.read()
        graph = get_graph_from_zip(zip_bytes)
        return graph_to_dict(graph)


@api.route("/code/<string:zip_hash>/<path:filename>")
class CodeFile(Resource):
    def get(self, zip_hash, filename):
        file_map = get_code(zip_hash)
        if not file_map:
            api.abort(404, f"No such ZIP hash: {zip_hash}")
        if filename not in file_map:
            api.abort(404, f"File '{filename}' not found in ZIP")
        return {
            "filename": filename,
            "source": file_map[filename]
        }


@api.route("/files/<string:zip_hash>")
class ListFiles(Resource):
    def get(self, zip_hash):
        file_map = get_code(zip_hash)
        if not file_map:
            api.abort(404, f"No such ZIP hash: {zip_hash}")
        return {"files": list(file_map.keys())}


@api.route("/download/<string:zip_hash>/<path:filename>")
class DownloadFile(Resource):
    def get(self, zip_hash, filename):
        file_map = get_code(zip_hash)
        if not file_map:
            api.abort(404, f"No such ZIP hash: {zip_hash}")
        if filename not in file_map:
            api.abort(404, f"File '{filename}' not found in ZIP")
        return file_map[filename], 200, {"Content-Type": "text/plain"}


import difflib

@api.route("/diff/<string:zip_hash1>/<string:zip_hash2>/<path:filename>")
class DiffFile(Resource):
    def get(self, zip_hash1, zip_hash2, filename):
        files1 = get_code(zip_hash1)
        files2 = get_code(zip_hash2)

        if not files1 or not files2:
            api.abort(404, "One or both ZIP hashes not found")

        src1 = files1.get(filename)
        src2 = files2.get(filename)

        if src1 is None or src2 is None:
            api.abort(404, f"'{filename}' not found in both ZIPs")

        diff = list(difflib.unified_diff(
            src1.splitlines(),
            src2.splitlines(),
            fromfile=f"{zip_hash1}/{filename}",
            tofile=f"{zip_hash2}/{filename}",
            lineterm=""
        ))

        return {"diff": diff}
