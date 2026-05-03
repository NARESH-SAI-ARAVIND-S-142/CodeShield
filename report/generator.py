import os
import ast
from jinja2 import Environment, FileSystemLoader
from visualize.ast_visualizer import ASTVisualizer

class ReportGenerator:
    def __init__(self):
        # Setup Jinja2 environment
        template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        self.env = Environment(loader=FileSystemLoader(template_dir))
        self.visualizer = ASTVisualizer()
        
    def generate(self, code1: str, code2: str, results: dict, ml_prob: float, output_path: str = "report.html"):
        """
        Generates an HTML report from template and results.
        """
        template = self.env.get_template('report.html')
        
        # Optionally generate AST image for the first file
        ast_img_path = None
        try:
            tree = ast.parse(code1)
            # Output to the same directory as the report
            img_out = os.path.splitext(output_path)[0] + "_ast"
            ast_img_path = self.visualizer.visualize(tree, img_out)
            # We want the relative path for the HTML if possible, or just the basename
            if ast_img_path:
                ast_img_path = os.path.basename(ast_img_path)
        except Exception as e:
            print(f"Could not generate AST visualization for report: {e}")
            
        html_out = template.render(
            code1=code1,
            code2=code2,
            ast_sim=results.get('ast_similarity', 0),
            cfg_sim=results.get('cfg_similarity', 0),
            winnow_sim=results.get('winnowing_similarity', 0),
            combined_score=results.get('combined_score', 0),
            status=results.get('status', 'UNKNOWN'),
            ml_prob=ml_prob,
            ast_img=ast_img_path
        )
        
        with open(output_path, "w") as f:
            f.write(html_out)
            
        return output_path

if __name__ == "__main__":
    rg = ReportGenerator()
    results = {"ast_similarity": 0.9, "cfg_similarity": 0.8, "winnowing_similarity": 0.85, "combined_score": 0.85, "status": "PLAGIARISM"}
    path = rg.generate("print('hello')", "print('hi')", results, 0.9)
    print(f"Test report generated at {path}")
