# Evaluation results (baseline, agent unchanged)

Test set: 42 cases. U01–U06 written and labelled by me; T01–T36 drafted with an AI tool from my prompt and reviewed by me before running the agent (9 relabelled to `unsure`, reasons in tests/test_cases.txt). Because most cases were AI-drafted, this is not a fully independent human-labelled evaluation.

## Summary of failures
| Type | Cases | What it shows |
|---|---|---|
| Genuinely ambiguous: two or more misconceptions give the same answer | T06, T13, T27, T31 | The agent correctly refuses to pick one. "Loop body runs once" (E6) overlaps with many others; adding it made more answers ambiguous. |
| Partial or inconsistent mistakes | T01, T11 | The agent assumes a misconception is applied everywhere in the program. Real students are less consistent. |
| Misconception not modelled for strings/lists | T14, T19 | The `=` treated as `+=` switch (M2) only works on numbers. Fixable. |
| Coincidental match (confident but wrong) | T28 (and T29, debatable) | An answer caused by an unlisted belief can still match a listed one by chance. Output alone can't always reveal the reason. |
| Label issue | U01 | No listed misconception produces this answer; the agent's "unsure" is reasonable. |


**Overall accuracy: 31/42 (74%)**

| Level | Correct |
|---|---|
| easy | 11/15 (73%) |
| hard | 10/14 (71%) |
| medium | 10/13 (77%) |

## "I'm not sure"
- Cases that should be unsure: 13; agent said unsure on 11/13 (85%) of them
- Times the agent said unsure: 20; correct to do so: 11/20 (55%)
- Confident but wrong diagnoses: **2**

## All cases
| ID | Level | True | Predicted | OK |
|---|---|---|---|---|
| U01 | easy | E1 | unsure | ❌ |
| U02 | easy | E2 | E2 | ✅ |
| U03 | hard | H2 | H2 | ✅ |
| U04 | medium | M3 | M3 | ✅ |
| U05 | hard | H2 | H2 | ✅ |
| U06 | easy | E4 | E4 | ✅ |
| T01 | easy | E1 | unsure | ❌ |
| T02 | easy | E2 | E2 | ✅ |
| T03 | easy | E3 | E3 | ✅ |
| T04 | easy | E4 | E4 | ✅ |
| T05 | easy | E5 | E5 | ✅ |
| T06 | easy | E6 | unsure | ❌ |
| T07 | easy | E7 | E7 | ✅ |
| T08 | easy | E1 | E1 | ✅ |
| T09 | easy | unsure | unsure | ✅ |
| T10 | easy | unsure | unsure | ✅ |
| T11 | easy | E1 | unsure | ❌ |
| T12 | easy | unsure | unsure | ✅ |
| T13 | medium | M1 | unsure | ❌ |
| T14 | medium | M2 | unsure | ❌ |
| T15 | medium | M3 | M3 | ✅ |
| T16 | medium | M4 | M4 | ✅ |
| T17 | medium | unsure | unsure | ✅ |
| T18 | medium | M6 | M6 | ✅ |
| T19 | medium | M2 | unsure | ❌ |
| T20 | medium | unsure | unsure | ✅ |
| T21 | medium | unsure | unsure | ✅ |
| T22 | medium | unsure | unsure | ✅ |
| T23 | medium | unsure | unsure | ✅ |
| T24 | medium | unsure | unsure | ✅ |
| T25 | hard | H1 | H1 | ✅ |
| T26 | hard | H2 | H2 | ✅ |
| T27 | hard | H3 | unsure | ❌ |
| T28 | hard | unsure | E6 | ❌ |
| T29 | hard | unsure | E6 | ❌ |
| T30 | hard | H6 | H6 | ✅ |
| T31 | hard | H7 | unsure | ❌ |
| T32 | hard | H2 | H2 | ✅ |
| T33 | hard | unsure | unsure | ✅ |
| T34 | hard | H1 | H1 | ✅ |
| T35 | hard | H6 | H6 | ✅ |
| T36 | hard | unsure | unsure | ✅ |

## Cases it got wrong
### U01 (true: E1, predicted: unsure)
```python
for i in range(2,6):
  print(i*2)
```
- Student answer: `'11 44 66'`
- Real output: `'4\n6\n8\n10'`
- Why it failed: No listed misconception produces `11 44 66` (with E1 the student would write 4 6 8 10 12), so the agent says it is unsure. The agent's answer is reasonable; the E1 label is questionable, but it is kept as originally entered.

### T01 (true: E1, predicted: unsure)
```python
total = 0
for k in range(2, 5):
    total += k
print(total, k)
```
- Student answer: `'14 4'`
- Real output: `'9 4'`
- My note: [CLEAN] The student includes the stop value 5 in the range, adding 2+3+4+5 instead of stopping before 5.
- Why it failed: Partial mistake: the student added 5 into the total (E1-like) but still wrote k = 4. The agent assumes a misconception is applied consistently everywhere, so no single switch reproduces `14 4`.

### T06 (true: E6, predicted: unsure)
```python
points = 5
for item in range(4, 8):
    points += item
print(points)
```
- Student answer: `'9'`
- Real output: `'27'`
- My note: [DISGUISED] The student believes the loop body executes only once and adds only the first loop value to the initial total.
- Why it failed: Genuinely ambiguous evidence: 'the loop body runs once' (E6: 5 + 4) and '+= always adds 1' (M1: 5 + 1 + 1 + 1 + 1) both give 9, so the agent abstains and asks a deciding question.

### T11 (true: E1, predicted: unsure)
```python
for x in range(1, 3):
    for y in range(2):
        print(x, y, end=" | ")
```
- Student answer: `'1 0 | 1 1 | 2 0 | 2 1 | 3 0 | 3 1 |'`
- Real output: `'1 0 | 1 1 | 2 0 | 2 1 | '`
- My note: [PARTIAL] The student includes the endpoint for the outer range but correctly handles the inner range, suggesting inconsistent application of E1.
- Why it failed: Partial mistake: the end value is included for the outer loop only. The E1 switch changes every range() in the program, so it predicts the inner loop changes too.

### T13 (true: M1, predicted: unsure)
```python
score = 10
for bonus in [3, 5, 2]:
    score += bonus
print(score)
```
- Student answer: `'13'`
- Real output: `'20'`
- My note: [CLEAN] The student interprets every += operation as increasing the variable by exactly one, regardless of the right-hand operand.
- Why it failed: Genuinely ambiguous: E6 (10 + 3) and M1 (10 + 1 + 1 + 1) both give 13, so the agent abstains.

### T14 (true: M2, predicted: unsure)
```python
result = 0
for text in ["A", "B", "C"]:
    result = text
print(result)
```
- Student answer: `'ABC'`
- Real output: `'C'`
- My note: [CLEAN] The student believes assigning a new value inside a loop accumulates or concatenates it with the previous value instead of replacing it.
- Why it failed: Implementation gap: the M2 switch ('= adds to the old value') only works on numbers. The student applied the same belief to strings ('A' + 'B' + 'C'), which the switch does not model.

### T19 (true: M2, predicted: unsure)
```python
items = []
for letter in ["x", "y", "z"]:
    items = [letter]
print(items)
```
- Student answer: `"['x', 'y', 'z']"`
- Real output: `"['z']"`
- My note: [COMBO] The student believes repeated assignment to a list accumulates elements rather than replacing the previous list, with M2 as the main misunderstanding.
- Why it failed: Implementation gap: same as T14, but with lists. M2 is only simulated for numbers.

### T27 (true: H3, predicted: unsure)
```python
x = 0
while x < 4:
    x += 1
    if x == 2:
        continue
    print(x, end=" ")
print("done")
```
- Student answer: `'1\ndone'`
- Real output: `'1 3 4 done'`
- My note: [CLEAN] The student treats continue as terminating the entire loop instead of skipping the remaining statements in the current iteration.
- Why it failed: Genuinely ambiguous: E6 (body runs once) and H3 (continue ends the loop) both print `1` then `done`.

### T28 (true: unsure, predicted: E6)
```python
nums = [2, 4, 6, 8]
for value in nums:
    if value == 4:
        nums.remove(value)
print(nums)
```
- Student answer: `'[2, 4, 6, 8]'`
- Real output: `'[2, 6, 8]'`
- My note: [CLEAN] The student assumes removing an element does not affect the list being iterated over and predicts that the original list remains unchanged. [Reviewed: relabelled H4 -> unsure because 'remove does not change the list' is not a listed misconception.]
- Why it failed: Confident but wrong. The student's belief ('remove() doesn't change the list') is not in the catalogue, but E6 happens to give exactly the same output: if the body ran once, nothing would be removed. The agent can only see the answer, not the reason, so a coincidental match looks like evidence.

### T29 (true: unsure, predicted: E6)
```python
x = 2
while x < 5:
    print(x, end=" ")
    x += 2
print("end")
```
- Student answer: `'2\nend'`
- Real output: `'2 4 end'`
- My note: [CLEAN] The student assumes the while condition is checked continuously during a turn and that becoming false after incrementing immediately cancels the remaining iteration behaviour, rather than waiting for the next condition check. [Reviewed: relabelled H5 -> unsure because H5 does not change this program's output; cause unclear.]
- Why it failed: Confident but debatable. During review the label was set to 'unsure' because H5 does not fit. The agent says E6 ('body runs once'), which reproduces `2 end` exactly and is a plausible explanation; arguably the agent is right and the label is too cautious. The label is kept, as decided before running the agent.

### T31 (true: H7, predicted: unsure)
```python
for outer in range(3):
    for inner in range(3):
        if inner == 1:
            break
        print(outer, inner)
print("finished")
```
- Student answer: `'0 0\nfinished'`
- Real output: `'0 0\n1 0\n2 0\nfinished'`
- My note: [DISGUISED] The student believes break inside the inner loop terminates the outer loop as well.
- Why it failed: Genuinely ambiguous: E6, M3 and H7 all print `0 0` then `finished` for this program, so the agent abstains.
