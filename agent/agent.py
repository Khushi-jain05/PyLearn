from agent.output_checker import check_output
from agent.diagnosis import diagnose
from agent.rule_matcher import match_misconceptions
from agent.feedback import generate_feedback, SHORT_NAMES


def analyze_answer(code, student_answer):
    """Main entry point: code + student's predicted output -> diagnosis + feedback."""

    # 1. Run the real code and compare with the student's answer.
    result = check_output(code, student_answer)

    if result["status"] in ("invalid", "unsupported"):
        return {"output_check": result, "diagnosis": None, "feedback": None}

    simulated = {}  # label -> output that misconception would give

    if result["status"] == "correct":
        diagnosis = {"status": "correct", "misconception": None, "candidates": []}

    elif not student_answer.strip():
        diagnosis = {"status": "unsure", "reason": "blank",
                     "misconception": None, "candidates": []}

    else:
        # 2. Check first: which misconception reproduces this exact answer?
        labels, simulations = match_misconceptions(
            code, student_answer, result["expected_output"]
        )
        simulated = {label: out for label, (out, _) in simulations.items()}
        # 3. Only commit when exactly one fits.
        diagnosis = diagnose(labels)
        if not simulations:
            # None of the 12 misconceptions changes this program's output,
            # so this code can't reveal any of them.
            diagnosis["reason"] = "untestable"
        if diagnosis["status"] == "diagnosed":
            label = diagnosis["misconception"]
            triggered = simulations[label][1]
            diagnosis["node"] = triggered[0] if triggered else None
            diagnosis["name"] = SHORT_NAMES[label]

    # 4. Explain in simple words + one follow-up question.
    feedback = generate_feedback(diagnosis, code, student_answer,
                                 result.get("expected_output", ""))

    # The AST node is only needed internally.
    diagnosis.pop("node", None)

    return {"output_check": result, "diagnosis": diagnosis, "feedback": feedback,
            "simulated": simulated}


def predict_label(code, student_answer):
    """What the evaluation compares with the true label: E1..H4, 'unsure',
    'correct' or 'unsupported'."""
    result = analyze_answer(code, student_answer)
    if result["diagnosis"] is None:
        return "unsupported"
    d = result["diagnosis"]
    if d["status"] == "diagnosed":
        return d["misconception"]
    return d["status"]
