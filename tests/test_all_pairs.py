import os
from core.combined_scorer import CombinedScorer

def test_all_pairs():
    scorer = CombinedScorer(ast_weight=0.35, cfg_weight=0.35, winnow_weight=0.3)
    tests_dir = "tests"
    
    for i in range(1, 6):
        orig_file = os.path.join(tests_dir, f"pair{i}_orig.py" if i > 1 else "sample_original.py")
        plag_file = os.path.join(tests_dir, f"pair{i}_plag.py" if i > 1 else "sample_plagiarized.py")
        
        if not os.path.exists(orig_file) or not os.path.exists(plag_file):
            print(f"Skipping pair {i}: files not found.")
            continue
            
        with open(orig_file, 'r') as f1, open(plag_file, 'r') as f2:
            code1 = f1.read()
            code2 = f2.read()
            
        results = scorer.score_pair(code1, code2)
        print(f"--- Pair {i} ---")
        print(f" AST Similarity: {results['ast_similarity']:.2f}")
        print(f" CFG Similarity: {results['cfg_similarity']:.2f}")
        print(f" Winnowing:      {results['winnowing_similarity']:.2f}")
        print(f" Combined Score: {results['combined_score']:.2f} -> {results['status']}")
        print()

if __name__ == "__main__":
    test_all_pairs()
