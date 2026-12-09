from rag_docs_search.search.vector import search_vector
from rag_docs_search.search.hybrid import search_hybrid
import ast
import csv
from sklearn.metrics import ndcg_score
import numpy as np

def evaluate(search_fn,  top_k=10) -> dict[str, str]:
    path = "src/rag_docs_search/search/experiments/rag_retrieval_evaluation_dataset.csv"
    with open(path, "r") as f:
        lines = csv.DictReader(f, delimiter=";")
        recalls, precisions, mrrs, ndcgs = [], [], [], []
        for row in lines:
            retrieved_ids = [int(r["id"]) for r in search_fn(row["question"], top_k)] 
            relevant_ids = ast.literal_eval(row["relevant_ids"])
            recall = len(set(retrieved_ids) & set(relevant_ids)) / len(relevant_ids)
            recalls.append(recall)
            
            precision = len(set(relevant_ids) & set(retrieved_ids)) / top_k
            precisions.append(precision)
           
            mrr = 0
            for i, rid in enumerate(retrieved_ids, start=1):
                if rid in relevant_ids:
                    mrr = 1 / i
                    break 
            mrrs.append(mrr) 
            
            y_true = [1 if rid in relevant_ids else 0 for rid in retrieved_ids]
            y_score = list(range(top_k, 0, -1))
            ndcg = ndcg_score([y_true], [y_score])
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
    
        print(50*"=", "VECTOR SEARCH EVALUATION RESULTS", 50*"=")
        evaluate(search_vector)      
        
        print(50*"=", "HYBRID SEARCH EVALUATION RESULTS", 50*"=")
        evaluate(search_hybrid)       
            