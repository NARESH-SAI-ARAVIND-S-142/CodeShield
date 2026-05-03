import os
import pandas as pd
from core.combined_scorer import CombinedScorer

class FeatureExtractor:
    def __init__(self):
        self.scorer = CombinedScorer()
        
    def extract_features(self, code1: str, code2: str) -> dict:
        """
        Extracts AST, CFG, and Winnowing similarities as ML features.
        """
        results = self.scorer.score_pair(code1, code2)
        if "error" in results:
            return None
            
        return {
            "ast_sim": results["ast_similarity"],
            "cfg_sim": results["cfg_similarity"],
            "winnow_sim": results["winnowing_similarity"]
        }
        
    def build_dataset(self, pairs_dir: str) -> pd.DataFrame:
        """
        Builds a dataset from the test pairs.
        """
        data = []
        for i in range(1, 6):
            orig_file = os.path.join(pairs_dir, f"pair{i}_orig.py" if i > 1 else "sample_original.py")
            plag_file = os.path.join(pairs_dir, f"pair{i}_plag.py" if i > 1 else "sample_plagiarized.py")
            
            if not os.path.exists(orig_file) or not os.path.exists(plag_file):
                continue
                
            with open(orig_file, 'r') as f1, open(plag_file, 'r') as f2:
                c1, c2 = f1.read(), f2.read()
                
            # Pair 1: Plagiarized
            feats_plag = self.extract_features(c1, c2)
            if feats_plag:
                feats_plag["is_plagiarized"] = 1
                data.append(feats_plag)
                
            # Cross pair (likely not plagiarized)
            next_i = (i % 5) + 1
            next_orig = os.path.join(pairs_dir, f"pair{next_i}_orig.py" if next_i > 1 else "sample_original.py")
            if os.path.exists(next_orig):
                with open(next_orig, 'r') as f3:
                    c3 = f3.read()
                feats_clean = self.extract_features(c1, c3)
                if feats_clean:
                    feats_clean["is_plagiarized"] = 0
                    data.append(feats_clean)
                    
        return pd.DataFrame(data)

if __name__ == "__main__":
    extractor = FeatureExtractor()
    df = extractor.build_dataset("tests")
    print(df.head(10))
