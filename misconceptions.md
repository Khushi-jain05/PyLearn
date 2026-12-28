
# Python Loops: Common Misconceptions

## EASY: Simple For Loops and range()

### E1. Including the ending value of range()
- **Student thinks:** The ending number in range() is also printed.
- **Example code:**
  for i in range(3):
      print(i)
- **Correct output:**
  0
  1
  2
- **Student would write:**
  0
  1
  2
  3
- **Actual misunderstanding:** Student does not understand that range() excludes its ending value.

### E2. Ignoring the starting value of range()
- **Student thinks:** range(1, 4) starts counting from 0 instead of 1.
- **Example code:**
  for i in range(1, 4):
      print(i)
- **Correct output:**
  1
  2
  3
- **Student would write:**
  0
  1
  2
  3
- **Actual misunderstanding:** Student ignores the first argument of range(start, stop).

### E3. Thinking range(n) starts from 1
- **Student thinks:** range(4) produces 1, 2, 3, 4 instead of 0, 1, 2, 3.
- **Example code:**
  for i in range(4):
      print(i)
- **Correct output:**
  0
  1
  2
  3
- **Student would write:**
  1
  2
  3
  4
- **Actual misunderstanding:** Student believes Python counting starts from 1 by default.

### E4. Ignoring the step value in range()
- **Student thinks:** The third argument of range() is ignored.
- **Example code:**
  for i in range(0, 6, 2):
      print(i)
- **Correct output:**
  0
  2
  4
- **Student would write:**
  0
  1
  2
  3
  4
  5
- **Actual misunderstanding:** Student does not understand that the third argument controls the increment between iterations.

---

## MEDIUM: Counters, Running Totals and Nested Loops

### M1. Confusing counter increments
- **Student thinks:** count += i increases the counter by 1 instead of adding the current loop variable.
- **Example code:**
  count = 0
  for i in range(1, 4):
      count += i
  print(count)
- **Correct output:**
  6
- **Student would write:**
  3
- **Actual misunderstanding:** Student thinks the counter increases by one during every iteration, ignoring the value of i.

### M2. Confusing assignment with accumulation
- **Student thinks:** Assigning a new value using = adds it to the previous value.
- **Example code:**
  total = 0
  for i in range(1, 4):
      total = i
  print(total)
- **Correct output:**
  3
- **Student would write:**
  6
- **Actual misunderstanding:** Student confuses assignment (=) with addition assignment (+=).

### M3. Misunderstanding nested loop execution
- **Student thinks:** The inner loop runs only once for the entire outer loop.
- **Example code:**
  for i in range(2):
      for j in range(2):
          print(i, j)
- **Correct output:**
  0 0
  0 1
  1 0
  1 1
- **Student would write:**
  0 0
  0 1
- **Actual misunderstanding:** Student does not understand that the inner loop executes completely for every outer loop iteration.

### M4. Confusing the loop variable with the running total
- **Student thinks:** The loop variable stores the accumulated sum.
- **Example code:**
  total = 0
  for i in range(1, 4):
      total += i
  print(i)
- **Correct output:**
  3
- **Student would write:**
  6
- **Actual misunderstanding:** Student confuses the current loop variable with the separate accumulator variable.

---

## HARD: While Loops, break, continue and List Modification

### H1. Misunderstanding the initial while condition
- **Student thinks:** A while loop executes at least once even if its condition is initially false.
- **Example code:**
  count = 5
  while count < 3:
      print(count)
      count += 1
  print("Done")
- **Correct output:**
  Done
- **Student would write:**
  5
  Done
- **Actual misunderstanding:** Student thinks a while loop executes before checking its condition.

### H2. Misunderstanding break
- **Student thinks:** break skips only the current iteration instead of terminating the entire loop.
- **Example code:**
  for i in range(5):
      if i == 2:
          break
      print(i)
- **Correct output:**
  0
  1
- **Student would write:**
  0
  1
  3
  4
- **Actual misunderstanding:** Student confuses break with continue.

### H3. Misunderstanding continue
- **Student thinks:** continue terminates the entire loop instead of skipping the current iteration.
- **Example code:**
  for i in range(4):
      if i == 2:
          continue
      print(i)
- **Correct output:**
  0
  1
  3
- **Student would write:**
  0
  1
- **Actual misunderstanding:** Student thinks continue stops the loop rather than moving to the next iteration.

### H4. Modifying a list while looping
- **Student thinks:** Removing an element from a list during iteration does not affect which elements are visited next.
- **Example code:**
  numbers = [1, 2, 2, 2]
  for n in numbers:
      if n == 2:
          numbers.remove(n)
  print(numbers)
- **Correct output:**
  [1, 2]
- **Student would write:**
  [1]
- **Actual misunderstanding:** Student does not realise that removing an element shifts the remaining elements and can cause the loop to skip an element.

---

## SPECIAL LABEL: unsure

Use the unsure label when:

1. The student's answer is blank or random.
2. The student's answer is already correct.
3. The answer does not match any known misconception.
4. More than one misconception could explain the answer.
5. There is insufficient evidence to identify the student's actual misunderstanding.

**Agent behaviour:** The agent should say "I'm not sure" instead of confidently guessing.

---

## IMPLEMENTATION NOTE

This catalogue describes the intended misconceptions. It does not mean the agent can detect every misconception yet.

Each rule must be implemented in the detection code and tested separately.

The held-out evaluation examples must remain separate from this catalogue and must not be used to configure the agent.
