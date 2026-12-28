"""
Beginner teaching material that needs no AI service:

1. walkthrough(code): a step-by-step dry run made by actually running the
   code, so every step is guaranteed to be correct.
2. LESSONS: for each misconception, a short lesson that assumes the student
   knows nothing: the idea, an everyday comparison, and a tiny example.
"""

from agent.interpreter import trace_program, UnsupportedCode

MAX_STEPS_SHOWN = 45


def _show(value):
    return repr(value) if isinstance(value, str) else str(value)


def walkthrough(code):
    """Return a list of plain-English steps (markdown) describing what Python
    does, in order. Returns [] if the code can't be run."""
    try:
        _, events = trace_program(code)
    except (SyntaxError, UnsupportedCode, ArithmeticError, TypeError, ValueError,
            IndexError, KeyError, AttributeError):
        return []

    steps = []
    for event in events:
        kind = event[0]
        if kind == "set":
            _, source, name, value = event
            steps.append(f"`{source}` → now **{name}** = `{_show(value)}`")
        elif kind == "turn":
            _, header, name, value, count = event
            steps.append(f"🔁 **Turn {count + 1}** of `{header}`: **{name}** = `{_show(value)}`")
        elif kind == "end_for":
            steps.append(f"✅ `{event[1]}` has no values left → the loop ends")
        elif kind == "check":
            _, condition, result = event
            steps.append(f"🔁 Check `{condition}` → **{result}** → "
                         + ("run the loop body" if result else "the loop ends"))
        elif kind == "if":
            _, condition, result = event
            steps.append(f"❓ `if {condition}` → **{result}** → "
                         + ("run the indented lines under it" if result else "skip them"))
        elif kind == "print":
            steps.append(f"🖨️ print shows: `{event[1]}`")
        elif kind == "break":
            steps.append("⛔ `break` → leave this loop right now")
        elif kind == "continue":
            steps.append("⏭️ `continue` → skip the rest of this turn, go to the next one")

    if len(steps) > MAX_STEPS_SHOWN:
        hidden = len(steps) - MAX_STEPS_SHOWN
        steps = steps[:MAX_STEPS_SHOWN] + [f"… and {hidden} more steps in the same pattern"]
    return steps


# Each lesson: title, idea (what is true), analogy (everyday comparison),
# example (tiny code + what it prints), tip (how to check yourself).
LESSONS = {
    "E1": dict(
        title="range() stops BEFORE its end number",
        idea="`range(start, stop)` gives numbers from start up to stop, but stop itself is never included.",
        analogy="Think of a ticket line that says “up to number 5, but not 5”: people 0, 1, 2, 3, 4 get in.",
        example=("for i in range(3):\n    print(i)", "0\n1\n2"),
        tip="Quick check: `range(n)` always gives exactly n numbers. If you listed n + 1, you included the end."),
    "E2": dict(
        title="The first number in range() is where counting starts",
        idea="With two numbers, `range(start, stop)`, counting begins at start, not at 0.",
        analogy="Like reading a book from page 2: you don't start from the cover just because books usually start there.",
        example=("for i in range(2, 5):\n    print(i)", "2\n3\n4"),
        tip="Quick check: the very first value is always the first number in the brackets."),
    "E3": dict(
        title="range(n) starts at 0",
        idea="`range(n)` gives 0, 1, 2 … up to n − 1. Python counts from 0 by default.",
        analogy="Like floors in many buildings: ground floor is 0, then 1, 2, 3.",
        example=("for i in range(4):\n    print(i)", "0\n1\n2\n3"),
        tip="Quick check: range(n) gives n numbers, the first is 0 and the last is n − 1."),
    "E4": dict(
        title="The third number in range() is the step",
        idea="`range(start, stop, step)` jumps by step each time, instead of by 1.",
        analogy="Like climbing stairs two at a time: you land on every second step.",
        example=("for i in range(0, 10, 3):\n    print(i)", "0\n3\n6\n9"),
        tip="Quick check: start at the first number, keep adding the step, stop before the end."),
    "E5": dict(
        title="range() goes right up to the number just before the end",
        idea="`range(5)` gives 0, 1, 2, 3, 4: it stops ONE before the end, not two.",
        analogy="Counting 5 fingers starting from 0: 0, 1, 2, 3, 4 is still five fingers.",
        example=("for i in range(5):\n    print(i)", "0\n1\n2\n3\n4"),
        tip="Quick check: count your values. range(5) must give exactly 5 of them."),
    "E6": dict(
        title="A loop repeats its body for every value",
        idea="The indented lines under `for` run again and again: once for each value the loop goes through.",
        analogy="Like a teacher calling every name on the attendance list, not just the first one.",
        example=("for i in range(3):\n    print('hi', i)", "hi 0\nhi 1\nhi 2"),
        tip="Quick check: count how many values the loop has. The body runs that many times."),
    "E7": dict(
        title="Looping over a string gives one character at a time",
        idea="`for ch in \"cat\"` gives 'c', then 'a', then 't': each letter separately.",
        analogy="Like reading a word letter by letter when spelling it out loud.",
        example=('for ch in "hi":\n    print(ch)', "h\ni"),
        tip="Quick check: a word with 3 letters makes the loop run 3 times."),
    "M1": dict(
        title="`+=` adds the value on its right",
        idea="`count += i` means `count = count + i`. It adds whatever i is at that moment, not always 1.",
        analogy="Like a piggy bank: on each day you add that day's coins, not always one coin.",
        example=("total = 0\nfor i in range(1, 4):\n    total += i\nprint(total)", "6"),
        tip="Quick check: write the value of the variable after every turn: 1, then 1+2=3, then 3+3=6."),
    "M2": dict(
        title="`=` replaces, it does not add",
        idea="`x = 5` throws away the old value of x and puts 5 there. Only `+=` adds to the old value.",
        analogy="Like writing on a whiteboard: `=` wipes it clean and writes the new number.",
        example=("x = 0\nfor i in range(1, 4):\n    x = i\nprint(x)", "3"),
        tip="Quick check: after a loop with `x = something`, x only remembers the LAST value."),
    "M3": dict(
        title="The inner loop runs fully for every turn of the outer loop",
        idea="With a loop inside a loop, the inner one starts over from the beginning each time the outer loop moves on.",
        analogy="Like a clock: for every hour, the minute hand goes all the way round.",
        example=("for i in range(2):\n    for j in range(2):\n        print(i, j)", "0 0\n0 1\n1 0\n1 1"),
        tip="Quick check: total lines printed = (outer turns) × (inner turns)."),
    "M4": dict(
        title="The loop variable and the total are different variables",
        idea="After the loop, the loop variable holds the LAST value it was given. The total is a separate variable.",
        analogy="Like a cashier: the last item scanned is not the same as the total bill.",
        example=("total = 0\nfor i in range(1, 4):\n    total += i\nprint(i)\nprint(total)", "3\n6"),
        tip="Quick check: look at exactly which name is inside print()."),
    "M5": dict(
        title="Only indented lines belong to the loop",
        idea="Lines pushed in (indented) under the loop repeat. A line back at the left edge runs once, after the loop ends.",
        analogy="Like a recipe step inside “repeat 3 times: stir” versus “then serve”, which happens once.",
        example=("for i in range(3):\n    print(i)\nprint('done')", "0\n1\n2\ndone"),
        tip="Quick check: look at the spaces at the start of each line."),
    "M6": dict(
        title="A print inside a loop prints on every turn",
        idea="If print() is indented inside the loop, it runs every turn, so you see one line per turn.",
        analogy="Like a camera that takes a photo after every step, not just one photo at the end.",
        example=("for i in range(3):\n    print(i * 2)", "0\n2\n4"),
        tip="Quick check: one print inside a loop that runs 3 times → 3 lines of output."),
    "M7": dict(
        title="Variables keep their value between turns",
        idea="A variable set before the loop is not reset at each turn. Each turn starts from the value the last turn left.",
        analogy="Like a score in a game: it keeps growing; it doesn't go back to 0 each round.",
        example=("total = 0\nfor n in [5, 5, 5]:\n    total += n\nprint(total)", "15"),
        tip="Quick check: write the variable's value at the END of each turn, and carry it to the next turn."),
    "M8": dict(
        title="Nested loops don't move side by side",
        idea="The inner loop goes through ALL its values while the outer loop stays on one value. Then the outer loop moves on.",
        analogy="Like a calendar: for each month, you go through all its days, before the next month starts.",
        example=("for a in range(2):\n    for b in range(3):\n        print(a, b)", "0 0\n0 1\n0 2\n1 0\n1 1\n1 2"),
        tip="Quick check: the first number stays the same while the second number goes through all its values."),
    "H1": dict(
        title="A while loop checks its condition first",
        idea="Before the very first turn, Python checks the condition. If it is already False, the body never runs at all.",
        analogy="Like a guard at a door: if you don't have a ticket, you never get in, not even once.",
        example=("n = 10\nwhile n < 5:\n    print(n)\nprint('end')", "end"),
        tip="Quick check: put the starting values into the condition before doing anything else."),
    "H2": dict(
        title="`break` stops the whole loop",
        idea="When `break` runs, the loop ends immediately: no more turns. Python continues with the line after the loop.",
        analogy="Like leaving a queue completely, not just letting one person go ahead.",
        example=("for i in range(5):\n    if i == 2:\n        break\n    print(i)", "0\n1"),
        tip="Quick check: after break runs, the loop variable gets no more values."),
    "H3": dict(
        title="`continue` skips only the rest of this turn",
        idea="When `continue` runs, Python skips the remaining lines of THIS turn and goes on with the next value.",
        analogy="Like skipping one song in a playlist: the music keeps playing with the next song.",
        example=("for i in range(4):\n    if i == 2:\n        continue\n    print(i)", "0\n1\n3"),
        tip="Quick check: only the value where continue ran is missing from the output."),
    "H4": dict(
        title="Removing from a list while looping over it shifts the items",
        idea="The loop walks the list by position. Removing an item makes the next one slide into its place, so the loop can skip it.",
        analogy="Like people in a line: if someone leaves, everyone behind steps forward, and the person counting may miss one.",
        example=("nums = [1, 1, 2]\nfor n in nums:\n    if n == 1:\n        nums.remove(n)\nprint(nums)", "[1, 2]"),
        tip="Quick check: write the list down and cross out items as they are removed, keeping track of the position."),
    "H5": dict(
        title="A while loop only checks its condition at the top",
        idea="Even if the condition becomes False halfway through a turn, the rest of that turn still runs. The check happens only when the loop goes back to the top.",
        analogy="Like a bus that only checks tickets at the door: once you're on, you ride to the next stop.",
        example=("x = 0\nwhile x < 2:\n    x += 1\n    print(x)", "1\n2"),
        tip="Quick check: finish the whole turn, THEN check the condition again."),
    "H6": dict(
        title="`<` is False when both sides are equal",
        idea="`4 < 4` is False. Only `<=` (less than OR equal) is True there. The same goes for `>` and `>=`.",
        analogy="“Children under 4 enter free”: a child who is exactly 4 pays.",
        example=("n = 0\nwhile n < 3:\n    print(n)\n    n += 1", "0\n1\n2"),
        tip="Quick check: test the condition with the exact number where the loop should stop."),
    "H7": dict(
        title="`break` only leaves the loop it is inside",
        idea="A `break` in an inner loop stops only that inner loop. The outer loop carries on with its next turn.",
        analogy="Like leaving one room of a house: you're still inside the house.",
        example=("for i in range(2):\n    for j in range(3):\n        if j == 1:\n            break\n        print(i, j)", "0 0\n1 0"),
        tip="Quick check: find which loop the break is directly indented under."),
}

GENERAL_LESSON = dict(
    title="How to work out what a loop prints (a “dry run”)",
    idea="Go line by line like Python does. Keep a small table: one row per turn of the loop, with the value of every variable and what gets printed.",
    analogy="Like following a recipe exactly, step by step, writing down what's in the bowl after each step.",
    example=("total = 0\nfor n in range(1, 3):\n    total += n\n    print(total)", "1\n3"),
    tip="Quick check: never skip a turn, and update the variables before moving to the next line.",
)


def lesson_for(label):
    return LESSONS.get(label, GENERAL_LESSON)
