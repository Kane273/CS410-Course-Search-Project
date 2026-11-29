from flask import Flask, Blueprint, request, jsonify

api = Blueprint("api", __name__)

@api.get("/search")
def search():
    query = request.args.get("q", "")

    if not query.strip():
        return jsonify([])

    return jsonify([
        {
            "chunk_id": "lecture_03_001",
            "title": "Lecture 3 - Information Retrieval",
            "course": "CS410",
            "doc_type": "transcript",
            "source_file": "lecture_03.txt",
            "text": "Information retrieval is the process of finding relevant documents.",
            "score": 8.42
        },
        {
            "chunk_id": "lecture_05_002",
            "title": "Lecture 5 - Ranking Algorithms",
            "course": "CS410",
            "doc_type": "transcript",
            "source_file": "lecture_05.txt",
            "text": "BM25 ranks documents based on their relevance to a query.",
            "score": 6.25
        }
    ])

app = Flask(__name__)
app.register_blueprint(api)