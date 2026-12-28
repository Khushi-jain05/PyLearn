"""
Developer sanity check: the worked examples from misconceptions.md.

These are BUILD material (used while writing the agent), so they are NOT
part of the held-out evaluation in tests/test_cases.json.

Used by dev/check_catalogue_examples.py and by evaluate.py (leak check).
"""

EXAMPLES = [
    ("E1", "for i in range(3):\n    print(i)", "0\n1\n2\n3"),
    ("E2", "for i in range(1, 4):\n    print(i)", "0\n1\n2\n3"),
    ("E3", "for i in range(4):\n    print(i)", "1\n2\n3\n4"),
    ("E4", "for i in range(0, 6, 2):\n    print(i)", "0\n1\n2\n3\n4\n5"),
    ("unsure", "count = 0\nfor i in range(1, 4):\n    count += i\nprint(count)", "3"),  # M1 example from the catalogue: E5 and M7 give 3 too
    ("M1", "count = 0\nfor i in range(2, 5):\n    count += i\nprint(count)", "3"),
    ("M2", "total = 0\nfor i in range(1, 4):\n    total = i\nprint(total)", "6"),
    ("M3", "for i in range(2):\n    for j in range(2):\n        print(i, j)", "0 0\n0 1"),
    ("M4", "total = 0\nfor i in range(1, 4):\n    total += i\nprint(i)", "6"),
    ("H1", 'count = 5\nwhile count < 3:\n    print(count)\n    count += 1\nprint("Done")', "5\nDone"),
    ("H2", "for i in range(5):\n    if i == 2:\n        break\n    print(i)", "0\n1\n3\n4"),
    ("unsure", "for i in range(4):\n    if i == 2:\n        continue\n    print(i)", "0\n1"),  # H3 example from the catalogue: E5 gives 0 1 too
    ("H3", "for i in range(5):\n    if i == 2:\n        continue\n    print(i)", "0\n1"),
    ("H4", "numbers = [1, 2, 2, 2]\nfor n in numbers:\n    if n == 2:\n        numbers.remove(n)\nprint(numbers)", "[1]"),
    ("E5", "for i in range(5):\n    print(i)", "0\n1\n2\n3"),
    ("E6", "for i in range(1, 4):\n    print(i * 2)", "2"),
    ("E7", 'for ch in "cat":\n    print(ch)', "cat"),
    ("M5", "total = 0\nfor n in range(1, 4):\n    total += n\nprint(total)", "1\n3\n6"),
    ("M6", "for i in range(3):\n    print(i * 5)", "10"),
    ("M7", "total = 0\nfor n in [2, 4, 6]:\n    total += n\nprint(total)", "6"),
    ("M8", "for a in range(3):\n    for b in range(3):\n        print(a, b)", "0 0\n1 1\n2 2"),
    ("H5", "x = 0\nwhile x < 3:\n    x += 1\n    print(x)", "1\n2"),
    ("H6", "n = 0\nwhile n < 4:\n    print(n)\n    n += 2", "0\n2\n4"),
    ("H7", 'for i in range(3):\n    for j in range(3):\n        if j == 1:\n            break\n        print(i, j)\n    print("next")', "0 0"),
    ("unsure", "for i in range(3):\n    print(i)", "7\n8"),
    ("unsure", "for i in range(3):\n    print(i)", ""),
    ("correct", "for i in range(3):\n    print(i)", "0 1 2"),
]

