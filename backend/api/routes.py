from flask import Flask, Blueprint, request, jsonify
from backend.search.bm25 import search_bm25
from backend.search.tfidf import search_tfidf

api = Blueprint("api", __name__)


@api.get("/search")
def search():
    query = request.args.get("q", "").strip()
    method = request.args.get("method", "bm25")

    if not query:
        return jsonify([])

    if method not in ("bm25", "tfidf"):
        return jsonify({"error": "Invalid ranking method"}), 400

    try:
        if method == "tfidf":
            results = search_tfidf(query)
        else:
            results = search_bm25(query)

        return jsonify(results)

    except FileNotFoundError:
        return jsonify({"error": "chunks.json not found"}), 503


app = Flask(__name__)
app.register_blueprint(api)