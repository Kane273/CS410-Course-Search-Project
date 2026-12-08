import json

from backend.search.bm25 import evaluate_bm25
from backend.search.tfidf import evaluate_tfidf

with open("evaluation/evaluations.json", encoding="utf-8-sig") as file:
    judgments = json.load(file)

bm25 = evaluate_bm25(judgments, top_k=10)
tfidf = evaluate_tfidf(judgments, top_k=10)

print("Query count:", len(judgments))

print("BM25")
print("precision@10:", round(bm25["precision"], 3))
print("map@10:", round(bm25["map"], 3))
print("ndcg@10:", round(bm25["ndcg"], 3))

print("TFIDF")
print("precision@10:", round(tfidf["precision"], 3))
print("map@10:", round(tfidf["map"], 3))
print("ndcg@10:", round(tfidf["ndcg"], 3))