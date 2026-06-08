class Stack:
    # good old stack, nothing fancy
    def __init__(self, max_capacity):
        self.guts = []
        self.cap = max_capacity

    def push(self, item):
        if len(self.guts) >= self.cap:
            raise Exception("Stack Overflow")
        self.guts.append(item)

    def pop(self):
        if not self.guts:
            raise Exception("Stack Underflow")
        return self.guts.pop()

    def peek(self):
        if not self.guts:
            raise Exception("Stack Underflow")
        return self.guts[-1]

    def is_empty(self):
        return len(self.guts) == 0

    def is_full(self):
        return len(self.guts) >= self.cap

    def size(self):
        return len(self.guts)


# helper stuff

def is_operator(ch):
    return ch in ('+', '-', '*', '/', '^')

def is_open_bracket(ch):
    return ch in ('(', '[', '{')

def is_close_bracket(ch):
    return ch in (')', ']', '}')

def bracket_pair(ch):
    # returns the matching partner
    pairs = [('(', ')'), ('[', ']'), ('{', '}')]
    for left, right in pairs:
        if ch == left:
            return right
        if ch == right:
            return left
    return None

def precedence(op):
    if op == '^':
        return 4
    if op in ('*', '/'):
        return 3
    if op in ('+', '-'):
        return 2
    return 0

def is_right_assoc(op):
    # ^ is the sneaky one, goes right to left
    return op == '^'


def tokenize(expr):
    # breaks expression into tokens, handles multi-char operands
    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch == ' ':
            i += 1
            continue
        if is_operator(ch) or is_open_bracket(ch) or is_close_bracket(ch):
            tokens.append(ch)
            i += 1
        else:
            # gobble up a multi-char operand
            chunk = ''
            while i < len(expr) and not is_operator(expr[i]) and not is_open_bracket(expr[i]) and not is_close_bracket(expr[i]) and expr[i] != ' ':
                chunk += expr[i]
                i += 1
            tokens.append(chunk)
    return tokens


def validate(expr):
    if not expr.strip():
        return "Error: Empty expression"
    s = Stack(len(expr))
    for ch in expr:
        if is_open_bracket(ch):
            s.push(ch)
        elif is_close_bracket(ch):
            if s.is_empty():
                return "Invalid Expression"
            top_guy = s.pop()
            if bracket_pair(top_guy) != ch:
                return "Invalid Expression"
    if not s.is_empty():
        return "Invalid Expression"
    return "Valid Expression"


def infix_to_postfix(expr):
    if not expr.strip():
        return "Error: Empty expression"
    tokens = tokenize(expr)
    output = []
    ops = Stack(len(tokens))

    for token in tokens:
        if is_open_bracket(token):
            ops.push(token)
        elif is_close_bracket(token):
            # pop until we hit the matching open bracket
            matching_open = bracket_pair(token)
            while not ops.is_empty() and ops.peek() != matching_open:
                output.append(ops.pop())
            if not ops.is_empty():
                ops.pop()  # toss the open bracket
        elif is_operator(token):
            while (not ops.is_empty()
                   and not is_open_bracket(ops.peek())
                   and is_operator(ops.peek())
                   and (precedence(ops.peek()) > precedence(token)
                        or (precedence(ops.peek()) == precedence(token) and not is_right_assoc(token)))):
                output.append(ops.pop())
            ops.push(token)
        else:
            # it's an operand, just shove it to output
            output.append(token)

    while not ops.is_empty():
        output.append(ops.pop())

    return "Postfix Expression:\n" + ''.join(output)


def infix_to_prefix(expr):
    if not expr.strip():
        return "Error: Empty expression"
    tokens = tokenize(expr)

    # reverse the tokens and flip brackets
    tokens.reverse()
    flipped = []
    for t in tokens:
        if is_open_bracket(t):
            flipped.append(bracket_pair(t))
        elif is_close_bracket(t):
            flipped.append(bracket_pair(t))
        else:
            flipped.append(t)

    # now run a modified postfix algo (right-assoc becomes left and vice versa for this pass)
    output = []
    ops = Stack(len(flipped))

    for token in flipped:
        if is_open_bracket(token):
            ops.push(token)
        elif is_close_bracket(token):
            matching_open = bracket_pair(token)
            while not ops.is_empty() and ops.peek() != matching_open:
                output.append(ops.pop())
            if not ops.is_empty():
                ops.pop()
        elif is_operator(token):
            # for prefix: flip the associativity logic
            while (not ops.is_empty()
                   and not is_open_bracket(ops.peek())
                   and is_operator(ops.peek())
                   and (precedence(ops.peek()) > precedence(token)
                        or (precedence(ops.peek()) == precedence(token) and is_right_assoc(token)))):
                output.append(ops.pop())
            ops.push(token)
        else:
            output.append(token)

    while not ops.is_empty():
        output.append(ops.pop())

    # reverse the output to get prefix
    output.reverse()
    return "Prefix Expression:\n" + ''.join(output)


def tokenize_postfix(expr):
    # two modes: if there are spaces, they separate multi-digit numbers
    # if no spaces at all, every char stands on its own
    has_spaces = ' ' in expr
    tokens = []
    i = 0
    while i < len(expr):
        ch = expr[i]
        if ch == ' ':
            i += 1
            continue
        if is_operator(ch):
            tokens.append(ch)
            i += 1
        elif has_spaces:
            # gobble consecutive non-space, non-operator chars as one number
            chunk = ''
            while i < len(expr) and expr[i] != ' ' and not is_operator(expr[i]):
                chunk += expr[i]
                i += 1
            tokens.append(chunk)
        else:
            # no spaces means each char is its own token
            tokens.append(ch)
            i += 1
    return tokens


def evaluate_postfix(expr):
    if not expr.strip():
        return "Error: Empty expression"
    tokens = tokenize_postfix(expr)
    nums = Stack(len(tokens))

    for token in tokens:
        if is_operator(token):
            # need two operands
            if nums.size() < 2:
                return "Error: Invalid postfix expression"
            right = nums.pop()
            left = nums.pop()
            if token == '+':
                result = left + right
            elif token == '-':
                result = left - right
            elif token == '*':
                result = left * right
            elif token == '/':
                if right == 0:
                    return "Error: Division by zero"
                result = left / right
            elif token == '^':
                result = left ** right
            else:
                return "Error: Invalid postfix expression"
            # keep it as int if it's a whole number
            if isinstance(result, float) and result == int(result):
                result = int(result)
            nums.push(result)
        else:
            # try to parse as number
            try:
                val = int(token)
            except ValueError:
                try:
                    val = float(token)
                except ValueError:
                    return "Error: Invalid postfix expression"
            nums.push(val)

    if nums.size() != 1:
        return "Error: Invalid postfix expression"

    answer = nums.pop()
    if isinstance(answer, float) and answer == int(answer):
        answer = int(answer)
    return "Postfix Evaluation Result:\n" + str(answer)


def simplify(expr):
    if not expr.strip():
        return "Error: Empty expression"

    tokens = tokenize(expr)

    def find_matches(toks):
        n = len(toks)
        match = [None] * n
        stk = Stack(n)
        for idx in range(n):
            if is_open_bracket(toks[idx]):
                stk.push(idx)
            elif is_close_bracket(toks[idx]):
                if not stk.is_empty():
                    partner = stk.pop()
                    match[partner] = idx
                    match[idx] = partner
        return match

    def depth_of(pos):
        # how deep is this position in terms of bracket nesting
        d = 0
        for idx in range(pos):
            if is_open_bracket(tokens[idx]):
                d += 1
            elif is_close_bracket(tokens[idx]):
                d -= 1
        return d

    def parent_bracket(i, j, match):
        # find the immediately enclosing bracket pair for (i, j)
        # go left from i to find an unmatched open bracket
        d = 0
        for k in range(i - 1, -1, -1):
            if is_close_bracket(tokens[k]):
                d += 1
            elif is_open_bracket(tokens[k]):
                if d == 0:
                    return (k, match[k])
                d -= 1
        return None

    def top_level_ops_between(start, end):
        ops = []
        d = 0
        for idx in range(start, end):
            if is_open_bracket(tokens[idx]):
                d += 1
            elif is_close_bracket(tokens[idx]):
                d -= 1
            elif is_operator(tokens[idx]) and d == 0:
                ops.append(tokens[idx])
        return ops

    changed = True
    while changed:
        changed = False
        n = len(tokens)
        match = find_matches(tokens)

        # collect all bracket pairs with their depth, sort by depth (innermost first)
        pairs = []
        for i in range(n):
            if is_open_bracket(tokens[i]) and match[i] is not None:
                d = depth_of(i)
                pairs.append((d, i, match[i]))

        # sort by depth descending (process innermost first)
        pairs.sort(key=lambda x: -x[0])

        for _, i, j in pairs:
            inner = tokens[i+1:j]

            # rule 1: single operand in brackets → remove only if these brackets
            # are the ENTIRE expression (nothing outside them)
            if (len(inner) == 1
                    and not is_operator(inner[0])
                    and not is_open_bracket(inner[0])
                    and not is_close_bracket(inner[0])
                    and i == 0 and j == n - 1):
                tokens = tokens[:i] + inner + tokens[j+1:]
                changed = True
                break

            # rule 2: empty brackets
            if len(inner) == 0:
                tokens = tokens[:i] + tokens[j+1:]
                changed = True
                break

            # rule 3: double nesting — content is a single bracketed group
            if len(inner) >= 2 and is_open_bracket(inner[0]) and is_close_bracket(inner[-1]):
                inner_m = find_matches(inner)
                if inner_m[0] == len(inner) - 1:
                    tokens = tokens[:i] + inner + tokens[j+1:]
                    changed = True
                    break

            # rule 4: brackets that just duplicate the grouping already provided by
            # a parent bracket — only when inner ops have the SAME precedence as
            # the adjacent operator and associativity makes them safe to drop
            inner_top_ops = top_level_ops_between(i+1, j)
            if len(inner_top_ops) == 0:
                continue

            min_inner_prec = 99
            for op in inner_top_ops:
                if precedence(op) < min_inner_prec:
                    min_inner_prec = precedence(op)

            right_op = None
            if j + 1 < n and is_operator(tokens[j + 1]):
                right_op = tokens[j + 1]

            left_op = None
            if i - 1 >= 0 and is_operator(tokens[i - 1]):
                left_op = tokens[i - 1]

            parent = parent_bracket(i, j, match)

            # no parent means top-level — don't remove brackets with operators
            if parent is None:
                continue

            can_remove = False

            # on the left of same-prec left-assoc operator
            if (right_op is not None
                    and left_op is None
                    and precedence(right_op) == min_inner_prec
                    and not is_right_assoc(right_op)):
                can_remove = True

            # on the right of same-prec left-assoc operator (only + and *)
            if (left_op is not None
                    and right_op is None
                    and precedence(left_op) == min_inner_prec
                    and not is_right_assoc(left_op)
                    and left_op not in ('-', '/')):
                can_remove = True

            # between two same-prec operators
            if (left_op is not None
                    and right_op is not None
                    and precedence(left_op) == min_inner_prec
                    and precedence(right_op) == min_inner_prec
                    and not is_right_assoc(left_op)
                    and not is_right_assoc(right_op)
                    and left_op not in ('-', '/')):
                can_remove = True

            if can_remove:
                tokens = tokens[:i] + inner + tokens[j+1:]
                changed = True
                break

    return "Simplified Expression:\n" + ''.join(tokens)


def handle_line(line):
    # split on the first :: only
    separator = '::'
    idx = line.find(separator)
    if idx == -1:
        return "Error: Unknown command"

    command = line[:idx].strip()
    expression = line[idx + len(separator):]

    if command == 'validate':
        return validate(expression)
    elif command == 'infixToPostfix':
        return infix_to_postfix(expression)
    elif command == 'infixToPrefix':
        return infix_to_prefix(expression)
    elif command == 'evaluatePostfix':
        return evaluate_postfix(expression)
    elif command == 'simplify':
        return simplify(expression)
    else:
        return "Error: Unknown command"


def main():
    try:
        with open('inputPS4.txt', 'r') as f:
            lines = f.readlines()
    except FileNotFoundError:
        print("inputPS4.txt not found, bailing out")
        return

    results = []
    for line in lines:
        line = line.strip()
        if not line:
            continue
        try:
            result = handle_line(line)
            results.append(result)
        except Exception as e:
            results.append(str(e))

    output_text = '\n\n'.join(results) + '\n'

    with open('outputPS4.txt', 'w') as f:
        f.write(output_text)


if __name__ == '__main__':
    main()


# ─────────────────────────────────────────────
# RUNTIME ANALYSIS
# ─────────────────────────────────────────────
# validate(n):
#   Time:  O(n) — single pass through every character, each push/pop is O(1)
#   Space: O(n) — worst case all brackets get pushed onto the stack
#
# infixToPostfix(n):
#   Time:  O(n) — each token is pushed and popped at most once
#   Space: O(n) — operator stack and output list can hold up to n elements
#
# infixToPrefix(n):
#   Time:  O(n) — reverse + postfix pass + reverse, each is O(n)
#   Space: O(n) — same as postfix, just with reversed lists
#
# evaluatePostfix(n):
#   Time:  O(n) — one pass through all tokens, arithmetic ops are O(1)
#   Space: O(n) — operand stack grows up to n/2 in the worst case
#
# simplify(n):
#   Time:  O(n^2) — for each bracket pair we scan the inner contents, nested brackets can cause repeated scanning
#   Space: O(n) — stack for bracket matching plus arrays for bookkeeping
# ─────────────────────────────────────────────
