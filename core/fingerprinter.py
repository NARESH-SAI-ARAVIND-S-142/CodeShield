import tokenize
import hashlib
from io import BytesIO

class Fingerprinter:
    def __init__(self, k=5, w=4):
        self.k = k  # k-gram length
        self.w = w  # window size for winnowing
        
    def _tokenize_code(self, source_code: str, lang: str = "python") -> list:
        """
        Tokenizes source code using language specific tokenizers.
        """
        tokens = []
        if lang == "python":
            try:
                for tok in tokenize.tokenize(BytesIO(source_code.encode('utf-8')).readline):
                    if tok.type in (tokenize.ENCODING, tokenize.NEWLINE, tokenize.NL, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT):
                        continue
                    if tok.type == tokenize.NAME and not tok.string.startswith('__'):
                        import keyword
                        if keyword.iskeyword(tok.string):
                            tokens.append(tok.string)
                        else:
                            tokens.append('V')
                    elif tok.type in (tokenize.STRING, tokenize.NUMBER):
                        tokens.append('L')
                    else:
                        tokens.append(tok.string)
            except Exception as e:
                print(f"Tokenization error: {e}")
        else:
            # Generic tokenizer for C++/Java
            import re
            raw_tokens = re.findall(r'[a-zA-Z_]\w*|\d+|\S', source_code)
            for tok in raw_tokens:
                if re.match(r'^[a-zA-Z_]\w*$', tok):
                    # Basic keyword check (could be expanded)
                    if tok in ["if", "else", "while", "for", "return", "int", "void", "public", "class", "static"]:
                        tokens.append(tok)
                    else:
                        tokens.append('V') # Variable/Function name
                elif re.match(r'^\d+$', tok):
                    tokens.append('L') # Literal
                else:
                    tokens.append(tok) # Operator/Punctuation
                    
        return tokens
        
    def _generate_kgrams(self, tokens: list) -> list:
        """
        Generates k-grams from the token list.
        """
        kgrams = []
        for i in range(len(tokens) - self.k + 1):
            kgram = "".join(tokens[i:i + self.k])
            kgrams.append(kgram)
        return kgrams
        
    def _hash_kgram(self, kgram: str) -> int:
        """
        Hashes a string kgram using SHA-256 and takes first 8 bytes as int.
        """
        return int(hashlib.sha256(kgram.encode('utf-8')).hexdigest()[:16], 16)
        
    def _winnow(self, hashes: list) -> set:
        """
        Applies the winnowing algorithm to select fingerprints.
        """
        fingerprints = set()
        if len(hashes) < self.w:
            return set(hashes)
            
        # Sliding window of size w
        for i in range(len(hashes) - self.w + 1):
            window = hashes[i:i + self.w]
            # Select the minimum hash in the window
            min_hash = min(window)
            fingerprints.add(min_hash)
            
        return fingerprints
        
    def get_fingerprints(self, source_code: str, lang: str = "python") -> set:
        tokens = self._tokenize_code(source_code, lang)
        kgrams = self._generate_kgrams(tokens)
        hashes = [self._hash_kgram(kg) for kg in kgrams]
        return self._winnow(hashes)
        
    def compute_jaccard(self, fp1: set, fp2: set) -> float:
        """
        Computes Jaccard similarity between two fingerprint sets.
        """
        if not fp1 and not fp2:
            return 1.0
        intersection = fp1.intersection(fp2)
        union = fp1.union(fp2)
        return len(intersection) / len(union) if len(union) > 0 else 0.0

if __name__ == "__main__":
    fp = Fingerprinter(k=3, w=3)
    code1 = """
def add(a, b):
    return a + b
"""
    code2 = """
def sum_vals(x, y):
    return x + y
"""
    set1 = fp.get_fingerprints(code1)
    set2 = fp.get_fingerprints(code2)
    score = fp.compute_jaccard(set1, set2)
    print(f"Jaccard Similarity (Winnowing): {score:.2f}")
