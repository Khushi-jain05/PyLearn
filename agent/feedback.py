"""
Turns a diagnosis into simple words plus ONE follow-up question.

The follow-up question is built from the student's own code (the exact
range(), break, += ... line that the misconception changed), so it points
at the spot where their mental model and Python disagree.
"""

import ast

MISCONCEPTIONS = {
    "E1": "You may think range() includes its ending number. It actually stops just before it.",
    "E2": "You may be ignoring the first number in range(start, stop). Counting begins at start, not at 0.",
    "E3": "You may think range(n) counts from 1. It actually starts at 0.",
    "E4": "You may be ignoring the third number in range(). That number is the step: how much to jump each time.",
    "M1": "You may think `+=` always adds 1. It actually adds whatever value is on the right side.",
    "M2": "You may think `=` adds to the old value. It actually replaces the old value.",
    "M3": "You may think the inner loop runs only once. It actually runs completely again for every turn of the outer loop.",
    "M4": "You may be mixing up the loop variable with the running total. They are two different variables.",
    "H1": "You may think a while loop always runs at least once. Python checks the condition first and skips the loop if it is already false.",
    "H2": "You may think `break` only skips one turn. It actually stops the whole loop.",
    "H3": "You may think `continue` stops the whole loop. It actually skips the rest of this turn and goes on with the next one.",
    "H4": "You may think removing items from a list doesn't affect a loop over that same list. Removing shifts the items, so the loop can skip some.",
    "E5": "You may think range() stops one number too early. It actually goes right up to the number just before the end value.",
    "E6": "You may think the loop body runs only once. It actually runs once for every value the loop goes through.",
    "E7": "You may think a for loop over a string gives the whole word at once. It actually gives one character at a time.",
    "M5": "You may think a line written under the loop is part of the loop. Only indented lines repeat; a line after the loop runs just once.",
    "M6": "You may think a print inside a loop only shows the final result. It actually prints something on every turn.",
    "M7": "You may think the variable goes back to its starting value on every turn. It actually keeps the value from the turn before.",
    "M8": "You may think nested loops move together, side by side. The inner loop actually goes through all of its values for each single value of the outer loop.",
    "H5": "You may think a while loop stops the moment its condition becomes false. Python only checks the condition at the top of each turn, so the rest of that turn still runs.",
    "H6": "You may be treating `<` like `<=` (or `>` like `>=`). `<` is false when both sides are equal.",
    "H7": "You may think `break` stops every loop. It only stops the loop it is directly inside; the outer loop carries on.",
}

SHORT_NAMES = {
    "E1": "range() end value is included",
    "E2": "range() start value ignored",
    "E3": "range(n) starts at 1",
    "E4": "range() step ignored",
    "M1": "+= always adds 1",
    "M2": "= treated as +=",
    "M3": "inner loop runs only once",
    "M4": "loop variable mixed up with the total",
    "H1": "while loop always runs once",
    "H2": "break treated like continue",
    "H3": "continue treated like break",
    "H4": "changing a list doesn't affect the loop",
    "E5": "range() stops one number early",
    "E6": "loop body runs only once",
    "E7": "string loop gives the whole word",
    "M5": "line after the loop thought to repeat",
    "M6": "print in a loop shows only the final value",
    "M7": "variable resets every turn",
    "M8": "nested loops move side by side",
    "H5": "while stops in the middle of a turn",
    "H6": "< treated as <=",
    "H7": "break stops every loop",
}


def _source(code, node):
    if node is None:
        return None
    if isinstance(node, ast.For):
        return f"for {ast.unparse(node.target)} in {ast.unparse(node.iter)}:"
    if isinstance(node, ast.While):
        return f"while {ast.unparse(node.test)}:"
    return ast.get_source_segment(code, node) or ast.unparse(node)


def _range_args(node):
    try:
        return [ast.literal_eval(a) for a in node.args]
    except (ValueError, AttributeError):
        return None


def _position(node):
    return (getattr(node, "lineno", None), getattr(node, "col_offset", None))


def _enclosing_if(tree, target):
    """Find the `if` statement that directly contains break/continue."""
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and any(
            _position(child) == _position(target) for child in node.body + node.orelse
        ):
            return ast.unparse(node.test)
    return None


def _loop_variable_for(tree, target):
    """Loop variable of the innermost for-loop that contains target."""
    found = None
    for loop in ast.walk(tree):
        if isinstance(loop, ast.For) and any(
            _position(n) == _position(target) for n in ast.walk(loop)
        ):
            found = ast.unparse(loop.target)  # ast.walk goes outer -> inner
    return found


def follow_up_question(label, code, node):
    """One question, about this exact code, that makes the gap visible."""
    snippet = _source(code, node)
    tree = ast.parse(code)

    if label == "E1":
        args = _range_args(node) if isinstance(node, ast.Call) else None
        if args:
            stop = args[0] if len(args) == 1 else args[1]
            return (f"Look at `{snippet}`. Its ending number is {stop}. "
                    f"Is {stop} itself one of the values the loop gets?")
        return "When range() reaches its ending number, is that number used or does it stop just before?"

    if label == "E2":
        args = _range_args(node) if isinstance(node, ast.Call) else None
        if args:
            return (f"In `{snippet}`, what job does the first number, {args[0]}, do? "
                    f"What is the very first value the loop gets?")
        return "In range(start, stop), what job does the first number do?"

    if label == "E3":
        args = _range_args(node) if isinstance(node, ast.Call) else None
        if args:
            n = args[0]
            return (f"`{snippet}` gives exactly {n} numbers. If the last one is {n - 1}, "
                    f"which number must it start from?")
        return "range(n) gives exactly n numbers and the last one is n - 1. Where must it start?"

    if label == "E4":
        args = _range_args(node) if isinstance(node, ast.Call) else None
        if args and len(args) == 3:
            return (f"In `{snippet}`, the third number is {args[2]}. "
                    f"If the loop starts at {args[0]}, what is the next value after that?")
        return "What does the third number in range() change about the values you get?"

    if label == "M1":
        if isinstance(node, ast.AugAssign):
            amount = ast.unparse(node.value)
            var = ast.unparse(node.target)
            return (f"On the second time through the loop, what is the value of `{amount}`? "
                    f"So how much does `{snippet}` add to {var} at that moment?")
        return "Does `+=` always add 1, or does it add the value written after it?"

    if label == "M2":
        if isinstance(node, ast.Assign):
            var = ast.unparse(node.targets[0])
            return (f"Right after `{snippet}` runs, does {var} still remember the value "
                    f"it had before, or is that value gone?")
        return "What happens to a variable's old value when you use `=`?"

    if label == "M3":
        if snippet:
            return (f"When the outer loop moves on to its second turn, Python reaches "
                    f"`{snippet}` again. Does the inner loop start over, or is it skipped?")
        return "When the outer loop starts its second turn, does the inner loop run again?"

    if label == "M4":
        loop_var = _loop_variable_for(tree, node)
        if isinstance(node, ast.AugAssign) and loop_var:
            total = ast.unparse(node.target)
            return (f"Which variable is printed: `{loop_var}` or `{total}`? "
                    f"What was the last value the loop gave to `{loop_var}`?")
        return "Is the loop variable the same thing as the running total?"

    if label == "H1":
        if isinstance(node, ast.While):
            condition = ast.unparse(node.test)
            return (f"Before the loop starts, is `{condition}` true or false? "
                    f"What does Python do if it is false the very first time?")
        return "Does a while loop check its condition before the first run, or after?"

    if label == "H2":
        condition = _enclosing_if(tree, node)
        when = f" when `{condition}` is true" if condition else ""
        loop_var = _loop_variable_for(tree, node)
        nxt = f" Does `{loop_var}` get any more values after that?" if loop_var else ""
        return f"What happens to the whole loop after `break` runs{when}?{nxt}"

    if label == "H3":
        condition = _enclosing_if(tree, node)
        when = f" when `{condition}` is true" if condition else ""
        return (f"After `continue` runs{when}, does the loop end, "
                f"or does it go back to the top for the next value?")

    if label == "H4":
        return ("Write the list down. Each time an item is removed, the items after it "
                "slide one place to the left. Which item is the loop looking at next?")

    if label == "E5":
        args = _range_args(node) if isinstance(node, ast.Call) else None
        if args is not None:
            count = len(range(*args))
            return (f"How many numbers does `{snippet}` give? Count them one by one. "
                    f"If it gives {count}, what is the last one?")
        return "What is the last number range() gives: the end value minus 1, or minus 2?"

    if label == "E6":
        header = snippet or "the loop"
        return (f"After the first turn of `{header}`, does Python stop, "
                f"or go back to the top for the next value?")

    if label == "E7":
        loop_var = _loop_variable_for(tree, node)
        var = f"`{loop_var}`" if loop_var else "the loop variable"
        return (f"When a for loop goes over `{snippet}`, does {var} get the whole word "
                f"at once, or one character at a time?")

    if label == "M5":
        return (f"Look at how far `{snippet}` is pushed in. Is it inside the loop or after it? "
                f"So how many times does it run?")

    if label == "M6":
        return (f"`{snippet}` is inside the loop. How many times does that line run, "
                f"and does each run print something?")

    if label == "M7":
        var = (ast.unparse(node.target) if isinstance(node, ast.AugAssign)
               else ast.unparse(node.targets[0]) if isinstance(node, ast.Assign) else "the variable")
        return (f"At the start of the second turn, is `{var}` back at its starting value, "
                f"or does it still hold what it had at the end of the first turn?")

    if label == "M8":
        return (f"While the outer loop is on its first turn, how many values does "
                f"`{snippet}` go through before the outer loop moves on?")

    if label == "H5":
        condition = ast.unparse(node.test) if isinstance(node, ast.While) else "the condition"
        return (f"Python checks `{condition}` only at the top of the loop. If it becomes false "
                f"halfway through a turn, do the remaining lines of that turn still run?")

    if label == "H6":
        return (f"When both sides are equal, is `{snippet}` true or false? Try it with the "
                f"numbers at the moment the loop should stop.")

    if label == "H7":
        return ("This `break` is inside the inner loop. Does it stop only the inner loop, "
                "or both? What does the outer loop do next?")

    return "Can you walk me through what the variables are after each turn of the loop?"


ORDINALS = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh",
            "eighth", "ninth", "tenth"]


def _ordinal(i):
    return ORDINALS[i] if i < len(ORDINALS) else f"#{i + 1}"


def _values(text):
    """The printed values, whether written one per line or on one line with commas."""
    return text.replace(",", " ").split()


def _units(student, expected):
    """Compare line by line when possible; fall back to single values when the
    student wrote everything on one line."""
    s_lines = [" ".join(l.split()) for l in student.strip().splitlines() if l.strip()]
    e_lines = [" ".join(l.split()) for l in expected.strip().splitlines() if l.strip()]
    if len(s_lines) > 1 or len(e_lines) <= 1:
        return s_lines, e_lines, "line"
    return _values(student), _values(expected), "value"


def _first_loop(code):
    """(loop variable, loop header) of the first loop in the code, if any."""
    try:
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.For):
                return (ast.unparse(node.target),
                        f"for {ast.unparse(node.target)} in {ast.unparse(node.iter)}")
            if isinstance(node, ast.While):
                return None, f"while {ast.unparse(node.test)}"
    except SyntaxError:
        pass
    return None, None


def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def _print_events(code):
    """One trace event per printed line, or None if that mapping isn't simple."""
    try:
        from agent.interpreter import trace_program
        _, events = trace_program(code)
    except Exception:
        return None
    prints = [e for e in events if e[0] == "print"]
    if not prints or not all(e[5] for e in prints):
        return None
    return prints


def _list_numbers(numbers):
    numbers = [str(n) for n in numbers]
    if len(numbers) == 1:
        return numbers[0]
    return ", ".join(numbers[:-1]) + " and " + numbers[-1]


def _prints_only_names(source):
    """True for print(total) or print(i, j): showing the values would give the answer away."""
    try:
        call = ast.parse(source).body[0].value
        return all(isinstance(a, ast.Name) for a in call.args)
    except (SyntaxError, AttributeError, IndexError):
        return True


def _moment(event, line_no, unit):
    """'When line 2 is printed, the loop is on turn 2 and ch = 'o'.'"""
    _, _, source, snapshot, turn, _ = event
    if _prints_only_names(source):
        names = ", ".join(f"`{k}`" for k in snapshot) or "it"
        if turn:
            return (f"When {unit} {line_no} is printed, the loop is on **turn {turn}** and Python "
                    f"runs `{source}`. What is {names} on turn {turn}? Count the turns from the start.")
        return (f"`{source}` runs after the loop has finished. What is {names} at that point? "
                f"Write down its value after every turn of the loop.")
    parts = []
    if turn:
        parts.append(f"the loop is on **turn {turn}**")
    if snapshot:
        values = ", ".join(f"`{k}` = `{v!r}`" for k, v in snapshot.items())
        parts.append(values)
    context = " and ".join(parts)
    return (f"When {unit} {line_no} is printed, {context}. " if context else
            f"When {unit} {line_no} is printed, ") + f"Python runs `{source}`."


def compare_answers(student, expected, code):
    """Facts about WHERE the answer differs from the real output, in simple
    words, without claiming WHY and without giving the real output away.

    Returns (observation, question). The observation can contain line breaks.
    """
    s, e, unit = _units(student, expected)
    if not s:
        return None, None

    # 1. A line-by-line check the student can follow.
    rows = []
    for i in range(max(len(s), len(e))):
        if i >= 8:
            rows.append("…")
            break
        if i < len(s) and i < len(e):
            mark = "✅" if s[i] == e[i] else "❌"
            rows.append(f"{unit.title()} {i + 1}: `{s[i]}` {mark}")
        elif i < len(s):
            rows.append(f"{unit.title()} {i + 1}: `{s[i]}` ❌ the code doesn't print this {unit}")
        else:
            rows.append(f"{unit.title()} {i + 1}: (missing) ❌ the code prints something here")
    wrong = [i for i in range(min(len(s), len(e))) if s[i] != e[i]]

    # 2. One plain sentence about the kind of difference.
    if len(s) == len(e) and wrong and all(s[i].lower() == e[i].lower() for i in wrong):
        summary = (f"Your letters are right, but **capital vs small letters** are different on "
                   f"{unit}{'s' if len(wrong) > 1 else ''} {_list_numbers(i + 1 for i in wrong)}.")
    elif len(s) < len(e) and e[:len(s)] == s:
        summary = (f"Everything you wrote is right, but you **stopped too early**: "
                   f"the code prints {_plural(len(e) - len(s), 'more ' + unit)}.")
    elif len(s) > len(e) and s[:len(e)] == e:
        summary = (f"Your first {_plural(len(e), unit)} are right, but you wrote "
                   f"**{_plural(len(s) - len(e), 'extra ' + unit)}**: the loop stops sooner.")
    elif len(s) == len(e) and sorted(s) == sorted(e):
        summary = "You have exactly the right values, but in a **different order**."
    elif len(s) == len(e) == 1:
        summary = f"The code prints one {unit}, and yours is different."
    elif len(s) == len(e):
        summary = (f"You have the right number of {unit}s ({len(e)}). "
                   f"The first wrong one is **{unit} {wrong[0] + 1}**.")
    else:
        summary = (f"You wrote {_plural(len(s), unit)}, but the code prints "
                   f"{_plural(len(e), unit)}.")

    observation = summary + "\n" + "\n".join(rows)

    # 3. One question about the exact moment the first difference happens,
    #    using the real values of the variables at that moment.
    first = wrong[0] if wrong else min(len(s), len(e))
    prints = _print_events(code or "") if unit == "line" else None
    if prints and first < len(prints):
        moment = _moment(prints[first], first + 1, unit)
        question = (moment if _prints_only_names(prints[first][2]) else
                    f"{moment} What does that show? Work it out using these exact values.")
    elif prints and first >= len(prints):
        question = (f"The code prints {_plural(len(prints), unit)} in total. Look at the loop: "
                    f"what makes it stop after that?")
    else:
        var, loop = _first_loop(code or "")
        loop_txt = f"`{loop}`" if loop else "the loop"
        question = (f"How many times does {loop_txt} run, and what does it print on each turn? "
                    f"Check {unit} {first + 1} first.")
    return observation, question


TRACE_STEP = ("Next step: fix the ❌ lines, then press Check answer again. Stuck? Press "
              "📘 Teach me step by step to see what Python does on every turn.")


def generate_feedback(diagnosis, code=None, student_answer="", expected_output=""):
    status = diagnosis["status"]

    if status == "correct":
        return {"explanation": "Your predicted output is correct.", "follow_up": None,
                "observation": None, "next_step": None}

    if status == "unsure":
        candidates = diagnosis.get("candidates") or []
        if len(candidates) > 1:
            names = " or ".join(f"“{SHORT_NAMES[c]}”" for c in candidates)
            explanation = (f"I'm not sure which mistake this is. Your answer could come from "
                           f"more than one misunderstanding: {names}.")
        elif diagnosis.get("reason") == "untestable":
            explanation = ("I'm not sure what the misunderstanding is: none of the mistakes I "
                           "know would change what this code prints.")
        elif diagnosis.get("reason") == "blank":
            return {"explanation": "I'm not sure. There is no answer to look at yet.",
                    "observation": None,
                    "follow_up": "What do you think the first line printed will be?",
                    "next_step": TRACE_STEP}
        else:
            explanation = ("I'm not sure exactly what you were thinking, but I can show you "
                           "where your answer goes wrong.")

        observation, question = compare_answers(student_answer, expected_output, code)
        if len(candidates) > 1:
            from agent.rule_matcher import find_deciding_variant
            variant = find_deciding_variant(code, candidates)
            if variant:
                change = " and ".join(f"`{old}` were `{new}`" for old, new in variant)
                question = (f"Quick check to tell them apart: if {change}, what would the code "
                            f"print? Try it with “Your own code”, and I'll know which one it is.")
        return {
            "explanation": explanation,
            "observation": observation,
            "follow_up": question or ("Can you walk me through the first two turns of the loop: "
                                      "what is each variable, and what gets printed, after each turn?"),
            "next_step": TRACE_STEP,
        }

    label = diagnosis["misconception"]
    return {
        "explanation": MISCONCEPTIONS[label],
        "observation": None,
        "follow_up": follow_up_question(label, code, diagnosis.get("node")),
        "next_step": "Next step: answer the question above, change your prediction, "
                     "and press Check answer again.",
    }
