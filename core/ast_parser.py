import ast
import javalang
from pycparser import c_parser, c_ast
import javalang
from pycparser import c_parser, c_ast

class ASTParser:
    def __init__(self):
        pass
        
    def parse(self, source_code: str, lang: str = "python"):
        """
        Parses source code string into an Abstract Syntax Tree (AST) based on language.
        """
        try:
            if lang == "python":
                return ast.parse(source_code)
            elif lang == "java":
                return javalang.parse.parse(source_code)
            elif lang in ["cpp", "c"]:
                parser = c_parser.CParser()
                # pycparser requires clean C code without complex C++ templates
                # This is a limitation, but suffices for basic cheating detection in simple code
                return parser.parse(source_code)
        except Exception as e:
            print(f"Failed to parse {lang} source code: {e}")
            return None

    def extract_node_sequence(self, tree, lang: str = "python") -> list:
        """
        Walks the AST and extracts the sequence of node types.
        This ignores variable names and specific values, focusing purely on structure.
        """
        if not tree:
            return []
            
        sequence = []
        if lang == "python":
            for node in ast.walk(tree):
                sequence.append(type(node).__name__)
        elif lang == "java":
            for path, node in tree:
                sequence.append(type(node).__name__)
        elif lang in ["cpp", "c"]:
            class NodeVisitor(c_ast.NodeVisitor):
                def __init__(self):
                    self.seq = []
                def generic_visit(self, node):
                    self.seq.append(type(node).__name__)
                    super().generic_visit(node)
            visitor = NodeVisitor()
            visitor.visit(tree)
            sequence = visitor.seq
        
        return sequence

if __name__ == "__main__":
    parser = ASTParser()
    test_code = """
def add(a, b):
    return a + b
"""
    tree = parser.parse(test_code)
    seq = parser.extract_node_sequence(tree)
    print("Node sequence:", seq)
