from rag_docs_search.search.vector import search_vector
from rag_docs_search.search.hybrid import search_hybrid
import ast
import csv
from sklearn.metrics import ndcg_score
import numpy as np

def evaluate(search_fn, path: str, top_k=5) -> dict[str, str]:
    with open(path, "r") as f:
        lines = csv.DictReader(f, delimiter=";")
        recalls, precisions, mrrs, ndcgs = [], [], [], []
        for row in lines:
            results = search_fn(row["question"], top_k)
            retrieved_sources = [r["source"] for r in results]
            relevant_sources = set(ast.literal_eval(row["document_chunk_map"]).keys())

            hits = [1 if s in relevant_sources else 0 for s in retrieved_sources]

            recall = 1.0 if any(hits) else 0.0
            recalls.append(recall)

            precision = sum(hits) / top_k
            precisions.append(precision)

            mrr = 0
            for i, h in enumerate(hits, start=1):
                if h:
                    mrr = 1 / i
                    break
            mrrs.append(mrr)

            y_score = list(range(top_k, 0, -1))
            ndcg = ndcg_score([hits], [y_score]) if any(hits) else 0.0
            ndcgs.append(ndcg)

            print(row['question'])
            print(f"recall: {recall:.2f} | precision: {precision:.2f} | mrr: {mrr:.2f} | ndcg: {ndcg:.2f}\n")

        result = {
            "recall": np.mean(recalls),
            "precision": np.mean(precisions),
            "mrr": np.mean(mrrs),
            "ndcg": np.mean(ndcgs)
        }
        print(f"FINAL: recall: {result['recall']:.2f} | precision: {result['precision']:.2f} | mrr: {result['mrr']:.2f} | ndcg: {result['ndcg']:.2f}")
        return result
        
if __name__ == "__main__":
    private_path = "src/rag_docs_search/search/experiments/private/rag_retrieval_evaluation_combined_120_questions.csv"
    # path = "src/rag_docs_search/search/experiments/rag_retrieval_evaluation_dataset.csv"
    

    print(50*"=", "VECTOR SEARCH EVALUATION RESULTS", 50*"=")
    evaluate(search_vector, path=private_path)

    print(50*"=", "HYBRID SEARCH EVALUATION RESULTS", 50*"=")
    evaluate(search_hybrid, path=private_path)
            