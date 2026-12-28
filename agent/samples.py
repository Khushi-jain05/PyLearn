"""Practice problems shown in the app.

Each one is chosen so that at least one of the 12 misconceptions changes its
output (otherwise the tutor could only ever say "I'm not sure"). Together
they cover all 12.

These are BUILD/DEMO material: never reuse them in tests/test_cases.txt
(evaluate.py warns if a test case uses the same code).
"""

PROBLEMS = [
    {"id": "p1", "level": "Easy", "title": "Counting by twos",
     "summary": "A for loop over range() with a start, stop and step.",
     "code": "for i in range(2, 8, 2):\n    print(i)"},
    {"id": "p2", "level": "Easy", "title": "Tens",
     "summary": "range() with one number, and some maths on the loop variable.",
     "code": "for n in range(4):\n    print(n * 10)"},
    {"id": "p3", "level": "Easy", "title": "Countdown",
     "summary": "range() can also count backwards.",
     "code": "for n in range(6, 0, -2):\n    print(n)"},
    {"id": "p12", "level": "Easy", "title": "Spell it out",
     "summary": "A for loop over the letters of a word.",
     "code": 'for ch in "dog":\n    print(ch.upper())'},
    {"id": "p4", "level": "Medium", "title": "Running total",
     "summary": "A variable that grows on every turn of the loop.",
     "code": "total = 0\nfor n in range(2, 6):\n    total += n\nprint(total)"},
    {"id": "p5", "level": "Medium", "title": "Nested grid",
     "summary": "A loop inside another loop.",
     "code": "for row in range(3):\n    for col in range(2):\n        print(row, col)"},
    {"id": "p6", "level": "Medium", "title": "Keep the last one",
     "summary": "What a variable holds after being set again and again in a loop.",
     "code": "last = 0\nfor x in range(1, 4):\n    last = x * 2\nprint(last)"},
    {"id": "p7", "level": "Medium", "title": "Which variable?",
     "summary": "A loop variable and a running total, printed after the loop.",
     "code": "total = 0\nfor k in range(1, 5):\n    total += k\nprint(k)"},
    {"id": "p8", "level": "Hard", "title": "Never starts",
     "summary": "A while loop whose condition is checked before the first turn.",
     "code": 'n = 8\nwhile n < 5:\n    print(n)\n    n += 2\nprint("end")'},
    {"id": "p9", "level": "Hard", "title": "Stop at a multiple of 3",
     "summary": "break inside a for loop.",
     "code": "for k in range(1, 7):\n    if k % 3 == 0:\n        break\n    print(k)"},
    {"id": "p10", "level": "Hard", "title": "Skip multiples of 3",
     "summary": "continue inside a for loop.",
     "code": "for k in range(1, 7):\n    if k % 3 == 0:\n        continue\n    print(k)"},
    {"id": "p13", "level": "Hard", "title": "Climbing by twos",
     "summary": "A while loop that changes its variable before printing it.",
     "code": "x = 0\nwhile x < 6:\n    x += 2\n    print(x)"},
    {"id": "p14", "level": "Hard", "title": "Break in a nested loop",
     "summary": "break inside an inner loop.",
     "code": 'for i in range(1, 4):\n    for j in range(1, 4):\n        if j == 2:\n            break\n        print(i * j)\n    print("row done")'},
    {"id": "p11", "level": "Hard", "title": "Removing while looping",
     "summary": "Changing a list while a loop is going over it.",
     "code": "items = [3, 3, 4, 3]\nfor x in items:\n    if x == 3:\n        items.remove(x)\nprint(items)"},
]

# Used by evaluate.py's leak check.
STARTERS = {p["title"]: p["code"] for p in PROBLEMS}
