"""
Add one held-out test case to tests/test_cases.txt, step by step.

Run:  python add_case.py

It asks for the level, the code, the student's wrong answer, your label and
a note, then shows the REAL output (never the agent's answer) and saves it.
"""

from pathlib import Path

from agent.output_checker import check_output
from agent.rule_matcher import ALL_LABELS
from evaluate import CASES_FILE, parse_cases, leaked_from_build_material

LABELS = ALL_LABELS + ["unsure"]


def read_block(prompt):
    print(prompt)
    print("   (type END on its own line when you're done)")
    lines = []
    while True:
        line = input()
        if line.strip() == "END":
            break
        lines.append(line)
    return "\n".join(lines).strip("\n")


def ask(prompt, allowed):
    while True:
        value = input(prompt).strip()
        if value in allowed:
            return value
        print(f"   Please type one of: {', '.join(allowed)}")


def main():
    text = CASES_FILE.read_text()
    existing = parse_cases(text)
    case_id = f"T{len(existing) + 1:02d}"
    print(f"\n=== New test case {case_id} ===\n")

    level = ask("Level (easy / medium / hard): ", ["easy", "medium", "hard"])
    code = read_block("\nPaste the Python code:")
    real = check_output(code, "")
    if real["status"] in ("invalid", "unsupported"):
        print(f"\n⚠️  This code can't be run: {real['message']}. Nothing saved.")
        return
    print("\nReal output of this code:")
    print("   " + (real["expected_output"] or "(nothing)").replace("\n", "\n   "))

    answer = read_block("\nType the STUDENT'S WRONG answer:")
    if check_output(code, answer)["status"] == "correct":
        print("\n⚠️  That answer is actually correct. Nothing saved.")
        return

    print("\nLabels: " + " ".join(LABELS))
    label = ask("Your label (what you believe the student misunderstood): ", LABELS)
    note = input("One-line note (why a student would write this): ").strip()

    case = {"code": code}
    if leaked_from_build_material([case | {"id": case_id}]):
        print("\n⚠️  This code is the same as a build example or practice problem. "
              "Please write a new program. Nothing saved.")
        return

    block = (f"\n### {case_id} | {level} | {label}\ncode:\n{code}\nanswer:\n{answer}\n"
             + (f"note: {note}\n" if note else ""))
    with Path(CASES_FILE).open("a") as f:
        f.write(block)
    print(f"\n✅ Saved {case_id}. You now have {len(existing) + 1} cases.")


if __name__ == "__main__":
    main()
