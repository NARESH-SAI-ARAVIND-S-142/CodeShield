# CodeShield — Full Code Deep-Dive (Learn This Cold)

Based on your ACTUAL code (core/, ml/, dashboard/, report/, visualize/). Read once end to end,
then drill the "Say this in the interview" boxes.

---

## ⚠️ Two honesty flags — fix your story before the interview

1. **Dataset size.** Your resume says "7 labeled code pairs" / "100% accuracy on all
   benchmark pairs." Looking at the actual code (`ml/feature_extractor.py:build_dataset`),
   the dataset is built from exactly **5 original/plagiarized pairs** (`tests/pair1..5`),
   plus a synthetic "clean" pair for each by cross-matching with the next pair's original.
   That's roughly **10 total rows**, split 80/20 for train/test — meaning your test set is
   about **2 rows**. "100% accuracy" on a 2-row test set is not a meaningful accuracy claim,
   it's just "the model happened to get both right." **Say this honestly if asked**: "The
   dataset was intentionally small and hand-crafted for this proof of concept — 5 plagiarized
   pairs plus synthetic negatives, about 10 samples total. I know that's too small to draw
   real statistical conclusions; the value was in proving the feature-engineering pipeline
   works end-to-end, not in the accuracy number itself." This is a MUCH stronger answer than
   letting him assume you think 100% accuracy on 2 rows means something.

2. **CFG similarity is Python-only.** For C++/Java, `combined_score` silently drops the CFG
   term and reweights AST/Winnowing 50/50 (see `combined_scorer.py`). Know this so you don't
   get caught claiming full 3-feature support across all three languages.

---

## 1. The big picture — what this project actually is

**In one sentence:** given two source code files, produce a similarity score that tries to
answer "was one copied from the other, even if renamed/reformatted?" — using three
independent structural signals, combined first by a hand-tuned weighted average, and
separately by a trained ML classifier.

**Why three signals instead of one:** naive plagiarism detection (e.g. exact text diff)
fails the moment someone renames variables or reformats whitespace. Each of your three
signals is specifically designed to survive a different kind of superficial change:

| Signal | Survives... | Doesn't survive... |
|---|---|---|
| AST node-sequence similarity | Variable renaming, whitespace | Reordering statements, algorithm changes |
| CFG (control flow graph) similarity | Variable renaming, statement reordering within structure | Changing the actual control logic/branches |
| Winnowing fingerprint (Jaccard) | Small local edits, insertions | Doesn't care about semantic structure — catches copy-pasted chunks even across different overall structure |

**Say this in the interview:** "I used three independent structural signals rather than one
because each is robust to a different obfuscation strategy — someone can rename every
variable and still get caught by AST/CFG similarity, or restructure the code and still get
caught by winnowing fingerprints on unchanged chunks."

---

## 2. The pipeline, file by file

```
core/preprocessor.py   → strips comments/docstrings, normalizes code
core/ast_parser.py     → parses into AST, extracts node-type sequence
core/similarity.py     → AST sequence similarity (SequenceMatcher)
core/cfg_builder.py    → builds control flow graph, computes CFG similarity
core/fingerprinter.py  → winnowing algorithm → Jaccard similarity
core/combined_scorer.py→ fuses all 3 into one weighted score
ml/feature_extractor.py→ wraps combined_scorer's 3 raw scores as ML features
ml/classifier.py       → RandomForestClassifier trained on those 3 features
dashboard/app.py        → Gradio UI wrapping everything
report/generator.py     → renders an HTML report (Jinja2) with an AST visualization
```

**Say this in the interview:** "The pipeline has two layers — a deterministic, hand-tuned
scoring layer (combined_scorer.py) that produces three similarity numbers, and a learned
layer (the Random Forest) that takes those same three numbers as features and learns its own
decision boundary instead of a fixed weighted average."

---

## 3. `core/preprocessor.py` — normalization (the unglamorous but important first step)

```python
def strip_comments_and_docstrings(self, source_code: str) -> str:
    parsed_ast = ast.parse(source_code)
    for node in ast.walk(parsed_ast):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef, ast.Module)):
            if node.body and isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
                if isinstance(node.body[0].value.value, str):
                    node.body.pop(0)         # remove the docstring node
    normalized_code = ast.unparse(parsed_ast)   # regenerate clean source from the AST
    return normalized_code
```

**The clever trick here:** rather than regex-stripping comments (fragile — breaks on strings
containing `#`, multi-line edge cases, etc.), you **parse to AST, delete docstring nodes
directly from the tree, then use `ast.unparse()` to regenerate clean source code.** Since
`#` comments were never part of the AST to begin with, `ast.unparse()` drops them for free
as a side effect of round-tripping through the tree. This also normalizes all whitespace/
formatting automatically, since `unparse()` produces its own canonical formatting regardless
of how the original was styled.

There's a fallback (`_regex_strip`) for when `ast.parse` fails (syntax errors) or for
non-Python languages, using plain regex for `//`, `/* */`, and Python `#`/triple-quote
patterns.

**Say this in the interview:** "Instead of regex-stripping comments, which is fragile around
edge cases like comment-looking text inside strings, I parse to AST, remove docstring nodes
directly, and use `ast.unparse()` to regenerate the source — that also has the side benefit
of normalizing all formatting/whitespace differences for free, since comments were never
part of the AST in the first place."

---

## 4. `core/ast_parser.py` — turning code into a structural fingerprint

```python
def extract_node_sequence(self, tree, lang="python") -> list:
    sequence = []
    for node in ast.walk(tree):
        sequence.append(type(node).__name__)   # e.g. 'FunctionDef', 'BinOp', 'Return'...
    return sequence
```

**The key idea:** you don't care about variable *names*, string *values*, or specific
numbers — you only keep the **type** of each AST node, in traversal order. So:

```python
def add(a, b): return a + b
def sum_vals(x, y): return x + y
```

produce **identical** node-type sequences — `['Module', 'FunctionDef', 'arguments', 'arg',
'arg', 'Return', 'BinOp', 'Name', 'Add', 'Name', ...]` — even though every identifier
differs. This is exactly the "survives renaming" property from the table above.

Multi-language support via three different parsers:
- Python → built-in `ast` module
- Java → `javalang` library
- C/C++ → `pycparser` (noted limitation: doesn't handle complex C++ templates — comment in
  code explicitly flags this as a known constraint, good to be upfront about if asked)

**Say this in the interview:** "I walk the AST and keep only node *types*, discarding names
and literal values — that's what makes the comparison invariant to variable renaming while
still being sensitive to actual structural differences."

---

## 5. `core/similarity.py` — comparing two node-type sequences

```python
matcher = difflib.SequenceMatcher(None, seq1, seq2)
return matcher.ratio()
```

Uses Python's built-in `difflib.SequenceMatcher` — the **Ratcliff/Obershelp algorithm**,
which finds the longest matching contiguous blocks between two sequences recursively, then
computes a ratio: `2 * M / T` where `M` is total matched elements and `T` is the total length
of both sequences combined. Returns a value in `[0, 1]`.

**If asked "why not just edit distance (Levenshtein)":** SequenceMatcher's block-matching
approach handles insertions/reordering of whole chunks more gracefully than raw edit
distance, and it's a well-tested standard library tool rather than something you'd need to
implement and validate yourself — a reasonable engineering tradeoff for a project at this
scope.

---

## 6. `core/cfg_builder.py` — control flow graph, and an approximation you should own honestly

### Building the graph

```python
class CFGBuilder:
    def _process_block(self, stmts, parent_id):
        for stmt in stmts:
            node_id = self._get_new_node_id()
            self.graph.add_node(node_id, label=type(stmt).__name__)
            self.graph.add_edge(current_parent, node_id)
            current_parent = node_id
            if isinstance(stmt, ast.If):
                self._process_block(stmt.body, node_id)
                if stmt.orelse: self._process_block(stmt.orelse, node_id)
            elif isinstance(stmt, (ast.For, ast.While)):
                self._process_block(stmt.body, node_id)
                self.graph.add_edge(node_id, current_parent)   # loop back-edge
```

This walks the AST's statement list and builds a `networkx.DiGraph` — one node per
statement, edges representing execution order, with special handling for `if` branches
(both `body` and `orelse` get connected) and loops (an explicit back-edge from the loop body
back to the loop node, representing "control can return here").

**This is a simplified CFG, not a textbook-precise one** — real CFGs use basic blocks
(maximal straight-line sequences) as nodes, not individual statements. Your version is
statement-level, which is coarser but much simpler to build and still captures the branching
structure that matters for plagiarism detection.

### The similarity function — an important limitation to be upfront about

```python
def compute_similarity(self, graph1, graph2) -> float:
    """
    Computes similarity ... using Graph Edit Distance (GED).
    Since GED is NP-hard, we ... approximate using node labels and edges.
    """
    labels1 = sorted([d.get('label', '') for n, d in graph1.nodes(data=True)])
    labels2 = sorted([d.get('label', '') for n, d in graph2.nodes(data=True)])
    jaccard = len(set1.intersection(set2)) / len(set1.union(set2))
    edge_ratio = min(edges1, edges2) / max(edges1, edges2)
    return (jaccard * 0.5) + (edge_ratio * 0.5)
```

**Be very honest about this one — it's the weakest link and a compiler-minded interviewer
will likely probe it.** The docstring itself says the "real" approach would be Graph Edit
Distance, which is NP-hard to compute exactly. What's actually implemented is a cheap
approximation: Jaccard similarity of the **set** of node-type labels (ignoring graph
topology entirely for that half) plus a ratio of edge counts (again, ignoring which edges
connect what). **This means the CFG "similarity" as coded doesn't really check graph
structure/shape at all — two completely different-shaped graphs with the same multiset of
statement types would score identically to two structurally identical graphs.**

**Say this in the interview (own it, don't hide it):** "The real metric for CFG similarity
would be graph edit distance, but that's NP-hard, so I approximated it with node-label
Jaccard similarity plus an edge-count ratio. I know that approximation is fairly weak — it's
sensitive to what statement types appear, but not to how they're actually connected. If I
extended this, I'd look at graph kernels — like Weisfeiler-Lehman kernels — which are a
standard, tractable way to compare graph structure without full GED, and would actually
capture topology instead of just aggregate counts."

This is a great answer because it (a) shows you understand what the code actually does, not
just what the docstring claims, (b) shows self-awareness about a real limitation, and (c)
names a legitimate, more sophisticated technique (graph kernels / Weisfeiler-Lehman) as the
"right" next step — which reads very well to someone with a research/compiler background.

---

## 7. `core/fingerprinter.py` — the winnowing algorithm (your paper implementation)

This implements the algorithm from **Schleimer, Wilkerson & Aiken, "Winnowing: Local
Algorithms for Document Fingerprinting," SIGMOD 2003** — the same core technique behind
MOSS (Measure of Software Similarity), the plagiarism detector widely used in university
CS courses. Actually implementing a real published algorithm (not just calling a library)
is a good, honest thing to lead with.

### Step 1 — Tokenize and abstract

```python
if tok.type == tokenize.NAME and not tok.string.startswith('__'):
    if keyword.iskeyword(tok.string):
        tokens.append(tok.string)   # keep real keywords: if, for, return, def...
    else:
        tokens.append('V')          # abstract ALL identifiers to a single symbol 'V'
elif tok.type in (tokenize.STRING, tokenize.NUMBER):
    tokens.append('L')              # abstract ALL literals to a single symbol 'L'
```

Every variable/function name becomes the literal string `'V'`; every string/number literal
becomes `'L'`. Keywords (`if`, `for`, `return`...) are preserved as-is. This is deliberate —
it means `x = 5` and `total_count = 42` tokenize to the exact same abstracted sequence:
`['V', '=', 'L']`. This is what makes winnowing robust to renaming and literal substitution,
same spirit as the AST approach but working at the raw token level instead of parse-tree
level.

### Step 2 — Generate k-grams

```python
def _generate_kgrams(self, tokens: list) -> list:
    kgrams = []
    for i in range(len(tokens) - self.k + 1):
        kgram = "".join(tokens[i:i + self.k])
        kgrams.append(kgram)
    return kgrams
```

A **k-gram** is a sliding window of `k` consecutive tokens, concatenated into one string.
With `k=5` (your default), if the token stream is `[V, =, L, +, V, *, L]`, the k-grams are
overlapping 5-token windows: `V=L+V`, `=L+V*`, `L+V*L`, etc. **Why k-grams and not whole-file
hashing:** k-grams let you detect **partial** copying — even if only a chunk of the file was
copied and the rest rewritten, the copied chunk's k-grams will still match.

### Step 3 — Hash each k-gram

```python
def _hash_kgram(self, kgram: str) -> int:
    return int(hashlib.sha256(kgram.encode('utf-8')).hexdigest()[:16], 16)
```

SHA-256 hash of each k-gram string, truncated to the first 16 hex characters (64 bits) and
converted to an integer. **Why hash at all:** turns variable-length strings into fixed-size
integers that are cheap to compare and store, and SHA-256's near-uniform distribution means
hash collisions between genuinely different k-grams are astronomically unlikely.

### Step 4 — Winnowing: the actual "smart" part

```python
def _winnow(self, hashes: list) -> set:
    fingerprints = set()
    for i in range(len(hashes) - self.w + 1):
        window = hashes[i:i + self.w]
        min_hash = min(window)          # pick the SMALLEST hash in this window
        fingerprints.add(min_hash)
    return fingerprints
```

**This is the core insight of the whole algorithm, and the thing to be able to explain
cleanly.** If you fingerprinted with *every* k-gram hash, you'd store way too much data —
most consecutive k-grams overlap heavily and are redundant. Winnowing's trick: slide a
window of `w` consecutive hashes, and from each window, keep only the **minimum** hash value.
As the window slides forward, if the same hash stays the minimum across several windows, you
only store it once (it's a `set`) — so you get a much smaller, but still **guaranteed
representative**, subset of fingerprints.

**Why this specific guarantee matters (the actual theorem behind the paper):** the algorithm
guarantees that **if two documents share any common substring of length ≥ `w + k - 1`**,
at least one identical fingerprint will be selected from both — you can't miss a
sufficiently long shared chunk. That's the mathematical property that makes winnowing safe to
use for detecting copied chunks, not just a heuristic.

**Say this in the interview:** "The winnowing insight is: instead of storing every k-gram
hash, which is way too much redundant data, you slide a window over the hash sequence and
keep only the local minimum from each window. The paper proves this still guarantees you
catch any shared substring longer than `window + k - 1` tokens, while storing a much smaller
fingerprint set — that's the density/coverage tradeoff the whole algorithm is built around."

### Step 5 — Jaccard similarity between fingerprint sets

```python
def compute_jaccard(self, fp1: set, fp2: set) -> float:
    intersection = fp1.intersection(fp2)
    union = fp1.union(fp2)
    return len(intersection) / len(union)
```

Standard set-based Jaccard: how much of the combined fingerprint universe is shared. High
overlap in fingerprints → strong evidence of copied chunks, since fingerprints were derived
from actual (abstracted) code substrings.

---

## 8. `core/combined_scorer.py` — fusing three heuristics into one number

```python
combined_score = (ast_sim * 0.3 + cfg_sim * 0.3 + winnow_sim * 0.4)   # (weights normalized to sum to 1)
```

Weights are configurable (`ast_weight=0.3, cfg_weight=0.3, winnow_weight=0.4` by default,
normalized to sum to 1 regardless of what's passed in). Winnowing gets the highest default
weight — a reasonable choice since it's the most direct "was code actually copied" signal,
while AST/CFG are more "was similar logic used" signals (which can be true even for
independently-written solutions to the same problem — e.g. two students solving the same
assignment "the right way" will have naturally similar ASTs without copying).

**A good question to be ready for: "Why is that a meaningful distinction, and does your
system handle it?"** Honest answer: this is actually a real weakness worth naming — for a
narrow, well-specified programming assignment, two honest students might legitimately
produce similar-looking AST/CFG structures. Winnowing being weighted highest partially
compensates (verbatim/near-verbatim token sequences are much less likely by coincidence than
similar high-level structure), but the system doesn't have a principled way to separate
"same textbook algorithm, independently written" from "copied." A real production system
would need a much larger, more diverse "definitely independent" negative-training set to
calibrate this properly — which circles back to flag #1 at the top of this document.

```python
def _get_status(self, score: float) -> str:
    if score < 0.3: return "CLEAN"
    elif score < 0.6: return "SUSPICIOUS"
    elif score < 0.8: return "LIKELY CHEAT"
    else: return "PLAGIARISM"
```

These thresholds (0.3/0.6/0.8) are hand-picked constants, not learned from data — worth
being upfront that they're a reasonable-looking heuristic, not something calibrated against
a labeled validation set.

---

## 9. `ml/feature_extractor.py` + `ml/classifier.py` — the actual ML pipeline

### Building the dataset

```python
for i in range(1, 6):
    # orig/plag pair i → label 1 (plagiarized)
    feats_plag = self.extract_features(c1, c2)
    feats_plag["is_plagiarized"] = 1
    
    # orig[i] vs orig[i+1] (different, unrelated problems) → label 0 (clean)
    feats_clean = self.extract_features(c1, c3)
    feats_clean["is_plagiarized"] = 0
```

**Exactly as flagged at the top of this doc:** 5 positive pairs, up to 5 negative pairs
(original[i] compared against the *next* pair's original, as a stand-in for "definitely
unrelated code") → **~10 rows total.** This is a toy dataset appropriate for proving the
pipeline works, not for a real accuracy claim.

### The model itself

```python
self.model = RandomForestClassifier(n_estimators=100, random_state=42)
X = df[['ast_sim', 'cfg_sim', 'winnow_sim']]   # exactly 3 features
y = df['is_plagiarized']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
self.model.fit(X_train, y_train)
```

**Why Random Forest specifically, for only 3 features:** be honest that with just 3
continuous input features, a Random Forest is somewhat overkill — an ensemble of 100 decision
trees over a 3-dimensional feature space. A simpler model (logistic regression, or even a
hand-tuned threshold like `combined_scorer.py` already does) would likely perform
comparably given how few features and samples exist. **Good honest answer:** "Random Forest
was a reasonable default choice — it's fast, doesn't need feature scaling, and gives some
robustness to noisy individual features — but given only 3 features and ~10 samples, the
real value of the ML layer here was learning non-linear interaction between the three
signals (e.g. 'high winnow + low CFG' might mean something different than 'low winnow + high
CFG') rather than needing 100 trees of ensemble complexity. With more data, I'd want to
validate whether a simpler model performs just as well before justifying the extra
complexity."

`n_estimators=100, random_state=42` — 100 trees, fixed random seed for reproducibility
(standard practice so results are consistent across reruns, important for a project you're
demonstrating/discussing).

**`predict_proba(X)[0][1]`** — Random Forest doesn't just output a class label, it outputs a
probability by averaging the vote fraction across all 100 trees; `[0][1]` grabs "probability
of class 1 (plagiarized)" for the first (only) row being predicted.

---

## 10. `dashboard/app.py` and `report/generator.py` — the delivery layer

Gradio-based UI: upload two files → pick a language → click Analyze → get both a text summary
and a downloadable HTML report. The report (`report/generator.py`) uses **Jinja2** templating
to render an HTML page showing both code snippets, all four scores (AST/CFG/winnow/combined),
the heuristic status label, the ML probability, and an **AST visualization image** (via
`visualize/ast_visualizer.py`, generated per-report using matplotlib/networkx-style rendering
of the tree).

Worth knowing: the dashboard combines the heuristic score AND the ML probability side by
side — it doesn't just show one number. That's a reasonable design choice: the fixed-weight
heuristic score is interpretable/auditable ("why did this get flagged" → "because winnowing
match was 85%"), while the ML score can theoretically capture interactions the fixed weights
miss. Showing both gives a user more to reason about than either alone.

---

## 11. Full pipeline walkthrough, start to finish, with real function names

1. User uploads `file1.py`, `file2.py` via Gradio → `dashboard/app.py:analyze_code()`
2. → `CombinedScorer.score_pair(code1, code2, lang)`:
   a. `Preprocessor.normalize()` — strip comments/docstrings via AST round-trip
   b. `ASTParser.parse()` + `.extract_node_sequence()` — get node-type sequences for both files
   c. `ASTSimilarityScorer.compute_similarity()` — SequenceMatcher ratio → `ast_sim`
   d. `CFGBuilder.build()` (Python only) + `CFGSimilarityScorer.compute_similarity()` → `cfg_sim`
   e. `Fingerprinter.get_fingerprints()` (tokenize → k-grams → SHA-256 → winnow) for both
      files, then `.compute_jaccard()` → `winnow_sim`
   f. Weighted sum → `combined_score`, mapped to a CLEAN/SUSPICIOUS/LIKELY CHEAT/PLAGIARISM
      label via fixed thresholds
3. → `MLClassifier.predict(code1, code2)`: re-extracts the same 3 features via
   `FeatureExtractor`, feeds them to the trained `RandomForestClassifier`, returns
   `predict_proba` for the plagiarized class
4. → `ReportGenerator.generate()`: renders both the heuristic scores and ML probability into
   an HTML report via Jinja2, plus an AST visualization image
5. User sees a text summary in the Gradio UI and can download the full HTML report

---

## 12. Quick-reference: hardest likely questions and your best answers

**"Why three separate similarity signals instead of one?"**
→ Each is robust to a different type of superficial code modification (renaming, reordering,
local edits) — using all three catches obfuscation strategies that would defeat any single
one alone.

**"How does AST comparison survive variable renaming?"**
→ I only keep node *types* (`FunctionDef`, `BinOp`, `Return`...) from the AST walk, discarding
identifier names and literal values entirely — two functions that differ only in naming
produce identical node-type sequences.

**"Explain winnowing — why not just hash the whole file?"**
→ Whole-file hashing only detects exact-or-near-exact copies of the entire file. Winnowing
uses overlapping k-gram hashes plus a sliding-window minimum selection, which detects
**partial** copying — even a copied chunk within an otherwise-different file gets caught,
because the algorithm guarantees any shared substring longer than `window+k-1` produces at
least one shared fingerprint.

**"Is your CFG similarity actually comparing graph structure?"** (be honest — this is the
weak spot, own it)
→ Not really — the real metric would be graph edit distance, which is NP-hard, so I
approximated with node-label Jaccard plus an edge-count ratio, which is cheap but ignores
actual topology. Graph kernels (Weisfeiler-Lehman) would be the correct next step if I
extended this.

**"Is 100% accuracy meaningful here?"** (own this too)
→ No — the test set was about 2 rows out of a ~10-row synthetic dataset. The value of the
project was proving the feature-engineering pipeline works end-to-end and implementing a
real published algorithm correctly, not the accuracy number.

**"Why Random Forest for 3 features?"**
→ Reasonable default (no scaling needed, robust to noisy features) but honestly somewhat
overkill for a 3-dimensional feature space — I'd want to benchmark against a simpler model
like logistic regression before justifying an ensemble of 100 trees at this scale.

---

## What to do next

The **winnowing section (§7)** is your strongest, most differentiated material — it's a real
published algorithm, correctly implemented, and you can explain both the mechanics and the
*why* (the coverage guarantee). Lead with that if given the choice of what to go deep on.
Have the two honesty flags (dataset size, CFG approximation) ready as **your own** admissions
— saying them before he has to dig them out himself is a much stronger position than being
caught not knowing your own code's limitations.
