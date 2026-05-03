import ast
import uuid
from graphviz import Digraph

class ASTVisualizer:
    def __init__(self):
        pass
        
    def _add_nodes_edges(self, dot, node, parent_name=None):
        if not node:
            return
            
        node_id = str(uuid.uuid4())
        node_label = type(node).__name__
        
        # We can add a bit more info for certain nodes, like names or values
        if isinstance(node, ast.Name):
            node_label += f"\\n({node.id})"
        elif isinstance(node, ast.Constant):
            # Trim long strings
            val_str = str(node.value)
            if len(val_str) > 15:
                val_str = val_str[:12] + "..."
            node_label += f"\\n({val_str})"
        elif isinstance(node, ast.FunctionDef):
            node_label += f"\\n({node.name})"
            
        dot.node(node_id, label=node_label, shape="box", style="rounded,filled", fillcolor="lightblue")
        
        if parent_name:
            dot.edge(parent_name, node_id)
            
        for child in ast.iter_child_nodes(node):
            self._add_nodes_edges(dot, child, node_id)

    def visualize(self, tree: ast.AST, output_filename="ast_output"):
        """
        Generates a PNG image of the AST using graphviz.
        """
        if not tree:
            print("No tree to visualize.")
            return None
            
        dot = Digraph(comment="Abstract Syntax Tree")
        self._add_nodes_edges(dot, tree)
        
        try:
            # Render to file (e.g., ast_output.png)
            output_path = dot.render(output_filename, format="png", cleanup=True)
            return output_path
        except Exception as e:
            print(f"Failed to render AST using graphviz: {e}")
            return None

if __name__ == "__main__":
    test_code = """
def add(a, b):
    return a + b
"""
    tree = ast.parse(test_code)
    viz = ASTVisualizer()
    output_file = viz.visualize(tree, "test_ast")
    print(f"Visualized AST saved to: {output_file}")
