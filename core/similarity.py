import difflib

class ASTSimilarityScorer:
    def __init__(self):
        pass
        
    def compute_similarity(self, seq1: list, seq2: list) -> float:
        """
        Computes the similarity between two AST node type sequences.
        Uses SequenceMatcher (Ratcliff/Obershelp algorithm).
        Returns a float between 0.0 and 1.0.
        """
        # Convert lists of strings into a single string or just pass the lists
        # SequenceMatcher can work with lists directly!
        matcher = difflib.SequenceMatcher(None, seq1, seq2)
        return matcher.ratio()

if __name__ == "__main__":
    scorer = ASTSimilarityScorer()
    seq_a = ['Module', 'FunctionDef', 'arguments', 'arg', 'arg', 'Return', 'BinOp', 'Name', 'Add', 'Name', 'Load', 'Load']
    seq_b = ['Module', 'FunctionDef', 'arguments', 'arg', 'arg', 'Return', 'BinOp', 'Name', 'Add', 'Name', 'Load', 'Load']
    seq_c = ['Module', 'FunctionDef', 'arguments', 'arg', 'Return', 'Name', 'Load']
    
    print(f"Similarity A vs B: {scorer.compute_similarity(seq_a, seq_b):.2f}")
    print(f"Similarity A vs C: {scorer.compute_similarity(seq_a, seq_c):.2f}")
