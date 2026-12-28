"""
A small, safe interpreter for beginner loop programs.

It runs only the parts of Python we need (variables, arithmetic, print,
for/while loops, if, break, continue, lists), and never calls exec/eval.

The key idea: the interpreter can be switched into a "misconception mode".
In that mode it runs the code the way a student with that misunderstanding
*believes* Python works. If the student's predicted output matches the output
of one of these modes, that misconception is a likely explanation.
"""

import ast
import operator


class UnsupportedCode(Exception):
    pass


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


class _BreakAll(Exception):
    """H7: a break that (in the student's mind) leaves every loop."""


MAX_STEPS = 20_000
MAX_OUTPUT_CHARS = 20_000

BIN_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

COMPARE_OPS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Lt: operator.lt,
    ast.LtE: operator.le,
    ast.Gt: operator.gt,
    ast.GtE: operator.ge,
    ast.In: lambda a, b: a in b,
    ast.NotIn: lambda a, b: a not in b,
}

SAFE_FUNCTIONS = {
    "len": len,
    "str": str,
    "int": int,
    "abs": abs,
    "sum": sum,
    "min": min,
    "max": max,
    "list": list,
}

SAFE_METHODS = {
    list: {"append", "remove", "pop", "insert"},
    str: {"lower", "upper", "strip"},
}

ALLOWED_VALUE_TYPES = (int, float, str, bool, list, type(None))


class Interpreter:
    """
    misconception: None for normal Python, or one label (E1 ... H4) to run
    the code the way a student with that misunderstanding expects.
    """

    def __init__(self, misconception=None, trace=False):
        self.mode = misconception
        # When trace=True, every step is recorded for the beginner walkthrough.
        self.trace = [] if trace else None
        self.variables = {}
        self.output = []
        self.steps = 0
        self.loop_depth = 0
        # Names that existed when the innermost loop started (used by M2).
        self.names_before_loop = [set()]
        # Values of variables when the innermost loop started (used by M7).
        self.values_before_loop = [{}]
        # Turn number of every loop that is running (used by M8).
        self.iteration_stack = []
        # Prints inside loops waiting to be shown (used by M6).
        self.pending_prints = {}
        # Loop nodes that have already run once (used by M3).
        self.finished_inner_loops = set()
        # Source nodes where the misconception mode changed behaviour.
        self.triggered = []

    # ------------------------------------------------------------ helpers

    def _tick(self):
        self.steps += 1
        if self.steps > MAX_STEPS:
            raise UnsupportedCode("The code runs for too long (possible infinite loop).")

    def _trigger(self, node):
        self.triggered.append(node)

    def _log(self, *event):
        if self.trace is not None and len(self.trace) < 300:
            self.trace.append(event)

    def run(self, code):
        tree = ast.parse(code)
        self._run_block(tree.body)
        text = "".join(self.output)
        if text.endswith("\n"):
            text = text[:-1]
        return text

    # --------------------------------------------------------- statements

    def _run_block(self, statements):
        index = 0
        while index < len(statements):
            statement = statements[index]
            following = statements[index + 1] if index + 1 < len(statements) else None
            if (
                self.mode == "M5"
                and isinstance(statement, (ast.For, ast.While))
                and _is_print(following)
            ):
                # Student believes the print under the loop is part of the loop.
                self._trigger(following)
                self._run_statement(statement, extra_body=[following])
                index += 2
                continue
            self._run_statement(statement)
            index += 1

    def _run_statement(self, node, extra_body=None):
        self._tick()

        if isinstance(node, ast.Assign):
            self._assign(node)
        elif isinstance(node, ast.AugAssign):
            self._aug_assign(node)
        elif isinstance(node, ast.Expr):
            self._expression_statement(node)
        elif isinstance(node, ast.For):
            self._for(node, extra_body)
        elif isinstance(node, ast.While):
            self._while(node, extra_body)
        elif isinstance(node, ast.If):
            result = self._truthy(self._eval(node.test))
            self._log("if", ast.unparse(node.test), result)
            if result:
                self._run_block(node.body)
            else:
                self._run_block(node.orelse)
        elif isinstance(node, ast.Break):
            if self.mode == "H2":
                # Student believes break only skips the current iteration.
                self._trigger(node)
                raise _Continue()
            if self.mode == "H7" and self.loop_depth > 1:
                # Student believes break leaves every loop, not just the inner one.
                self._trigger(node)
                raise _BreakAll()
            self._log("break")
            raise _Break()
        elif isinstance(node, ast.Continue):
            if self.mode == "H3":
                # Student believes continue ends the whole loop.
                self._trigger(node)
                raise _Break()
            self._log("continue")
            raise _Continue()
        elif isinstance(node, ast.Pass):
            pass
        else:
            raise UnsupportedCode(
                f"'{type(node).__name__}' statements are not supported yet."
            )

    def _assign(self, node):
        if len(node.targets) != 1:
            raise UnsupportedCode("Only one assignment target is supported.")
        target = node.targets[0]
        value = self._eval(node.value)

        if (
            self.mode == "M7"
            and isinstance(target, ast.Name)
            and self.loop_depth > 0
            and target.id in self.values_before_loop[-1]
            and any(isinstance(n, ast.Name) and n.id == target.id
                    for n in ast.walk(node.value))
        ):
            # Student believes the variable is back at its starting value
            # on every turn (e.g. total = total + n).
            current = self.variables[target.id]
            self.variables[target.id] = self.values_before_loop[-1][target.id]
            reset_value = self._eval(node.value)
            self.variables[target.id] = current
            if reset_value != value:
                self._trigger(node)
            value = reset_value

        if (
            self.mode == "M2"
            and isinstance(target, ast.Name)
            and self.loop_depth > 0
            and target.id in self.names_before_loop[-1]
            and _is_number(self.variables.get(target.id))
            and _is_number(value)
        ):
            # Student believes "x = value" inside a loop adds to x.
            self._trigger(node)
            value = self.variables[target.id] + value

        self._store(target, value)
        if isinstance(target, ast.Name):
            self._log("set", ast.unparse(node), target.id, value)

    def _aug_assign(self, node):
        if not isinstance(node.target, ast.Name):
            raise UnsupportedCode("Only simple variables can use +=, -= and so on.")
        name = node.target.id
        if name not in self.variables:
            raise UnsupportedCode(f"Variable '{name}' is used before it is set.")
        operation = BIN_OPS.get(type(node.op))
        if operation is None:
            raise UnsupportedCode("This operator is not supported.")

        amount = self._eval(node.value)

        if (
            self.mode == "M1"
            and isinstance(node.op, ast.Add)
            and _is_number(amount)
            and amount != 1
        ):
            # Student believes "count += x" always adds 1.
            self._trigger(node)
            amount = 1

        base = self.variables[name]
        if (
            self.mode == "M7"
            and self.loop_depth > 0
            and name in self.values_before_loop[-1]
            and _is_number(self.values_before_loop[-1][name])
        ):
            # Student believes the variable goes back to its starting value
            # at the start of every turn.
            if self.values_before_loop[-1][name] != base:
                self._trigger(node)
            base = self.values_before_loop[-1][name]

        self.variables[name] = _check_value(operation(base, amount))
        self._log("set", ast.unparse(node), name, self.variables[name])

    def _store(self, target, value):
        if isinstance(target, ast.Name):
            self.variables[target.id] = value
        elif isinstance(target, ast.Subscript):
            container = self._eval(target.value)
            index = self._eval(target.slice)
            if not isinstance(container, list):
                raise UnsupportedCode("Only list items can be assigned.")
            container[index] = value
        else:
            raise UnsupportedCode("This kind of assignment is not supported.")

    def _expression_statement(self, node):
        call = node.value
        if not isinstance(call, ast.Call):
            raise UnsupportedCode("Only print() and method calls can stand alone.")
        if isinstance(call.func, ast.Name) and call.func.id == "print":
            self._print(call)
        else:
            self._eval(call)

    def _print(self, call):
        sep, end = " ", "\n"
        for keyword in call.keywords:
            value = self._eval(keyword.value)
            if keyword.arg == "sep" and isinstance(value, str):
                sep = value
            elif keyword.arg == "end" and isinstance(value, str):
                end = value
            else:
                raise UnsupportedCode("Only sep= and end= are supported in print().")
        values = [self._eval(arg) for arg in call.args]
        text = sep.join(str(v) for v in values) + end
        if self.mode == "M6" and self.loop_depth > 0:
            # Student believes a print inside a loop only shows the final value.
            if id(call) in self.pending_prints:
                self._trigger(call)
            self.pending_prints[id(call)] = text
            return
        self.output.append(text)
        if self.trace is not None:
            used = {n.id for a in call.args for n in ast.walk(a) if isinstance(n, ast.Name)}
            snapshot = {k: v for k, v in self.variables.items() if k in used}
            turn = self.iteration_stack[-1] + 1 if self.iteration_stack else None
            self._log("print", text.rstrip("\n"), ast.unparse(call), snapshot, turn,
                      end == "\n" and "\n" not in text[:-1])
        if sum(len(part) for part in self.output) > MAX_OUTPUT_CHARS:
            raise UnsupportedCode("The code prints too much.")

    # ------------------------------------------------------------- loops

    def _enter_loop(self):
        self.loop_depth += 1
        self.names_before_loop.append(set(self.variables))
        self.values_before_loop.append(dict(self.variables))
        self.iteration_stack.append(0)

    def _exit_loop(self):
        self.loop_depth -= 1
        self.names_before_loop.pop()
        self.values_before_loop.pop()
        self.iteration_stack.pop()
        if self.loop_depth == 0 and self.pending_prints:
            self.output.extend(self.pending_prints.values())
            self.pending_prints = {}

    def _skip_as_inner_loop(self, node):
        """M3: the student thinks an inner loop runs only the first time."""
        if self.mode != "M3" or self.loop_depth == 0:
            return False
        if id(node) in self.finished_inner_loops:
            self._trigger(node)
            return True
        self.finished_inner_loops.add(id(node))
        return False

    def _for(self, node, extra_body=None):
        if node.orelse:
            raise UnsupportedCode("for ... else is not supported.")
        if not isinstance(node.target, ast.Name):
            raise UnsupportedCode("Only a single loop variable is supported.")
        if self._skip_as_inner_loop(node):
            return

        body = node.body + (extra_body or [])
        items = self._loop_items(node.iter)
        name = node.target.id

        if self.mode == "M8" and self.iteration_stack:
            # Student believes nested loops move together, side by side:
            # on the outer loop's k-th turn the inner loop only gives its k-th value.
            k = self.iteration_stack[-1]
            all_items = list(items)
            items = all_items[k:k + 1]
            if items != all_items:
                self._trigger(node)

        self._enter_loop()
        try:
            for count, item in enumerate(items):
                self._tick()
                if self.mode == "E6" and count >= 1:
                    # Student believes the loop body only runs once.
                    self._trigger(node)
                    break
                self.iteration_stack[-1] = count
                self.variables[name] = item
                self._log("turn", f"for {name} in {ast.unparse(node.iter)}", name, item, count)
                try:
                    self._run_block(body)
                except _Continue:
                    continue
                except _Break:
                    break
                except _BreakAll:
                    if self.loop_depth > 1:
                        raise
                    break
        finally:
            self._exit_loop()
        self._log("end_for", f"for {name} in {ast.unparse(node.iter)}")

        if self.mode == "M4":
            self._loop_variable_holds_total(node)

    def _loop_items(self, iter_node):
        # range(...) calls get special handling for the range misconceptions.
        if (
            isinstance(iter_node, ast.Call)
            and isinstance(iter_node.func, ast.Name)
            and iter_node.func.id == "range"
        ):
            return self._range(iter_node)

        iterable = self._eval(iter_node)
        if isinstance(iterable, list):
            if self.mode == "H4":
                # Student believes changing the list does not affect the loop.
                return _SnapshotIterator(iterable, self, iter_node)
            return iterable  # real Python: iterates the live list
        if isinstance(iterable, str):
            if self.mode == "E7" and len(iterable) > 1:
                # Student believes the loop gets the whole string at once.
                self._trigger(iter_node)
                return [iterable]
            return iterable
        raise UnsupportedCode("Loops can only go over range(), a list or a string.")

    def _range(self, call):
        if call.keywords or not 1 <= len(call.args) <= 3:
            raise UnsupportedCode("range() needs 1 to 3 arguments.")
        args = [self._eval(a) for a in call.args]
        if not all(type(a) is int for a in args):
            raise UnsupportedCode("range() needs whole numbers.")

        if len(args) == 1:
            start, stop, step = 0, args[0], 1
        elif len(args) == 2:
            start, stop, step = args[0], args[1], 1
        else:
            start, stop, step = args
        if step == 0:
            raise UnsupportedCode("range() step cannot be zero.")

        original = (start, stop, step)

        if self.mode == "E1":
            # Student believes the stop value is included.
            stop = stop + 1 if step > 0 else stop - 1
        elif self.mode == "E2" and len(args) >= 2:
            # Student ignores the start value.
            start = 0
        elif self.mode == "E3" and len(args) == 1:
            # Student believes range(n) counts 1 .. n.
            start, stop = 1, stop + 1
        elif self.mode == "E5":
            # Student believes range() stops one number earlier than it does.
            stop = stop - 1 if step > 0 else stop + 1
        elif self.mode == "E4" and len(args) == 3:
            # Student ignores the step value.
            step = 1 if stop >= start else -1

        if (start, stop, step) != original:
            self._trigger(call)

        values = range(start, stop, step)
        if len(values) > 5000:
            raise UnsupportedCode("The range is too large.")
        return values

    def _loop_variable_holds_total(self, node):
        """M4: after the loop, the student thinks the loop variable holds the total."""
        name = node.target.id
        for statement in ast.walk(node):
            if (
                isinstance(statement, ast.AugAssign)
                and isinstance(statement.op, ast.Add)
                and isinstance(statement.target, ast.Name)
                and statement.target.id != name
                and any(
                    isinstance(n, ast.Name) and n.id == name
                    for n in ast.walk(statement.value)
                )
                and name in self.variables
            ):
                total = self.variables.get(statement.target.id)
                if total != self.variables[name]:
                    self._trigger(statement)
                    self.variables[name] = total
                return

    def _while(self, node, extra_body=None):
        if node.orelse:
            raise UnsupportedCode("while ... else is not supported.")
        if self._skip_as_inner_loop(node):
            return

        body = node.body + (extra_body or [])
        count = 0
        self._enter_loop()
        try:
            while True:
                self._tick()
                condition = self._truthy(self._eval(node.test))
                if count == 0 and self.mode == "H1" and not condition:
                    # Student believes the body runs once before checking.
                    self._trigger(node)
                    condition = True
                self._log("check", ast.unparse(node.test), condition)
                if not condition:
                    break
                if self.mode == "E6" and count >= 1:
                    # Student believes the loop body only runs once.
                    self._trigger(node)
                    break
                self.iteration_stack[-1] = count
                count += 1
                try:
                    if self.mode == "H5":
                        if self._run_body_stopping_early(node, body):
                            break
                    else:
                        self._run_block(body)
                except _Continue:
                    continue
                except _Break:
                    break
                except _BreakAll:
                    if self.loop_depth > 1:
                        raise
                    break
        finally:
            self._exit_loop()

    def _run_body_stopping_early(self, node, body):
        """H5: the student thinks the loop stops the instant its condition
        becomes false, even in the middle of the body."""
        for position, statement in enumerate(body):
            self._run_statement(statement)
            is_last = position == len(body) - 1
            if not is_last and not self._truthy(self._eval(node.test)):
                self._trigger(node)
                return True
        return False

    # --------------------------------------------------------- expressions

    def _truthy(self, value):
        return bool(value)

    def _eval(self, node):
        self._tick()

        if isinstance(node, ast.Constant):
            if isinstance(node.value, ALLOWED_VALUE_TYPES):
                return node.value
            raise UnsupportedCode("This kind of value is not supported.")

        if isinstance(node, ast.Name):
            if node.id in self.variables:
                return self.variables[node.id]
            if node.id in ("True", "False", "None"):
                return {"True": True, "False": False, "None": None}[node.id]
            raise UnsupportedCode(f"Variable '{node.id}' is used before it is set.")

        if isinstance(node, ast.List):
            return [self._eval(e) for e in node.elts]

        if isinstance(node, ast.BinOp):
            operation = BIN_OPS.get(type(node.op))
            if operation is None:
                raise UnsupportedCode("This operator is not supported.")
            left, right = self._eval(node.left), self._eval(node.right)
            if isinstance(node.op, ast.Pow) and _is_number(right) and abs(right) > 100:
                raise UnsupportedCode("The power is too large.")
            if isinstance(node.op, ast.Mult) and (
                isinstance(left, (str, list)) or isinstance(right, (str, list))
            ):
                count = right if isinstance(left, (str, list)) else left
                if _is_number(count) and count > 1000:
                    raise UnsupportedCode("The repetition is too large.")
            return _check_value(operation(left, right))

        if isinstance(node, ast.UnaryOp):
            value = self._eval(node.operand)
            if isinstance(node.op, ast.USub):
                return -value
            if isinstance(node.op, ast.UAdd):
                return +value
            if isinstance(node.op, ast.Not):
                return not value
            raise UnsupportedCode("This operator is not supported.")

        if isinstance(node, ast.BoolOp):
            if isinstance(node.op, ast.And):
                result = True
                for value_node in node.values:
                    result = self._eval(value_node)
                    if not result:
                        return result
                return result
            result = False
            for value_node in node.values:
                result = self._eval(value_node)
                if result:
                    return result
            return result

        if isinstance(node, ast.Compare):
            left = self._eval(node.left)
            for op, right_node in zip(node.ops, node.comparators):
                right = self._eval(right_node)
                op_type = type(op)
                if (
                    self.mode == "H6"
                    and op_type in (ast.Lt, ast.Gt)
                    and _is_number(left) and _is_number(right)
                ):
                    # Student treats < like <= (and > like >=).
                    if left == right:
                        self._trigger(node)
                    op_type = ast.LtE if op_type is ast.Lt else ast.GtE
                operation = COMPARE_OPS.get(op_type)
                if operation is None:
                    raise UnsupportedCode("This comparison is not supported.")
                if not operation(left, right):
                    return False
                left = right
            return True

        if isinstance(node, ast.Subscript):
            container = self._eval(node.value)
            if isinstance(node.slice, ast.Slice):
                raise UnsupportedCode("Slices are not supported.")
            index = self._eval(node.slice)
            return container[index]

        if isinstance(node, ast.JoinedStr):
            parts = []
            for value in node.values:
                if isinstance(value, ast.Constant):
                    parts.append(str(value.value))
                elif isinstance(value, ast.FormattedValue) and value.format_spec is None:
                    parts.append(str(self._eval(value.value)))
                else:
                    raise UnsupportedCode("This f-string format is not supported.")
            return "".join(parts)

        if isinstance(node, ast.Call):
            return self._call(node)

        raise UnsupportedCode(f"'{type(node).__name__}' is not supported yet.")

    def _call(self, node):
        if node.keywords:
            raise UnsupportedCode("Keyword arguments are not supported here.")
        args = [self._eval(a) for a in node.args]

        if isinstance(node.func, ast.Name):
            if node.func.id == "range":
                return list(self._range(node))
            function = SAFE_FUNCTIONS.get(node.func.id)
            if function is None:
                raise UnsupportedCode(f"The function '{node.func.id}' is not supported.")
            return _check_value(function(*args))

        if isinstance(node.func, ast.Attribute):
            obj = self._eval(node.func.value)
            method = node.func.attr
            allowed = SAFE_METHODS.get(type(obj), set())
            if method not in allowed:
                raise UnsupportedCode(f"The method '.{method}()' is not supported.")
            return getattr(obj, method)(*args)

        raise UnsupportedCode("This kind of function call is not supported.")


class _SnapshotIterator:
    """H4: loops over a copy of the list, so removals don't shift the loop.

    (Whether this actually changed anything is decided later by comparing
    the output with normal Python.)
    """

    def __init__(self, live_list, interpreter, node):
        self.copy = list(live_list)
        interpreter._trigger(node)

    def __iter__(self):
        return iter(self.copy)


def _is_print(node):
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Name)
        and node.value.func.id == "print"
    )


def _is_number(value):
    return type(value) in (int, float)


def _check_value(value):
    if isinstance(value, (str, list)) and len(value) > 10_000:
        raise UnsupportedCode("A value got too large.")
    if isinstance(value, int) and not isinstance(value, bool) and abs(value) > 10**18:
        raise UnsupportedCode("A number got too large.")
    return value


def trace_program(code):
    """Run code normally and return (output, list of step events)."""
    interpreter = Interpreter(trace=True)
    output = interpreter.run(code)
    return output, interpreter.trace


def run_program(code, misconception=None):
    """Run code normally (misconception=None) or in a misconception mode.

    Returns (output_text, triggered_nodes).
    """
    interpreter = Interpreter(misconception)
    output = interpreter.run(code)
    return output, interpreter.triggered
