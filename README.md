<div align="center">

# 🛡️ CodeShield

### Advanced Multi-Language Code Plagiarism Detection Engine

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Status: Production Ready](https://img.shields.io/badge/status-Production%20Ready-success.svg)]()
[![scikit-learn](https://img.shields.io/badge/ML-scikit--learn-F7931E.svg?logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![NetworkX](https://img.shields.io/badge/Graphs-NetworkX-4B8BBE.svg)](https://networkx.org/)
[![Gradio](https://img.shields.io/badge/UI-Gradio-FF7F00.svg)](https://gradio.app/)

<br/>

*A compiler-grade plagiarism detection system powered by*
*Abstract Syntax Trees • Control Flow Graphs • Token Winnowing • Machine Learning*

<br/>

[Features](#-features) • [How It Works](#-how-it-works) • [Quick Start](#-quick-start) • [Benchmarks](#-benchmark-results) • [API Reference](#-api-reference) • [Architecture](#-architecture)

---

</div>

## 📖 Overview

**CodeShield** is a production-grade plagiarism detection engine designed to analyze programming submissions for academic cheating, competitive programming fraud, and intellectual property theft — inspired by Stanford's [MOSS](https://theory.stanford.edu/~aiken/moss/) system.

Unlike simple text-diff tools that can be trivially defeated by renaming variables or adding comments, **CodeShield understands code at the structural level**. It combines four independent detection layers:

1. **AST Fingerprinting** — Compares the logical skeleton of code, ignoring identifiers.
2. **Control Flow Graph Similarity** — Maps execution paths into directed graphs and measures topological distance.
3. **Token Winnowing** — A robust, noise-resistant fingerprinting algorithm (the same technique behind Stanford's MOSS).
4. **Machine Learning Classifier** — A Random Forest model trained on heuristic features to output a definitive plagiarism probability.

Each layer is intentionally designed to be **resistant to a different category of obfuscation**, making the combined system extremely difficult to fool.

---

## 🕵️ Detectable Cheating Techniques

CodeShield is highly resilient to evasion tactics. It automatically catches:

| Technique | Example | Detection Method |
| :--- | :--- | :--- |
| 🔄 **Variable Renaming** | `x` → `temp`, `count` → `c` | AST Fingerprinting (ignores identifiers) |
| 📝 **Comment Stripping** | Removing or adding comments | Preprocessor (strips all comments before analysis) |
| 🔀 **Code Reordering** | Swapping independent blocks | Token Winnowing (order-resistant k-gram matching) |
| 🔁 **Loop Transformation** | `for` → `while` conversion | CFG Similarity (same execution graph) |
| 💀 **Dead Code Insertion** | Adding `print("noise")` | AST + Winnowing (noise dilution is minimal) |
| 🌌 **Whitespace Changes** | Reformatting indentation | Preprocessor (normalizes all whitespace) |
| ⚡ **Logic Equivalence** | `a+b` vs `b+a`, `i++` vs `i+=1` | AST node-type sequences remain identical |

---

## 🌐 Supported Languages

| Language | Parser | AST | CFG | Winnowing | Status |
| :--- | :--- | :---: | :---: | :---: | :--- |
| 🐍 **Python** | Native `ast` module | ✅ | ✅ | ✅ | Full support |
| ☕ **Java** | `javalang` | ✅ | — | ✅ | AST + Winnowing |
| ⚙️ **C / C++** | `pycparser` | ✅ | — | ✅ | AST + Winnowing |

> **Note:** CFG analysis is currently only available for Python. For Java and C++, the system automatically adjusts scoring weights to compensate (50% AST / 50% Winnowing).

---

## 🚀 Features

| Feature | Description |
| :--- | :--- |
| **AST Fingerprinting** | Parses code into an Abstract Syntax Tree, extracts node-type sequences, and compares them using the Ratcliff/Obershelp algorithm — completely ignoring variable names and literal values. |
| **CFG Analysis** | Constructs a directed Control Flow Graph (NetworkX `DiGraph`) from `If`, `For`, `While`, and `FunctionDef` nodes, then approximates Graph Edit Distance via node-label histograms and edge density. |
| **Token Winnowing** | Tokenizes code, normalizes identifiers to `V` and literals to `L`, generates k-gram hashes (SHA-256), and selects fingerprints using a sliding-window minimum approach — the same algorithm powering Stanford's MOSS. |
| **ML Classifier** | Extracts the 3 heuristic scores as features and trains a `RandomForestClassifier` (100 estimators) on labeled pairs — outputs a calibrated probability `[0.0, 1.0]`. |
| **Web Dashboard** | Interactive Gradio UI with file upload, language selection dropdown, real-time analysis summary, and downloadable HTML report. |
| **HTML Reports** | Standalone, beautifully styled Jinja2 reports with side-by-side code comparison, metric cards, and optional AST tree visualizations rendered via Graphviz. |
| **Multi-Language** | Single unified API (`score_pair(code1, code2, lang)`) that seamlessly routes to the appropriate parser and tokenizer. |

---

## ⚙️ How It Works

### System Architecture

```mermaid
graph TD
    subgraph Input
        A["📄 Code Submission A"]
        B["📄 Code Submission B"]
    end

    subgraph Preprocessing
        C["🧹 Preprocessor<br/>Strip comments, normalize whitespace"]
    end

    subgraph Analysis Engine
        D["🌳 AST Parser<br/>Extract node-type sequences"]
        E["🔀 CFG Builder<br/>Build execution flow graph"]
        F["🔑 Token Fingerprinter<br/>k-gram hashing + winnowing"]
    end

    subgraph Scoring
        G["📊 Similarity Engine<br/>SequenceMatcher / Jaccard / GED"]
        H["🤖 Random Forest ML<br/>Trained classifier"]
    end

    subgraph Output
        I["🖥️ Gradio Dashboard"]
        J["📋 HTML Report"]
    end

    A --> C
    B --> C
    C --> D
    C --> E
    C --> F
    D -->|"AST Sim Score"| G
    E -->|"CFG Sim Score"| G
    F -->|"Winnow Sim Score"| G
    G -->|"Feature Vector [ast, cfg, winnow]"| H
    H -->|"Probability 0.0 → 1.0"| I
    H -->|"Probability 0.0 → 1.0"| J
```

### Algorithm Deep-Dive

<details>
<summary><b>🌳 Method 1 — AST Fingerprinting</b></summary>

<br/>

**Goal:** Compare the *logical skeleton* of two programs, ignoring superficial differences.

**Algorithm:**
1. Parse source code into an Abstract Syntax Tree using `ast.parse()` (Python), `javalang.parse.parse()` (Java), or `pycparser.CParser()` (C/C++).
2. Walk the tree and extract a flat sequence of **node type names** (e.g., `[Module, FunctionDef, arguments, arg, Return, BinOp, Name, Add, Name]`).
3. Variable names, function names, and literal values are **completely discarded** — only the structural types remain.
4. Compare two sequences using `difflib.SequenceMatcher` (Ratcliff/Obershelp algorithm), which returns a ratio `[0.0, 1.0]`.

**Why it works:** Two programs that are logically identical — even with every variable renamed — will produce nearly identical AST node sequences.

</details>

<details>
<summary><b>🔀 Method 2 — Control Flow Graph (CFG) Similarity</b></summary>

<br/>

**Goal:** Detect structural similarity in *execution flow*, not just syntax.

**Algorithm:**
1. Traverse the AST and construct a `networkx.DiGraph` where:
   - Each **node** = a statement type (e.g., `If`, `For`, `While`, `Return`, `Assign`).
   - Each **edge** = a possible execution transition.
   - Loop constructs get back-edges to model iteration.
2. For comparison, extract sorted **node label histograms** and compute **Jaccard Similarity** on the label sets.
3. Compute **edge ratio** = `min(edges₁, edges₂) / max(edges₁, edges₂)`.
4. Final CFG Score = `0.5 × Jaccard(labels) + 0.5 × EdgeRatio`.

**Why it works:** Converting a `for` loop to a `while` loop barely changes the CFG structure — both produce the same conditional branch with a back-edge.

</details>

<details>
<summary><b>🔑 Method 3 — Token Winnowing (MOSS-Style)</b></summary>

<br/>

**Goal:** Create a noise-resistant structural fingerprint that survives reordering and formatting.

**Algorithm (based on [Schleimer, Wilkerson & Aiken, 2003](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf)):**
1. **Tokenize** source code using Python's `tokenize` module (or regex for Java/C++).
2. **Normalize** tokens: all identifiers → `V`, all literals → `L`, keywords preserved.
3. Generate all **k-grams** (contiguous subsequences of length k=5) from the token stream.
4. **Hash** each k-gram using SHA-256 (truncated to 64-bit integer).
5. Apply the **winnowing algorithm**: slide a window of size `w=4` over the hash sequence; from each window, select the **minimum hash** as a fingerprint.
6. Compare the two fingerprint **sets** using **Jaccard Similarity**: `|A ∩ B| / |A ∪ B|`.

**Why it works:** The winnowing algorithm guarantees that any sufficiently long matching substring will share at least one fingerprint — providing both high recall and resistance to noise insertion.

</details>

<details>
<summary><b>🤖 Method 4 — Random Forest ML Classifier</b></summary>

<br/>

**Goal:** Learn the optimal combination of heuristic signals to produce a calibrated plagiarism probability.

**Algorithm:**
1. **Feature extraction:** For each code pair, compute three features: `[ast_sim, cfg_sim, winnow_sim]`.
2. **Dataset construction:** Generate positive examples from known plagiarized pairs (5 built-in) and negative examples by cross-comparing unrelated submissions.
3. **Training:** Fit a `RandomForestClassifier(n_estimators=100)` from scikit-learn.
4. **Inference:** `model.predict_proba(X)[0][1]` → probability that the pair is plagiarized.

**Why it works:** Each heuristic captures a different signal. The Random Forest learns which combinations indicate real cheating vs. coincidental similarity (e.g., two different binary search implementations).

</details>

---

## 📦 Quick Start

### Prerequisites
- Python 3.10 or higher
- `graphviz` system package (for AST tree image rendering)

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/codeshield.git
cd codeshield

# 2. Create & activate virtual environment
python3 -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# 3. Install Python dependencies
pip install -r requirements.txt

# 4. Install Graphviz system package
sudo apt-get install graphviz   # Ubuntu / Debian
# brew install graphviz         # macOS
# choco install graphviz        # Windows

# 5. Set Python path
export PYTHONPATH=.             # Linux / macOS
# set PYTHONPATH=.              # Windows
```

### Run in 3 Commands

```bash
# Train the ML model (one-time)
python ml/classifier.py

# Run the test suite to verify everything works
python tests/test_all_pairs.py

# Launch the web dashboard
python dashboard/app.py
```

Then open **http://127.0.0.1:7860** in your browser.

---

## 📊 Benchmark Results

The following results were generated by running CodeShield's analysis engine against 7 pre-configured test pairs covering various cheating techniques.

### Python Pairs

| Pair | Cheating Technique | AST | CFG | Winnow | Combined | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Pair 1** | Variable renaming + `for`→`while` | 75% | 100% | 33% | **71%** | 🟠 LIKELY CHEAT |
| **Pair 2** | Reordering + dead code insertion | 91% | 100% | 68% | **87%** | 🔴 PLAGIARISM |
| **Pair 3** | De Morgan's law + reversed operands | 88% | 100% | 38% | **77%** | 🟠 LIKELY CHEAT |
| **Pair 4** | Loop → list comprehension | 52% | 100% | 30% | **62%** | 🟠 LIKELY CHEAT |
| **Pair 5** | Mid-point calculation change + logic swap | 83% | 100% | 47% | **78%** | 🟠 LIKELY CHEAT |

### Java & C++ Pairs

| Pair | Language | AST | CFG | Winnow | Combined | Status |
| :--- | :--- | ---: | ---: | ---: | ---: | :--- |
| **Java Fibonacci** | ☕ Java | 90.7% | — | 38.5% | **64.6%** | 🟠 LIKELY CHEAT |
| **C++ Fibonacci** | ⚙️ C++ | 92.2% | — | 33.3% | **62.8%** | 🟠 LIKELY CHEAT |

> **Key Insight:** All plagiarized pairs were correctly flagged as `LIKELY CHEAT` or `PLAGIARISM`, demonstrating that variable renaming, loop transformations, dead code, and logic restructuring **do not fool the engine**.

---

## 📚 API Reference

### `CombinedScorer` — The Main Entry Point

```python
from core.combined_scorer import CombinedScorer

scorer = CombinedScorer(ast_weight=0.3, cfg_weight=0.3, winnow_weight=0.4)
results = scorer.score_pair(source_code_1, source_code_2, lang="python")
```

**Parameters:**
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `ast_weight` | `float` | `0.3` | Weight for AST similarity in combined score |
| `cfg_weight` | `float` | `0.3` | Weight for CFG similarity in combined score |
| `winnow_weight` | `float` | `0.4` | Weight for winnowing similarity in combined score |

**`score_pair()` Parameters:**
| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `source1` | `str` | *required* | Source code of submission 1 |
| `source2` | `str` | *required* | Source code of submission 2 |
| `lang` | `str` | `"python"` | Language: `"python"`, `"java"`, `"cpp"`, or `"c"` |

**Returns:** `dict`
```python
{
    "ast_similarity": 0.75,         # float [0.0, 1.0]
    "cfg_similarity": 1.00,         # float [0.0, 1.0]
    "winnowing_similarity": 0.33,   # float [0.0, 1.0]
    "combined_score": 0.71,         # float [0.0, 1.0]
    "status": "LIKELY CHEAT"        # str: CLEAN | SUSPICIOUS | LIKELY CHEAT | PLAGIARISM
}
```

---

### `MLClassifier` — Machine Learning Predictions

```python
from ml.classifier import MLClassifier

clf = MLClassifier()
clf.train("tests")                          # Train on labeled pairs
prob = clf.predict(source_code_1, source_code_2)  # Returns float [0.0, 1.0]
```

---

### `ReportGenerator` — HTML Report Output

```python
from report.generator import ReportGenerator

reporter = ReportGenerator()
reporter.generate(code1, code2, results_dict, ml_probability, "output_report.html")
```

---

## 📊 Similarity Score Thresholds

| Score Range | Status | Interpretation |
| :--- | :--- | :--- |
| `0.00 – 0.30` | 🟢 **CLEAN** | Entirely different solutions. No concern. |
| `0.30 – 0.60` | 🟡 **SUSPICIOUS** | Noticeable structural overlaps; warrants manual review. |
| `0.60 – 0.80` | 🟠 **LIKELY CHEAT** | Strong similarity; highly probable code sharing. |
| `0.80 – 1.00` | 🔴 **PLAGIARISM** | Near-identical logical structure. Definite cheating. |

---

## 🛠️ Tech Stack

| Component | Technology | Purpose |
| :--- | :--- | :--- |
| **Language** | Python 3.10+ | Core implementation |
| **AST Parsing** | `ast`, `javalang`, `pycparser` | Multi-language syntax tree extraction |
| **Graph Library** | NetworkX | CFG construction and analysis |
| **ML Framework** | scikit-learn | Random Forest classifier |
| **Tokenizer** | Python `tokenize` + regex | Token normalization and extraction |
| **Web UI** | Gradio | Interactive analysis dashboard |
| **Visualization** | Graphviz | AST tree diagram rendering |
| **Reporting** | Jinja2 | HTML report templating |
| **Data** | pandas, NumPy | Feature matrix manipulation |

---

## 📁 Architecture

```text
codeshield/
│
├── core/                           # ── Detection Engine ──────────────────
│   ├── preprocessor.py             # Code normalization, comment stripping
│   ├── ast_parser.py               # Multi-language AST sequence extraction
│   ├── cfg_builder.py              # CFG construction & graph similarity
│   ├── fingerprinter.py            # Winnowing algorithm, k-gram hashing
│   ├── similarity.py               # SequenceMatcher-based comparison
│   └── combined_scorer.py          # Weighted score aggregation
│
├── ml/                             # ── Machine Learning ──────────────────
│   ├── dataset/                    # Training data storage
│   ├── feature_extractor.py        # Converts code pairs → feature vectors
│   └── classifier.py              # RandomForest training & prediction
│
├── report/                         # ── Report Generation ─────────────────
│   ├── generator.py                # Jinja2-based HTML report engine
│   └── templates/
│       └── report.html             # Styled report template
│
├── dashboard/                      # ── Web Interface ─────────────────────
│   └── app.py                      # Gradio UI with file upload & analysis
│
├── tests/                          # ── Test Cases ────────────────────────
│   ├── sample_original.py          # Pair 1: Fibonacci (original)
│   ├── sample_plagiarized.py       # Pair 1: Fibonacci (plagiarized)
│   ├── pair2_orig.py               # Pair 2: Stats (original)
│   ├── pair2_plag.py               # Pair 2: Stats (dead code + reorder)
│   ├── pair3_orig.py               # Pair 3: Access check (original)
│   ├── pair3_plag.py               # Pair 3: Access check (De Morgan's)
│   ├── pair4_orig.py               # Pair 4: Even squares (for loop)
│   ├── pair4_plag.py               # Pair 4: Even squares (list comp)
│   ├── pair5_orig.py               # Pair 5: Binary search (original)
│   ├── pair5_plag.py               # Pair 5: Binary search (logic swap)
│   ├── sample_java_orig.java       # Java pair (original)
│   ├── sample_java_plag.java       # Java pair (plagiarized)
│   ├── sample_cpp_orig.cpp         # C++ pair (original)
│   ├── sample_cpp_plag.cpp         # C++ pair (plagiarized)
│   └── test_all_pairs.py           # Automated test runner
│
├── visualize/                      # ── Visualization ─────────────────────
│   └── ast_visualizer.py           # Graphviz AST tree renderer
│
├── config.py                       # Global configuration
├── requirements.txt                # Python dependencies
├── LICENSE                         # MIT License
└── README.md                       # This file
```

---

## 🤝 Contributing

Contributions are welcome! Here are some ideas for improvement:

- 🌍 **Add more languages** (JavaScript, Go, Rust) by implementing new parser adapters in `ast_parser.py`.
- 📊 **Expand the ML dataset** with hundreds of labeled pairs to improve classifier accuracy.
- 🔀 **Implement full CFG for Java/C++** by building language-specific control flow graph builders.
- 🧪 **Add unit tests** with `pytest` for each core module.
- 🎨 **Improve the Gradio UI** with side-by-side code highlighting and diff views.

### Development Setup
```bash
git clone https://github.com/yourusername/codeshield.git
cd codeshield
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=.
python tests/test_all_pairs.py  # Verify everything works
```

---

## 📜 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgements

- [Stanford MOSS](https://theory.stanford.edu/~aiken/moss/) — The original inspiration for code plagiarism detection.
- [Winnowing Algorithm Paper](https://theory.stanford.edu/~aiken/publications/papers/sigmod03.pdf) — Schleimer, Wilkerson & Aiken, SIGMOD 2003.
- [NetworkX](https://networkx.org/) — Graph construction and analysis.
- [scikit-learn](https://scikit-learn.org/) — Machine learning framework.
- [Gradio](https://gradio.app/) — Rapid UI prototyping.

---

<div align="center">

**⭐ If this project helped you, consider giving it a star! ⭐**

<br/>

*Built with ❤️ for maintaining academic integrity.*

<br/>

<sub>CodeShield — Because code structure doesn't lie.</sub>

</div>
