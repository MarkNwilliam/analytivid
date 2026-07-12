"""
Scene Test Suite: Tests all 60+ scene types with SIMPLE, MEDIUM, and EXTREME content.
Checks: PDF compilation success, overfull hbox/vbox warnings, content overflow.
"""
import sys, os, json, re, subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / 'videogen'))
from simple_video_generator import generate_latex

TEMP_DIR = Path("/tmp/scene_tests")
TEMP_DIR.mkdir(parents=True, exist_ok=True)

def test_slide(scene_type, content, label="", slide_title="Test Scene"):
    """Test a single scene: generate LaTeX, compile to PDF, check for warnings."""
    try:
        from simple_video_generator import generate_latex
        data = {
            "title": "Scene Test Suite",
            "author": "Test",
            "date": "\\today",
            "title_voiceover": "",
            "slides": [{"title": slide_title, "scene": scene_type, "voiceover": "", "content": content}]
        }
        full_latex = generate_latex(data)
    except Exception as e:
        return {"status": "CRASH", "error": f"generate_latex() threw: {e}", "warnings": []}

    tex_path = TEMP_DIR / f"{scene_type}_{label}.tex"
    pdf_path = TEMP_DIR / f"{scene_type}_{label}.pdf"
    log_path = TEMP_DIR / f"{scene_type}_{label}.log"

    tex_path.write_text(full_latex, encoding='utf-8')

    # Compile
    result = subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-output-directory", str(TEMP_DIR), str(tex_path)],
        capture_output=True, text=True, timeout=30
    )

    # Run twice for references
    subprocess.run(
        ["pdflatex", "-interaction=nonstopmode", "-output-directory", str(TEMP_DIR), str(tex_path)],
        capture_output=True, text=True, timeout=30
    )

    # Check PDF created
    pdf_ok = pdf_path.exists() and pdf_path.stat().st_size > 100

    # Parse log for warnings and errors
    log_text = ""
    if log_path.exists():
        log_text = log_path.read_text(encoding='utf-8', errors='ignore')

    overfull_hboxes = len(re.findall(r'Overfull \\hbox', log_text))
    overfull_vboxes = len(re.findall(r'Overfull \\vbox', log_text))
    latex_errors = len(re.findall(r'^! ', log_text, re.MULTILINE))
    undefined_refs = len(re.findall(r'LaTeX Warning:.*undefined', log_text))

    warnings = []
    if overfull_hboxes > 0:
        warnings.append(f"{overfull_hboxes} overfull hbox(es)")
    if overfull_vboxes > 0:
        warnings.append(f"{overfull_vboxes} overfull vbox(es)")
    if undefined_refs > 0:
        warnings.append(f"{undefined_refs} undefined references")
    if not pdf_ok:
        warnings.append("NO PDF GENERATED")
    if latex_errors > 0:
        warnings.append(f"{latex_errors} LaTeX errors")

    status = "PASS" if pdf_ok and latex_errors == 0 else "FAIL" if not pdf_ok else "WARN"

    return {
        "status": status,
        "pdf_ok": pdf_ok,
        "size": pdf_path.stat().st_size if pdf_ok else 0,
        "warnings": warnings if warnings else [],
        "overfull_hboxes": overfull_hboxes,
        "overfull_vboxes": overfull_vboxes,
        "latex_errors": latex_errors
    }

# ===== TEST DATA =====

SIMPLE = "simple"
MEDIUM = "medium"
EXTREME = "extreme"

test_cases = {
    "intro": {
        SIMPLE: {"subtitle": "Test", "description": "Test"},
        MEDIUM: {"subtitle": "Introduction to Machine Learning and AI", "description": "A comprehensive overview of fundamental concepts in machine learning, deep learning, and artificial intelligence applications in modern industry"},
        EXTREME: {"subtitle": "A" * 100, "description": "B" * 500}
    },
    "bullet": {
        SIMPLE: {"bullets": ["Point 1"]},
        MEDIUM: {"bullets": ["First key point about the topic", "Second important consideration", "Third major finding to remember"]},
        EXTREME: {"bullets": [f"Long bullet point number {i} with lots of text content to test overflow handling and text wrapping in the beamer frame" for i in range(20)]}
    },
    "comparison": {
        SIMPLE: {"headers": ["A", "B"], "rows": [["1", "2"]]},
        MEDIUM: {"headers": ["Feature", "Product A", "Product B", "Product C"], "rows": [["Speed", "Fast", "Medium", "Slow"], ["Cost", "$10", "$20", "$15"], ["Quality", "High", "Medium", "High"]]},
        EXTREME: {"headers": [f"H{i}" for i in range(8)], "rows": [[f"Item {j}: Cell {i} with very long text to test table overflow" for i in range(8)] for j in range(15)]}
    },
    "formula": {
        SIMPLE: {"formula": "E=mc^2", "description": "Test"},
        MEDIUM: {"formula": "\\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}", "description": "The quadratic formula provides solutions to second-degree polynomial equations of the form ax^2 + bx + c = 0"},
        EXTREME: {"formula": "\\sum_{n=1}^{\\infty} \\frac{1}{n^2} = \\frac{\\pi^2}{6} \\times \\int_{-\\infty}^{\\infty} e^{-x^2} dx \\times \\prod_{k=1}^{\\infty} \\frac{2k}{2k-1} \\cdot \\frac{2k}{2k+1}", "description": "D" * 500}
    },
    "flowchart": {
        SIMPLE: {"nodes": [{"id": "n1", "label": "Start"}], "edges": []},
        MEDIUM: {"nodes": [{"id": "n1", "label": "Start"}, {"id": "n2", "label": "Process"}, {"id": "n3", "label": "Decision"}, {"id": "n4", "label": "End"}], "edges": [{"from": "n1", "to": "n2"}, {"from": "n2", "to": "n3"}, {"from": "n3", "to": "n4"}]},
        EXTREME: {"nodes": [{"id": f"n{i}", "label": f"Node {i} with long text"} for i in range(25)], "edges": [{"from": f"n{i}", "to": f"n{i+1}"} for i in range(24)]}
    },
    "content_layout": {
        SIMPLE: {"blocks": [{"type": "paragraph", "text": "Hello"}]},
        MEDIUM: {"blocks": [{"type": "heading", "text": "Section Title"}, {"type": "paragraph", "text": "Detailed explanation of the concept being discussed in this section with enough context"}, {"type": "columns", "items": [{"subtitle": "Left Col", "style": "bullets", "points": ["Item A", "Item B"]}, {"subtitle": "Right Col", "style": "bullets", "points": ["Item C", "Item D"]}]}, {"type": "callout", "text": "Important note here"}]},
        EXTREME: {"blocks": [{"type": "heading", "text": f"Heading {'long '*20}"}, {"type": "paragraph", "text": f"Long paragraph with lots of repetitive text to test overflow handling " * 30}, {"type": "columns", "items": [{"subtitle": f"Col {i}", "style": "bullets", "points": [f"Point {j}" for j in range(10)]} for i in range(4)]}, {"type": "callout", "text": "C" * 500}]}
    },
    "code_explainer": {
        SIMPLE: {"language": "python", "code": "x=1", "explanation": "Test"},
        MEDIUM: {"language": "python", "code": "def fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)", "explanation": "Recursive Fibonacci implementation with base cases and recursive calls"},
        EXTREME: {"language": "python", "code": "\n".join([f"def func_{i}(): pass  # {'very '*20}long comment" for i in range(30)]), "explanation": "E" * 500}
    },
    "hierarchy_tree": {
        SIMPLE: {"name": "Root", "children": []},
        MEDIUM: {"name": "CEO", "children": [{"name": "CTO", "children": [{"name": "Engineering", "children": []}, {"name": "Infra", "children": []}]}, {"name": "CFO", "children": []}, {"name": "COO", "children": [{"name": "Sales", "children": []}]}]},
        EXTREME: {"name": "Root", "children": [{"name": f"Level 1 - Node {i} with extra text for overflow testing", "children": [{"name": f"Level 2 - Subnode {j}"} for j in range(5)]} for i in range(10)]}
    },
    "fishbone": {
        SIMPLE: {"effect": "Problem"},
        MEDIUM: {"effect": "System Performance Degradation", "categories": [{"name": "People", "causes": ["Inexperienced staff", "Poor training"]}, {"name": "Process", "causes": ["No automation", "Manual steps"]}, {"name": "Technology", "causes": ["Legacy systems", "No monitoring"]}]},
        EXTREME: {"effect": "C" * 100, "categories": [{"name": f"Category {i} with long name text for overflow testing", "causes": [f"Cause {j} with lots of descriptive text about what went wrong in this area" for j in range(8)]} for i in range(8)]}
    },
    "layered_stack": {
        SIMPLE: {"layers": [{"title": "Layer 1"}]},
        MEDIUM: {"layers": [{"title": "Application", "desc": "User interface and business logic", "badge": "L7"}, {"title": "Presentation", "desc": "API gateway and load balancers", "badge": "L6"}, {"title": "Session", "desc": "State management and caching", "badge": "L5"}]},
        EXTREME: {"layers": [{"title": f"Layer {i} with very long text for testing overflow", "desc": f"Description with {'lots '*20}of text to see if this wraps properly", "badge": f"L{i}"} for i in range(12)]}
    },
    "state_machine": {
        SIMPLE: {"states": [{"id": "s1", "label": "IDLE"}], "transitions": []},
        MEDIUM: {"states": [{"id": "s1", "label": "IDLE", "type": "initial"}, {"id": "s2", "label": "RUNNING"}, {"id": "s3", "label": "ERROR", "type": "final"}], "transitions": [{"from": "s1", "to": "s2", "label": "start"}, {"from": "s2", "to": "s3", "label": "fail"}]},
        EXTREME: {"states": [{"id": f"s{i}", "label": f"State {i} with long name text"} for i in range(15)], "transitions": [{"from": f"s{i}", "to": f"s{i+1}", "label": f"transition_{i}"} for i in range(14)]}
    },
    "timeline_horizontal": {
        SIMPLE: {"events": [{"date": "2024", "label": "Now"}]},
        MEDIUM: {"events": [{"date": "Q1 2024", "label": "Planning", "desc": "Initial planning phase with stakeholders"}, {"date": "Q2 2024", "label": "Development", "desc": "Active development sprint cycle"}, {"date": "Q3 2024", "label": "Testing", "desc": "QA and user acceptance testing"}]},
        EXTREME: {"events": [{"date": f"Event {i}", "label": f"Label with {'extra '*10}text", "desc": f"Description with {'much '*20}long text content"} for i in range(15)]}
    },
    "sequence_timeline": {
        SIMPLE: {"participants": ["A", "B"], "events": [{"from": "A", "to": "B", "label": "Msg"}]},
        MEDIUM: {"participants": ["User", "Server", "Database"], "events": [{"from": "User", "to": "Server", "label": "POST /login"}, {"from": "Server", "to": "Database", "label": "SELECT user"}, {"from": "Database", "to": "Server", "label": "user data", "type": "return"}, {"from": "Server", "to": "User", "label": "200 OK", "type": "return"}]},
        EXTREME: {"participants": [f"Service_{i}" for i in range(8)], "events": [{"from": "Service_0", "to": f"Service_{i}", "label": f"Request {i} with lots of extra text for overflow checking"} for i in range(1, 20)]}
    },
    "growth_curve": {
        SIMPLE: {"curve_type": "growth"},
        MEDIUM: {"curve_type": "growth", "x_label": "Time (months)", "y_label": "Revenue ($)", "annotations": [{"label": "Launch", "description": "Product launch"}, {"label": "Growth", "description": "Rapid adoption phase", "x_pct": 50}]},
        EXTREME: {"curve_type": "s_curve", "annotations": [{"label": f"Point {i} with long text description for testing overflow conditions in annotations", "description": f"Extended description with {'lots '*15}of text content"} for i in range(10)]}
    },
    "bar_chart_horizontal": {
        SIMPLE: {"title": "Chart", "categories": ["A"], "series": [{"name": "S", "values": [10]}]},
        MEDIUM: {"title": "Quarterly Revenue by Region", "categories": ["North", "South", "East", "West"], "series": [{"name": "Q1", "values": [45000, 32000, 67000, 54000]}, {"name": "Q2", "values": [48000, 35000, 71000, 56000]}]},
        EXTREME: {"title": "Chart with very long title that might overflow and cause issues with the layout " * 3, "categories": [f"Category {i} with long name" for i in range(15)], "series": [{"name": f"Series {j} with long label name", "values": [i * 1000 + j for i in range(15)]} for j in range(5)]}
    },
    "matrix_graph": {
        SIMPLE: {"title": "Grid", "matrix": [["A", "B"], ["C", "D"]]},
        MEDIUM: {"title": "SWOT Analysis", "matrix": [["Strengths: Strong brand, Good team", "Weaknesses: High costs, Slow processes"], ["Opportunities: New markets, AI trend", "Threats: Competition, Regulation"]]},
        EXTREME: {"title": "M" * 100, "matrix": [[f"Cell with very long text content that should wrap properly " * 5 for _ in range(4)] for _ in range(4)]}
    },
    "venn_diagram": {
        SIMPLE: {"sets": []},
        MEDIUM: {"sets": [{"name": "Engineering", "items": ["Python", "Java"]}, {"name": "Data Science", "items": ["Python", "R"]}]},
        EXTREME: {"sets": [{"name": f"Set {i} with {'very '*10}long name for overflow testing", "items": [f"Item {j} with extra descriptive text" for j in range(8)]} for i in range(5)]}
    },
    "process_flow": {
        SIMPLE: {"title": "Process", "steps": ["Step 1"]},
        MEDIUM: {"title": "Software Development Lifecycle", "steps": ["Requirements", "Design", "Development", "Testing", "Deployment", "Maintenance"]},
        EXTREME: {"title": "P" * 150, "steps": [f"Step {i}: {'very '*15}long step description that might cause overflow in the process flow diagram layout" for i in range(12)]}
    },
    "circular_smart": {
        SIMPLE: {"steps": ["Step 1"]},
        MEDIUM: {"steps": ["Plan", "Develop", "Test", "Deploy", "Monitor"]},
        EXTREME: {"steps": [f"Step {i} with lots of extra text" for i in range(12)]}
    },
    "horizontal_flow": {
        SIMPLE: {"steps": ["Step 1"]},
        MEDIUM: {"steps": ["Requirement Analysis", "System Design", "Implementation", "Integration Testing", "Deployment"]},
        EXTREME: {"steps": [f"Step {i}: {'text '*20}overflow" for i in range(10)]}
    },
    "constellation": {
        SIMPLE: {"center": "Hub"},
        MEDIUM: {"center": "Main Platform", "satellites": ["Auth Service", "Payment Gateway", "Notification", "Analytics", "Search"]},
        EXTREME: {"center": "C" * 80, "satellites": [f"Satellite {i} with {'long '*10}name" for i in range(12)]}
    },
    "triangular_triad": {
        SIMPLE: {"items": [{"name": "A"}]},
        MEDIUM: {"items": [{"name": "People", "desc": "Talent and culture"}, {"name": "Process", "desc": "Efficient workflows"}, {"name": "Technology", "desc": "Modern tools"}]},
        EXTREME: {"items": [{"name": f"Item {i} with {'extra '*10}text for overflow", "desc": f"Description with {'lots '*15}of overflow text content"} for i in range(8)]}
    },
    "intercept_flow": {
        SIMPLE: {},
        MEDIUM: {"l_top": "Client App", "l_bot": "Client Cache", "r_top": "API Server", "r_bot": "Database", "label_intercept": "intercept request"},
        EXTREME: {"l_top": "L" * 80, "l_bot": "L" * 80, "r_top": "R" * 80, "r_bot": "R" * 80, "label_intercept": "I" * 80, "label_top": "T" * 80, "label_bot": "B" * 80}
    },
    "concept_formula": {
        SIMPLE: {"formula": "A=B", "parts": [{"symbol": "A", "meaning": "Alpha"}]},
        MEDIUM: {"formula": "Success = Preparation + Opportunity + Execution", "parts": [{"symbol": "Preparation", "meaning": "Skills and knowledge"}, {"symbol": "Opportunity", "meaning": "Right timing and place"}, {"symbol": "Execution", "meaning": "Action and delivery"}]},
        EXTREME: {"formula": "F" * 50 + "=" + "V" * 50, "parts": [{"symbol": f"S{i}" * 20, "meaning": f"Long meaning text " * 20} for i in range(10)]}
    },
    "range_chart": {
        SIMPLE: {"ranges": [{"category": "OK", "range": "200"}]},
        MEDIUM: {"ranges": [{"category": "Success", "range": "200-299", "description": "Request succeeded"}, {"category": "Redirect", "range": "300-399", "description": "Resource moved"}, {"category": "Error", "range": "400-599", "description": "Request failed"}]},
        EXTREME: {"title_label": "T" * 100, "ranges": [{"category": f"Category {i} with {'very '*10}long name", "range": f"{i*100}-{i*100+99} with extra text", "description": f"Description with {'lots '*15}of overflow text"} for i in range(12)]}
    },
    "scenario_tree": {
        SIMPLE: {"root_node": "Start"},
        MEDIUM: {"root_node": "Investment Decision", "scenarios": [{"scenario_title": "High Risk", "outcomes": ["Big Win", "Total Loss"]}, {"scenario_title": "Low Risk", "outcomes": ["Small Gain", "Small Loss"]}]},
        EXTREME: {"root_node": "S" * 100, "scenarios": [{"scenario_title": f"Scenario {i} with {'lots '*10}of text", "outcomes": [f"Outcome {j} with text overflow testing" for j in range(5)], "branch_label": f"Branch {'label '*10}"} for i in range(8)]}
    },
    "network_diagram": {
        SIMPLE: {"nodes": [{"id": "n1", "label": "PC"}]},
        MEDIUM: {"nodes": [{"id": "fw", "label": "Firewall"}, {"id": "lb", "label": "Load Balancer"}, {"id": "app", "label": "App Server"}, {"id": "db", "label": "Database"}], "connections": [{"from": "fw", "to": "lb"}, {"from": "lb", "to": "app"}, {"from": "app", "to": "db"}]},
        EXTREME: {"nodes": [{"id": f"n{i}", "label": f"Node {i} with {'lots '*10}of extra text for overflow"} for i in range(20)], "connections": [{"from": f"n{i}", "to": f"n{i+1}"} for i in range(19)]}
    },
    "decision_tree": {
        SIMPLE: {"nodes": [{"id": "d1", "label": "?"}], "edges": []},
        MEDIUM: {"nodes": [{"id": "d1", "label": "Should we proceed?"}, {"id": "d2", "label": "Proceed"}, {"id": "d3", "label": "Stop"}], "edges": [{"from": "d1", "to": "d2", "label": "Yes"}, {"from": "d1", "to": "d3", "label": "No"}]},
        EXTREME: {"nodes": [{"id": f"n{i}", "label": f"Node with {'very '*15}long text"} for i in range(20)], "edges": [{"from": f"n{i}", "to": f"n{i+1}", "label": f"edge_{i}"} for i in range(19)]}
    },
    "image_under_text": {
        SIMPLE: {"text": "Caption"},
        MEDIUM: {"text": "This diagram illustrates the relationship between key components in the system architecture"},
        EXTREME: {"text": "T" * 500}
    },
    "image_bullets": {
        SIMPLE: {"bullets": ["Point"]},
        MEDIUM: {"bullets": ["First key finding from the research analysis", "Second important data point to consider", "Third major conclusion drawn from results"]},
        EXTREME: {"bullets": [f"Very long bullet point number {i} with lots and lots of extra text that might cause overflow in the columns layout " for i in range(15)]}
    },
    "dual_image_rows": {
        SIMPLE: {},
        MEDIUM: {"text1": "Ancient architecture built for durability", "text2": "Modern design with sustainable technology"},
        EXTREME: {"text1": "T1" * 300, "text2": "T2" * 300, "caption1": "C1" * 100, "caption2": "C2" * 100}
    },
    "dual_image_cols": {
        SIMPLE: {},
        MEDIUM: {},
        EXTREME: {}
    },
    "labeled_diagram": {
        SIMPLE: {"labels": [{"text": "A", "x": 0.5, "y": 0.5}]},
        MEDIUM: {"labels": [{"text": "Component A", "x": 0.3, "y": 0.7}, {"text": "Component B", "x": 0.7, "y": 0.3}, {"text": "Main Center", "x": 0.5, "y": 0.5}]},
        EXTREME: {"labels": [{"text": f"Label {i} with {'lots '*10}of extra long text", "x": 0.1 * (i % 9), "y": 0.1 * (i % 9)} for i in range(30)]}
    },
    "process_gallery": {
        SIMPLE: {},
        MEDIUM: {"caption1": "Research phase", "caption2": "Development", "caption3": "Testing", "caption4": "Launch"},
        EXTREME: {"caption1": "C1" * 100, "caption2": "C2" * 100, "caption3": "C3" * 100, "caption4": "C4" * 100}
    },
    "code_annotation": {
        SIMPLE: {"language": "py", "code": "x=1", "annotations": []},
        MEDIUM: {"language": "python", "code": "def hello(name):\n    print(f'Hello {name}')\n    return True", "annotations": [{"line": 1, "text": "Function definition"}, {"line": 2, "text": "Print greeting"}, {"line": 3, "text": "Return success"}]},
        EXTREME: {"language": "python", "code": "\n".join([f"line_{i} = 'text with {'lots '*10}of content for testing overflow'" for i in range(30)]), "annotations": [{"line": i, "text": f"Annotation {i} with {'extra '*10}long text"} for i in range(30)]}
    },
    "chemistry_explainer": {
        SIMPLE: {"formula": "H2O"},
        MEDIUM: {"formula": "H2SO4", "equation": "2H2 + O2 -> 2H2O", "description": "Sulfuric acid is a strong mineral acid with many industrial applications", "properties": [{"key": "Molar Mass", "value": "98.08 g/mol"}, {"key": "Density", "value": "1.84 g/mL"}]},
        EXTREME: {"formula": "C" * 50, "equation": "E" * 200, "description": "D" * 500, "properties": [{"key": f"Key {i} with {'lots '*10}text", "value": f"Value {i} with {'extra '*10}text"} for i in range(15)]}
    },
    "math_problem": {
        SIMPLE: {"question": "Solve x+2=5", "steps": [{"expression": "x=3"}]},
        MEDIUM: {"question": "Find the derivative of f(x) = x^3 + 2x^2 - 5x + 7", "steps": [{"expression": "f'(x) = 3x^2 + 4x - 5", "explanation": "Apply power rule to each term"}, {"expression": "f''(x) = 6x + 4", "explanation": "Differentiate again for second derivative"}]},
        EXTREME: {"question": "Q" * 300, "steps": [{"expression": f"Step_{i} = {'long '*20}expression with {'lots '*10}of text", "explanation": f"Explanation text with {'lots '*15}of words to test overflow handling in the step display"} for i in range(15)]}
    },
    "formula_breakdown": {
        SIMPLE: {"formula": "E=mc^2", "parts": [{"symbol": "E", "name": "Energy"}]},
        MEDIUM: {"formula": "F = G * (m1 * m2) / r^2", "parts": [{"symbol": "F", "name": "Force", "description": "Gravitational force between masses"}, {"symbol": "G", "name": "Gravitational constant", "description": "Universal constant 6.674e-11"}, {"symbol": "m1,m2", "name": "Masses", "description": "Two interacting masses"}, {"symbol": "r", "name": "Distance", "description": "Separation between centers"}]},
        EXTREME: {"formula": "F" * 80 + "=" + "V" * 80, "parts": [{"symbol": f"S{i}" * 15, "name": f"Name {i} with {'lots '*10}of text", "description": f"Description with {'overflow '*15}testing text"} for i in range(12)]}
    },
    "selection_flowchart": {
        SIMPLE: {"title": "Choose", "decision": "Yes?"},
        MEDIUM: {"title": "Deployment Decision", "decision": "Is testing complete?", "branches": [{"label": "Yes", "action": "Deploy to production"}, {"label": "No", "action": "Fix bugs and retest"}]},
        EXTREME: {"title": "T" * 100, "decision": "D" * 100, "branches": [{"label": f"Branch {i} with {'lots '*10}of text", "action": f"Action {i} with {'extra '*12}overflow text"} for i in range(6)]}
    },
    "financial_markets": {
        SIMPLE: {},
        MEDIUM: {"lender": "Commercial Banks", "borrower": "Corporations", "market": "Capital Market"},
        EXTREME: {"lender": "L" * 80, "borrower": "B" * 80, "market": "M" * 80, "intermediaries": "I" * 80}
    },
    "circular": {
        SIMPLE: {"sectors": [{"label": "A", "pct": 100}]},
        MEDIUM: {"title": "Development Cycle", "sectors": [{"label": "Plan", "pct": 25}, {"label": "Build", "pct": 25}, {"label": "Test", "pct": 25}, {"label": "Deploy", "pct": 25}]},
        EXTREME: {"title": "T" * 100, "sectors": [{"label": f"Phase {i} with {'extra '*10}text in label", "pct": 10} for i in range(12)]}
    },
    "mindmap_2level": {
        SIMPLE: {"root": "Topic", "branches": [{"name": "B1", "subs": []}]},
        MEDIUM: {"root": "Machine Learning", "branches": [{"name": "Supervised", "subs": ["Regression", "Classification"]}, {"name": "Unsupervised", "subs": ["Clustering", "Reduction"]}, {"name": "Reinforcement", "subs": ["Q-Learning", "Policy"]}]},
        EXTREME: {"root": "R" * 50, "branches": [{"name": f"Branch {i} with {'extra '*8}long text", "subs": [f"Sub {j} with {'overflow '*6}text" for j in range(6)]} for i in range(10)]}
    },
    "full_mindmap": {
        SIMPLE: {"root": "Topic", "children": []},
        MEDIUM: {"root": "Project Plan", "children": [{"name": "Phase 1", "children": [{"name": "Research"}]}, {"name": "Phase 2", "children": [{"name": "Development"}, {"name": "Testing"}]}, {"name": "Phase 3", "children": [{"name": "Launch"}]}]},
        EXTREME: {"root": "R" * 50, "children": [{"name": f"Child {i} with {'lots '*8}of extra text", "children": [{"name": f"Grandchild {j} with {'overflow '*6}testing"} for j in range(5)]} for i in range(8)]}
    },
    "porter_model": {
        SIMPLE: {"forces": []},
        MEDIUM: {"forces": [{"name": "Rivalry", "level": "High", "description": "Many competitors"}, {"name": "Substitutes", "level": "Medium"}, {"name": "Suppliers", "level": "Low"}, {"name": "Buyers", "level": "High"}, {"name": "Entrants", "level": "Medium"}]},
        EXTREME: {"forces": [{"name": f"Force {i} with {'very '*10}long name", "level": f"Level description with {'lots '*12}of text"} for i in range(8)]}
    },
    "supply_chain_marketing": {
        SIMPLE: {},
        MEDIUM: {"root": {"text": "Manufacturer", "children": [{"text": "Retailer A", "id": "r1"}, {"text": "Retailer B", "id": "r2"}]}},
        EXTREME: {"root": {"text": "M" * 80, "children": [{"text": f"Retailer {i} with {'lots '*8}text", "id": f"r{i}", "label": f"Label with {'overflow '*6}text"} for i in range(6)]}}
    },
    "abstraction_levels": {
        SIMPLE: {"box1": {"title": "High", "items": ["A"]}, "box2": {"title": "Mid", "items": ["B"]}, "box3": {"title": "Low", "items": ["C"]}},
        MEDIUM: {"gradient_top": "Strategic Vision", "gradient_bottom": "Technical Details", "box1": {"title": "Business Strategy", "items": ["Goals", "KPIs", "Roadmap"]}, "box2": {"title": "Architecture", "items": ["Services", "Data Flow", "Security"]}, "box3": {"title": "Implementation", "items": ["Code", "Tests", "Infrastructure"]}},
        EXTREME: {"gradient_top": "G" * 50, "gradient_bottom": "G" * 50, "box1": {"title": f"Box 1 with {'lots '*10}text", "items": [f"Item {j} with {'extra '*12}overflow text" for j in range(8)]}, "box2": {"title": "B2" * 30, "items": [f"Item {j}" for j in range(8)]}, "box3": {"title": "B3" * 30, "items": [f"Item {j}" for j in range(8)]}}
    },
    "pera_diagram": {
        SIMPLE: {},
        MEDIUM: {},
        EXTREME: {}
    },
    "system_combination": {
        SIMPLE: {},
        MEDIUM: {},
        EXTREME: {}
    },
    "directory_structure": {
        SIMPLE: {"root": {"name": "/", "children": []}},
        MEDIUM: {"root": {"name": "project", "children": [{"name": "src", "children": [{"name": "main.py"}, {"name": "utils.py"}]}, {"name": "tests"}, {"name": "docs", "children": [{"name": "README.md"}]}]}},
        EXTREME: {"root": {"name": "R" * 50, "children": [{"name": f"Directory {i} with {'lots '*8}long name", "children": [{"name": f"File {j}.py with {'extended '*6}name testing"} for j in range(8)], "style": "selected" if i % 2 == 0 else "optional"} for i in range(10)]}}
    },
    "tikz_flowchart": {
        SIMPLE: {"nodes": [{"id": "n1", "label": "Start"}], "edges": []},
        MEDIUM: {"nodes": [{"id": "n1", "label": "Start"}, {"id": "n2", "label": "Check"}, {"id": "n3", "label": "Process"}, {"id": "n4", "label": "End"}], "edges": [{"from": "n1", "to": "n2"}, {"from": "n2", "to": "n3"}, {"from": "n3", "to": "n4"}]},
        EXTREME: {"nodes": [{"id": f"n{i}", "label": f"Node {i} with long text for testing overflow"} for i in range(20)], "edges": [{"from": f"n{i}", "to": f"n{i+1}", "label": f"edge_{i}"} for i in range(19)]}
    },
    "data_chart": {
        SIMPLE: {"chart_title": "Chart"},
        MEDIUM: {"chart_title": "Q3 Revenue Analysis by Region and Product Category", "insights": ["North America leads with $843K in revenue", "Asia Pacific shows 28% growth YoY", "AI Suite is the top-performing product line"]},
        EXTREME: {"chart_title": "C" * 150, "insights": [f"Insight {i} with {'lots '*15}of text content for overflow testing in the insights section" for i in range(15)]}
    },
    "doa_diagram": {
        SIMPLE: {},
        MEDIUM: {},
        EXTREME: {}
    },
    "consort_flowchart": {
        SIMPLE: {"nodes": [{"id": "n1", "label": "Start"}], "edges": []},
        MEDIUM: {"nodes": [{"id": "n1", "label": "Assessed"}, {"id": "n2", "label": "Randomized"}, {"id": "n3", "label": "Follow-up"}], "edges": [{"from": "n1", "to": "n2"}, {"from": "n2", "to": "n3"}]},
        EXTREME: {"nodes": [{"id": f"n{i}", "label": f"Stage {i} with extra text"} for i in range(15)], "edges": [{"from": f"n{i}", "to": f"n{i+1}", "label": f"Step {i}"} for i in range(14)]}
    },
    "data_flow": {
        SIMPLE: {"processes": [{"id": "p1", "label": "Proc"}]},
        MEDIUM: {"title": "User Registration Flow", "external_entities": [{"id": "user", "label": "User"}], "processes": [{"id": "register", "label": "Register"}, {"id": "validate", "label": "Validate"}, {"id": "save", "label": "Save"}], "data_stores": [{"id": "db", "label": "Database"}], "flows": [{"from": "user", "to": "register", "label": "submit form"}, {"from": "register", "to": "validate", "label": "check"}, {"from": "validate", "to": "save", "label": "store"}, {"from": "save", "to": "db", "label": "insert"}]},
        EXTREME: {"title": "T" * 50, "external_entities": [{"id": f"e{i}", "label": f"External {i} with long text"} for i in range(6)], "processes": [{"id": f"p{i}", "label": f"Process {i} with extra text"} for i in range(8)], "data_stores": [{"id": f"d{i}", "label": f"Store {i} with long name"} for i in range(4)], "flows": [{"from": f"e{i%6}", "to": f"p{i%8}", "label": f"Flow {i} with {'lots '*8}of text"} for i in range(15)]}
    },
    "dfd_diagram": {
        SIMPLE: {"processes": [{"name": "P1"}]},
        MEDIUM: {"title": "Order Processing System", "external_entities": [{"name": "Customer"}, {"name": "Supplier"}], "processes": [{"name": "Place Order"}, {"name": "Process Payment"}], "data_stores": [{"name": "Orders DB"}, {"name": "Inventory"}]},
        EXTREME: {"title": "T" * 50, "external_entities": [{"name": f"Entity {i} with {'long '*8}text"} for i in range(6)], "processes": [{"name": f"Process {i} with {'extra '*6}text"} for i in range(8)], "data_stores": [{"name": f"Store {i} with {'overflow '*6}content"} for i in range(5)]}
    },
    "navigation_diagram": {
        SIMPLE: {"central_block": {"text": "Nav"}},
        MEDIUM: {"central_block": {"text": "Navigation Computer"}, "input_blocks": [{"text": "GPS", "label": "satellite"}, {"text": "IMU", "label": "inertial"}], "output_arrows": [{"text": "Position", "label": "lat/lon"}]},
        EXTREME: {"central_block": {"text": "C" * 80, "width": "20em", "height": "20em"}, "input_blocks": [{"text": f"Input {i} with {'lots '*8}long text", "label": f"Label {i} with text overflow"} for i in range(8)], "output_arrows": [{"text": f"Output {i} with {'extra '*6}text", "label": f"Out label {i} long"} for i in range(6)]}
    },
}

# Run tests
results = {}
total = 0
pass_count = 0
fail_count = 0
warn_count = 0

print(f"{'='*100}")
print(f"SCENE TEST SUITE: Testing {len(test_cases)} scene types x 3 levels (simple/medium/extreme)")
print(f"{'='*100}")

for scene_type in sorted(test_cases.keys()):
    for level_name, content in test_cases[scene_type].items():
        total += 1
        label = f"{scene_type}_{level_name}"
        result = test_slide(scene_type, content, label=level_name, slide_title=f"{scene_type} ({level_name})")
        results[label] = result

        icon = {"PASS": "PASS", "FAIL": "FAIL", "WARN": "WARN", "CRASH": "CRSH"}.get(result.get("status", "FAIL"), "????")
        warnings_str = "; ".join(result.get("warnings", []))
        size = result.get("size", 0)

        print(f"  [{icon}] {scene_type:35s} {level_name:8s} | {size:>8}B | {warnings_str}")

        if result["status"] == "PASS":
            pass_count += 1
        elif result["status"] == "FAIL" or result["status"] == "CRASH":
            fail_count += 1
        else:
            warn_count += 1

# Summary
print(f"\n{'='*100}")
print(f"SUMMARY: {total} tests | PASS: {pass_count} | WARN: {warn_count} | FAIL: {fail_count}")
print(f"{'='*100}")

if fail_count > 0:
    print("\nFAILURES:")
    for label, r in sorted(results.items()):
        if r["status"] in ("FAIL", "CRASH"):
            print(f"  [{r['status']}] {label}: {r.get('error', r['warnings'])}")

if warn_count > 0:
    print("\nWARNINGS (overfull boxes):")
    for label, r in sorted(results.items()):
        if r["overfull_hboxes"] > 0 or r["overfull_vboxes"] > 0:
            print(f"  [WARN] {label}: {r['overfull_hboxes']}h + {r['overfull_vboxes']}v overfull boxes")
