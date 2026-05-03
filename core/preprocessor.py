import re
import ast

class Preprocessor:
    def __init__(self):
        pass
        
    def strip_comments_and_docstrings(self, source_code: str) -> str:
        """
        Strips comments and docstrings from Python source code.
        Uses Python's ast module to safely unparse the code without docstrings,
        but to preserve structure and formatting without comments, 
        using ast.unparse() removes all comments and standardizes formatting.
        """
        try:
            # Parse the source code into an AST
            parsed_ast = ast.parse(source_code)
            
            # Remove docstrings from modules, classes, and functions
            for node in ast.walk(parsed_ast):
                if not isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Module)):
                    continue
                if not len(node.body):
                    continue
                if not isinstance(node.body[0], ast.Expr):
                    continue
                if not hasattr(node.body[0], 'value') or not isinstance(node.body[0].value, ast.Constant):
                    continue
                if isinstance(node.body[0].value.value, str):
                    node.body.pop(0)
            
            # Unparse back to string - this automatically normalizes whitespace
            # and drops all single-line (#) comments as they aren't part of AST
            normalized_code = ast.unparse(parsed_ast)
            return normalized_code
            
        except SyntaxError as e:
            # If there's a syntax error, we can't parse it.
            # Fallback to regex-based comment removal
            print(f"SyntaxError during preprocessing: {e}")
            return self._regex_strip(source_code)
            
    def _regex_strip(self, source_code: str, lang: str = "python") -> str:
        if lang == "python":
            source_code = re.sub(r'#.*', '', source_code)
            # Remove python docstrings
            source_code = re.sub(r'(\"\"\"[\s\S]*?\"\"\"|\'\'\'[\s\S]*?\'\'\')', '', source_code)
        elif lang in ["cpp", "c", "java"]:
            # Remove // comments
            source_code = re.sub(r'//.*', '', source_code)
            # Remove /* */ comments
            source_code = re.sub(r'/\*[\s\S]*?\*/', '', source_code)
            
        # Remove extra blank lines
        source_code = re.sub(r'\n\s*\n', '\n', source_code)
        return source_code.strip()
        
    def normalize(self, source_code: str, lang: str = "python") -> str:
        '''
        Master method to normalize code for processing.
        Strips comments, docstrings, and converts to lowercase.
        '''
        if lang == "python":
            clean_code = self.strip_comments_and_docstrings(source_code)
        else:
            # For C++ and Java we just use regex stripping
            clean_code = self._regex_strip(source_code, lang)
        return clean_code

if __name__ == "__main__":
    test_code = '''
    # This is a comment
    def foo():
        """This is a docstring"""
        x = 10 # inline comment
        return x
    '''
    p = Preprocessor()
    print("Original:")
    print(test_code)
    print("---")
    print("Normalized:")
    print(p.normalize(test_code))
