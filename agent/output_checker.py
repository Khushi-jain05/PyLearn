from agent.interpreter import run_program, UnsupportedCode


def normalize(text):
    """Compare outputs line by line, ignoring extra spaces and blank lines
    at the start or end."""
    lines = [" ".join(line.split()) for line in text.strip().splitlines()]
    return "\n".join(lines).strip()


def same_tokens(a, b):
    """True if both outputs contain the same values in the same order,
    even if the student put them on one line or added commas."""
    def tokens(text):
        return text.replace(",", " ").split()
    return tokens(a) == tokens(b)


def check_output(code, student_answer):
    """Run the code and compare the real output with the student's answer."""
    try:
        actual_output = run_program(code)[0]
    except SyntaxError:
        return {
            "status": "invalid",
            "message": "The code has a syntax error.",
        }
    except (UnsupportedCode, ArithmeticError, TypeError, ValueError,
            IndexError, KeyError, AttributeError) as error:
        return {
            "status": "unsupported",
            "message": str(error) or type(error).__name__,
        }

    predicted = normalize(student_answer)
    expected = normalize(actual_output)

    if predicted == expected:
        status, note = "correct", None
    elif predicted and same_tokens(predicted, expected):
        status = "correct"
        note = "Your values are right; only the layout (lines/spaces/commas) differs."
    else:
        status, note = "incorrect", None

    return {
        "status": status,
        "note": note,
        "expected_output": actual_output,
        "student_output": student_answer.strip(),
    }
