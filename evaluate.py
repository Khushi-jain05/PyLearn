"""
Held-out evaluation.

Reads tests/test_cases.txt (written and labelled by hand, never used to
build the agent), runs the agent on every case, and reports:
  - overall accuracy and accuracy per level
  - how well "I'm not sure" is used
  - every case it got wrong, with what it predicted

Run:  python evaluate.py           -> score + failures
      python evaluate.py --check   -> only check my cases (real output, no agent answers)
      python evaluate.py tests/ai_drafted_cases.txt   -> run another case file
Writes the same report to tests/results.md
"""

from collections import Counter, defaultdict
from pathlib import Path

from agent.agent import analyze_answer, predict_label
from agent.output_checker import check_output
from agent.rule_matcher import ALL_LABELS

CASES_FILE = Path("tests/test_cases.txt")
REPORT_FILE = Path("tests/results.md")
VALID_LABELS = set(ALL_LABELS) | {"unsure"}


def parse_cases(text):
    """Parse the plain-text format described at the top of test_cases.txt."""
    cases, current, section = [], None, None
    for line in text.splitlines():
        if line.startswith("### "):
            parts = [p.strip() for p in line[4:].split("|")]
            if len(parts) != 3:
                raise ValueError(f"Bad header (need '### id | level | label'): {line}")
            current = {"id": parts[0], "level": parts[1].lower(), "true_label": parts[2],
                       "code": [], "student_answer": [], "note": ""}
            cases.append(current)
            section = None
        elif current is None:
            continue  # instructions at the top of the file
        elif line.strip() == "code:":
            section = "code"
        elif line.strip() == "answer:":
            section = "student_answer"
        elif line.startswith("note:"):
            current["note"] = line[5:].strip()
            section = None
        elif section:
            current[section].append(line)
    for c in cases:
        c["code"] = "\n".join(c["code"]).strip("\n")
        c["student_answer"] = "\n".join(c["student_answer"]).strip()
    return cases


def leaked_from_build_material(cases):
    """Warn if a test case reuses a program I used while building the agent."""
    from agent.samples import STARTERS
    from dev.catalogue_examples import EXAMPLES

    def key(code):
        return "".join(code.split())

    build = {key(code) for _, code, _ in EXAMPLES} | {key(c) for c in STARTERS.values()}
    return [c["id"] for c in cases if key(c["code"]) in build]


def load_cases(path=None):
    cases = parse_cases(Path(path or CASES_FILE).read_text())
    problems = []
    seen = set()
    for c in cases:
        if c["id"] in seen:
            problems.append(f"{c['id']}: duplicate id")
        seen.add(c["id"])
        if c["true_label"] not in VALID_LABELS:
            problems.append(f"{c['id']}: unknown label {c['true_label']!r}")
        if c["level"] not in ("easy", "medium", "hard"):
            problems.append(f"{c['id']}: level must be easy/medium/hard")
        if not c["code"]:
            problems.append(f"{c['id']}: no code")
        else:
            real = check_output(c["code"], c["student_answer"])
            if real["status"] == "correct":
                problems.append(f"{c['id']}: the student answer is actually CORRECT")
            elif real["status"] in ("invalid", "unsupported"):
                problems.append(f"{c['id']}: agent can't run this code ({real['message']})")
    for case_id in leaked_from_build_material(cases):
        problems.append(f"{case_id}: same code as a build example; please write a new program")
    return cases, problems


def pct(n, d):
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "n/a"


def check_only(cases, problems):
    """Show each case with the REAL output only, so labels are decided
    without seeing what the agent says."""
    for c in cases:
        real = check_output(c["code"], c["student_answer"])
        print(f"--- {c['id']} | {c['level']} | my label: {c['true_label']}")
        print(c["code"])
        print("  student wrote:", c["student_answer"].replace("\n", " | ") or "(blank)")
        if "expected_output" in real:
            print("  real output:  ", real["expected_output"].replace("\n", " | ") or "(nothing)")
        print()
    counts = Counter(c["level"] for c in cases)
    labels = Counter(c["true_label"] for c in cases)
    print(f"{len(cases)} cases (easy {counts['easy']}, medium {counts['medium']}, "
          f"hard {counts['hard']}); unsure: {labels['unsure']}")
    print("Labels used:", ", ".join(f"{k}×{v}" for k, v in sorted(labels.items())))
    print("Problems:", "none ✅" if not problems else "")
    for p in problems:
        print("  -", p)


def main():
    import sys
    files = [a for a in sys.argv[1:] if not a.startswith("--")]
    cases_file = Path(files[0]) if files else CASES_FILE
    report_file = (REPORT_FILE if cases_file == CASES_FILE
                   else REPORT_FILE.with_name(f"results_{cases_file.stem}.md"))
    cases, problems = load_cases(cases_file)
    if "--check" in sys.argv:
        check_only(cases, problems)
        return
    if problems:
        print("Fix these first:")
        for p in problems:
            print("  -", p)
        print()
    if not cases:
        print("No test cases yet: add them to tests/test_cases.txt")
        return
    counts = Counter(c["level"] for c in cases)
    print(f"Loaded {len(cases)} cases (easy {counts['easy']}, "
          f"medium {counts['medium']}, hard {counts['hard']})\n")

    rows, wrong = [], []
    by_level = defaultdict(lambda: [0, 0])
    confusion = Counter()

    for case in cases:
        predicted = predict_label(case["code"], case["student_answer"])
        correct = predicted == case["true_label"]
        by_level[case.get("level") or "?"][0] += correct
        by_level[case.get("level") or "?"][1] += 1
        confusion[(case["true_label"], predicted)] += 1
        rows.append((case, predicted, correct))
        if not correct:
            wrong.append((case, predicted))

    total_right = sum(r[2] for r in rows)

    # "I'm not sure" quality
    said_unsure = [r for r in rows if r[1] == "unsure"]
    should_unsure = [r for r in rows if r[0]["true_label"] == "unsure"]
    unsure_right = [r for r in said_unsure if r[0]["true_label"] == "unsure"]
    # Confident AND wrong is the worst outcome for a tutor.
    confident_wrong = [r for r in rows
                       if r[1] not in ("unsure", "correct", "unsupported") and not r[2]]

    lines = ["# Evaluation results", ""]
    lines.append(f"**Overall accuracy: {pct(total_right, len(rows))}**")
    lines.append("")
    lines.append("| Level | Correct |")
    lines.append("|---|---|")
    for level in sorted(by_level):
        right, n = by_level[level]
        lines.append(f"| {level} | {pct(right, n)} |")
    lines.append("")
    lines.append("## \"I'm not sure\"")
    lines.append(f"- Cases that should be unsure: {len(should_unsure)}; "
                 f"agent said unsure on {pct(len(unsure_right), len(should_unsure))} of them")
    lines.append(f"- Times the agent said unsure: {len(said_unsure)}; "
                 f"correct to do so: {pct(len(unsure_right), len(said_unsure))}")
    lines.append(f"- Confident but wrong diagnoses: **{len(confident_wrong)}**")
    lines.append("")
    lines.append("## All cases")
    lines.append("| ID | Level | True | Predicted | OK |")
    lines.append("|---|---|---|---|---|")
    for case, predicted, correct in rows:
        lines.append(f"| {case['id']} | {case.get('level', '')} | {case['true_label']} "
                     f"| {predicted} | {'✅' if correct else '❌'} |")
    lines.append("")
    lines.append("## Cases it got wrong")
    if not wrong:
        lines.append("None.")
    for case, predicted in wrong:
        result = analyze_answer(case["code"], case["student_answer"])
        expected = (result["output_check"].get("expected_output")
                    or result["output_check"].get("message", ""))
        lines.append(f"### {case['id']} (true: {case['true_label']}, predicted: {predicted})")
        lines.append("```python\n" + case["code"] + "\n```")
        lines.append(f"- Student answer: `{case['student_answer']!r}`")
        lines.append(f"- Real output: `{expected!r}`")
        if case.get("note"):
            lines.append(f"- My note: {case['note']}")
        lines.append("- Why it failed: _TODO (write this yourself)_")
        lines.append("")

    report = "\n".join(lines)
    # Keep any "Why it failed" explanations already written in the old report,
    # and the intro section above "**Overall accuracy".
    if report_file.exists():
        old_report = report_file.read_text()
        import re as _re
        written = dict(_re.findall(r"### (\S+) \(.*?\n(?:.*\n)*?- Why it failed: (?!_TODO)(.+)", old_report))
        for case_id, text in written.items():
            report = _re.sub(rf"(### {_re.escape(case_id)} \((?:.*\n)*?- Why it failed: )_TODO \(write this yourself\)_",
                             lambda m: m.group(1) + text, report, count=1)
        intro_end = old_report.find("**Overall accuracy")
        if intro_end > 0 and old_report.startswith("# Evaluation results ("):
            report = old_report[:intro_end] + report[report.find("**Overall accuracy"):]
    report_file.write_text(report)
    print(report)
    print(f"\nSaved to {report_file}")


if __name__ == "__main__":
    main()
