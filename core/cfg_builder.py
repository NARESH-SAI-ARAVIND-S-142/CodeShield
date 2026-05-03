import ast
import networkx as nx

class CFGBuilder:
    def __init__(self):
        self.graph = nx.DiGraph()
        self.node_counter = 0

    def _get_new_node_id(self):
        self.node_counter += 1
        return f"n_{self.node_counter}"

    def build(self, tree: ast.AST) -> nx.DiGraph:
        """
        Builds a simplified Control Flow Graph from an AST.
        """
        self.graph.clear()
        self.node_counter = 0
        
        # We start by adding an entry node
        entry_node = self._get_new_node_id()
        self.graph.add_node(entry_node, label="ENTRY")
        
        # Traverse the main body
        if hasattr(tree, 'body'):
            self._process_block(tree.body, entry_node)
            
        return self.graph

    def _process_block(self, stmts, parent_id):
        current_parent = parent_id
        for stmt in stmts:
            node_id = self._get_new_node_id()
            label = type(stmt).__name__
            self.graph.add_node(node_id, label=label)
            self.graph.add_edge(current_parent, node_id)
            current_parent = node_id
            
            # Simplified recursive CFG generation for block statements
            if isinstance(stmt, ast.If):
                # Process body and orelse
                self._process_block(stmt.body, node_id)
                if stmt.orelse:
                    self._process_block(stmt.orelse, node_id)
            elif isinstance(stmt, (ast.For, ast.While)):
                self._process_block(stmt.body, node_id)
                # Loop back-edge (simplified)
                self.graph.add_edge(node_id, current_parent)
            elif isinstance(stmt, ast.FunctionDef):
                self._process_block(stmt.body, node_id)
                
        return current_parent

class CFGSimilarityScorer:
    def __init__(self):
        pass
        
    def compute_similarity(self, graph1: nx.DiGraph, graph2: nx.DiGraph) -> float:
        """
        Computes similarity between two CFGs using Graph Edit Distance (GED).
        Since GED is NP-hard, we use optimize=True with timeout for larger graphs,
        or we approximate using graph structural metrics (e.g., node/edge counts,
        degree histograms, or Grakel kernels).
        For simplicity and speed, we will approximate using node labels and edges.
        """
        # Exact GED takes too long, let's use a quick approximation:
        # We can compare the sorted list of node labels and the graph density/edges.
        
        labels1 = sorted([d.get('label', '') for n, d in graph1.nodes(data=True)])
        labels2 = sorted([d.get('label', '') for n, d in graph2.nodes(data=True)])
        
        # Use Jaccard similarity on node labels
        set1 = set(labels1)
        set2 = set(labels2)
        if not set1 and not set2:
            return 1.0
        
        jaccard = len(set1.intersection(set2)) / len(set1.union(set2)) if len(set1.union(set2)) > 0 else 0
        
        # Incorporate structural similarity
        edge_ratio = min(graph1.number_of_edges(), graph2.number_of_edges()) / max(graph1.number_of_edges(), graph2.number_of_edges()) if max(graph1.number_of_edges(), graph2.number_of_edges()) > 0 else 1.0
        
        return (jaccard * 0.5) + (edge_ratio * 0.5)

if __name__ == "__main__":
    test_code_1 = '''
def calculate():
    x = 10
    if x > 5:
        return x
    return 0
'''
    test_code_2 = '''
def calc():
    y = 10
    if y > 5:
        return y
    return 0
'''
    import core.ast_parser as ast_parser
    parser = ast_parser.ASTParser()
    tree1 = parser.parse(test_code_1)
    tree2 = parser.parse(test_code_2)
    
    builder = CFGBuilder()
    cfg1 = builder.build(tree1)
    cfg2 = builder.build(tree2)
    
    scorer = CFGSimilarityScorer()
    score = scorer.compute_similarity(cfg1, cfg2)
    print(f"CFG Similarity Score: {score:.2f}")
