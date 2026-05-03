from core.preprocessor import Preprocessor
from core.ast_parser import ASTParser
from core.cfg_builder import CFGBuilder, CFGSimilarityScorer
from core.fingerprinter import Fingerprinter
from core.similarity import ASTSimilarityScorer

class CombinedScorer:
    def __init__(self, ast_weight=0.3, cfg_weight=0.3, winnow_weight=0.4):
        self.preprocessor = Preprocessor()
        self.ast_parser = ASTParser()
        self.cfg_builder = CFGBuilder()
        
        self.ast_scorer = ASTSimilarityScorer()
        self.cfg_scorer = CFGSimilarityScorer()
        self.fingerprinter = Fingerprinter()
        
        # Ensure weights sum to 1.0
        total = ast_weight + cfg_weight + winnow_weight
        self.weights = {
            'ast': ast_weight / total,
            'cfg': cfg_weight / total,
            'winnow': winnow_weight / total
        }
        
    def score_pair(self, source1: str, source2: str, lang: str = "python") -> dict:
        """
        Runs all similarity checks and returns a combined score.
        """
        # 1. Preprocessing
        clean1 = self.preprocessor.normalize(source1, lang)
        clean2 = self.preprocessor.normalize(source2, lang)
        
        # 2. AST parsing
        tree1 = self.ast_parser.parse(clean1, lang)
        tree2 = self.ast_parser.parse(clean2, lang)
        
        if not tree1 or not tree2:
            return {"error": "Failed to parse one or both files."}
            
        # AST Similarity
        seq1 = self.ast_parser.extract_node_sequence(tree1, lang)
        seq2 = self.ast_parser.extract_node_sequence(tree2, lang)
        ast_sim = self.ast_scorer.compute_similarity(seq1, seq2)
        
        # 3. CFG Similarity (Only supported for Python currently)
        cfg_sim = 0.0
        if lang == "python":
            cfg1 = self.cfg_builder.build(tree1)
            cfg2 = self.cfg_builder.build(tree2)
            cfg_sim = self.cfg_scorer.compute_similarity(cfg1, cfg2)
        
        # 4. Fingerprint Winnowing
        fp1 = self.fingerprinter.get_fingerprints(clean1, lang)
        fp2 = self.fingerprinter.get_fingerprints(clean2, lang)
        winnow_sim = self.fingerprinter.compute_jaccard(fp1, fp2)
        
        # 5. Combined Score
        if lang == "python":
            combined_score = (ast_sim * self.weights['ast'] +
                              cfg_sim * self.weights['cfg'] +
                              winnow_sim * self.weights['winnow'])
        else:
            # Distribute weights evenly since CFG is missing
            combined_score = (ast_sim * 0.5 + winnow_sim * 0.5)
                          
        return {
            "ast_similarity": ast_sim,
            "cfg_similarity": cfg_sim,
            "winnowing_similarity": winnow_sim,
            "combined_score": combined_score,
            "status": self._get_status(combined_score)
        }
        
    def _get_status(self, score: float) -> str:
        if score < 0.3: return "CLEAN"
        elif score < 0.6: return "SUSPICIOUS"
        elif score < 0.8: return "LIKELY CHEAT"
        else: return "PLAGIARISM"

if __name__ == "__main__":
    scorer = CombinedScorer()
    
    code_a = """
def add(a, b):
    return a + b
"""
    code_b = """
def sum_vals(x, y):
    return x + y
"""
    
    results = scorer.score_pair(code_a, code_b)
    print("Scores:")
    for k, v in results.items():
        print(f"  {k}: {v}")
