"""
Check first: run the code once per misconception and see which "wrong
version of Python" reproduces the student's answer.
"""

from agent.interpreter import run_program, UnsupportedCode
from agent.output_checker import normalize, same_tokens

ALL_LABELS = ["E1", "E2", "E3", "E4", "E5", "E6", "E7",
              "M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8",
              "H1", "H2", "H3", "H4", "H5", "H6", "H7"]


def simulate_misconceptions(code, expected_output):
    """Return {label: (output, triggered_nodes)} for every misconception
    that would change this program's output."""
    simulations = {}
    for label in ALL_LABELS:
        try:
            output, triggered = run_program(code, misconception=label)
        except (UnsupportedCode, ArithmeticError, TypeError, ValueError,
                IndexError, KeyError, AttributeError):
            continue  # this misconception makes the program crash/loop forever
        if normalize(output) != normalize(expected_output):
            simulations[label] = (output, triggered)
    return simulations


def match_misconceptions(code, student_answer, expected_output):
    """Return (matched_labels, simulations)."""
    simulations = simulate_misconceptions(code, expected_output)
    answer = normalize(student_answer)

    exact = [label for label, (output, _) in simulations.items()
             if normalize(output) == answer]
    if exact:
        return exact, simulations

    # Allow the same values written on one line / with commas.
    loose = [label for label, (output, _) in simulations.items()
             if answer and same_tokens(output, answer)]
    return loose, simulations


def find_deciding_variant(code, candidates):
    """When several misconceptions explain the same answer, look for a small
    change to one or two numbers in the code after which every candidate
    (and real Python) prints something different. Asking the student to
    predict that version tells us which misconception it really is.

    Returns a list of (old_line, new_line) changes, or None.
    """
    import ast
    from itertools import combinations, product

    tree = ast.parse(code)
    numbers = [n for n in ast.walk(tree)
               if isinstance(n, ast.Constant) and type(n.value) is int]
    original_lines = ast.unparse(tree).splitlines()
    deltas = (1, 2, -1, 3)

    def separates(variant):
        try:
            outputs = [normalize(run_program(variant)[0])]
            for label in candidates:
                outputs.append(normalize(run_program(variant, misconception=label)[0]))
        except (UnsupportedCode, ArithmeticError, TypeError, ValueError,
                IndexError, KeyError, AttributeError):
            return False
        return len(set(outputs)) == len(outputs)

    def changed_lines(variant):
        return [(old.strip(), new.strip())
                for old, new in zip(original_lines, variant.splitlines()) if old != new]

    # Try changing one number, then two numbers at once.
    for size in (1, 2):
        for nodes in combinations(numbers, size):
            for changes in product(deltas, repeat=size):
                originals = [n.value for n in nodes]
                for n, d in zip(nodes, changes):
                    n.value += d
                variant = ast.unparse(tree)
                for n, v in zip(nodes, originals):
                    n.value = v
                if separates(variant):
                    return changed_lines(variant)
    return None
