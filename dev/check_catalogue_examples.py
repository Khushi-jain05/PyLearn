"""Developer sanity check on the catalogue examples (build material).

Run:  python -m dev.check_catalogue_examples
"""
from agent.agent import analyze_answer, predict_label
from dev.catalogue_examples import EXAMPLES


def main():
    passed = 0
    for expected, code, answer in EXAMPLES:
        got = predict_label(code, answer)
        ok = got == expected
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  expected={expected:8} got={got}")
        if expected not in ("unsure", "correct"):
            fb = analyze_answer(code, answer)["feedback"]
            print("      ", fb["explanation"])
            print("      Q:", fb["follow_up"])
    print(f"\n{passed}/{len(EXAMPLES)} catalogue examples behave as intended")


if __name__ == "__main__":
    main()
