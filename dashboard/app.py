import os
import gradio as gr
from core.combined_scorer import CombinedScorer
from ml.classifier import MLClassifier
from report.generator import ReportGenerator

# Initialize global components
scorer = CombinedScorer()
classifier = MLClassifier()
reporter = ReportGenerator()

def analyze_code(file1, file2, lang_choice):
    if file1 is None or file2 is None:
        return "Please upload two files.", None
        
    lang_map = {"Python": "python", "C++": "cpp", "Java": "java"}
    lang = lang_map.get(lang_choice, "python")
        
    try:
        # Gradio passes file paths or file objects depending on version.
        # If it's a file path, we read it.
        with open(file1.name, 'r') as f1, open(file2.name, 'r') as f2:
            code1 = f1.read()
            code2 = f2.read()
            
        # Get heuristic scores
        results = scorer.score_pair(code1, code2, lang)
        if "error" in results:
            return f"Error: {results['error']}", None
            
        # Get ML prediction (ML is trained on Python, but can be applied generically)
        ml_prob = classifier.predict(code1, code2) if lang == "python" else results['combined_score']
        
        # Generate HTML Report
        report_path = os.path.join(os.getcwd(), "plagiarism_report.html")
        reporter.generate(code1, code2, results, ml_prob, report_path)
        
        # Format textual output for UI
        summary = f"--- Analysis Results ---\n"
        summary += f"AST Similarity: {results['ast_similarity']*100:.1f}%\n"
        summary += f"CFG Similarity: {results['cfg_similarity']*100:.1f}%\n"
        summary += f"Winnowing Match: {results['winnowing_similarity']*100:.1f}%\n"
        summary += f"Combined Score: {results['combined_score']*100:.1f}%\n"
        summary += f"Heuristic Status: {results['status']}\n\n"
        summary += f"ML Prediction (Plagiarized Probability): {ml_prob*100:.1f}%\n"
        
        return summary, report_path
        
    except Exception as e:
        return f"An error occurred: {e}", None

def launch_dashboard():
    print("Launching CodeShield Dashboard...")
    
    with gr.Blocks(title="CodeShield") as app:
        gr.Markdown("# 🛡️ CodeShield - Plagiarism Detection Engine")
        gr.Markdown("Upload two source code files to analyze them for structural plagiarism using AST, CFG, and ML techniques.")
        
        with gr.Row():
            file1 = gr.File(label="Source Code 1", file_types=[".py", ".cpp", ".java", ".txt", ".c"])
            file2 = gr.File(label="Source Code 2", file_types=[".py", ".cpp", ".java", ".txt", ".c"])
            
        lang_dropdown = gr.Dropdown(choices=["Python", "C++", "Java"], value="Python", label="Select Language")
        btn = gr.Button("Analyze Pair")
        
        with gr.Row():
            output_text = gr.Textbox(label="Analysis Summary", lines=10)
            output_file = gr.File(label="Download HTML Report")
            
        btn.click(fn=analyze_code, inputs=[file1, file2, lang_dropdown], outputs=[output_text, output_file])
        
    app.launch(share=False, server_name="0.0.0.0", server_port=7860)

if __name__ == "__main__":
    launch_dashboard()
