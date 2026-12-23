
import sys
import ast
import re
from pathlib import Path


# ATOI: converts decimal input (8-bit)
ATOI = (
    "[-]>[-]+[[-]>[-],[+[-----------"
    "[>[-]++++++[<------>-]<--<<"
    "[->>++++++++++<<]>>[-<<+>>]<+>]]]<]<"
)


# ITOA: prints a decimal number (8-bit)
ITOA = (
    ">>++++++++++<<[->+>-[>+>>]>[+[-<+>]>+>>]<<<<<<]"
    ">>[-]>>>++++++++++<[->-[>+>>]>[+[-<+>]>+>>]<<<<<]"
    ">[-]>>[>++++++[-<++++++++>]<.<<+>+>[-]]"
    "<[<[->-<]++++++[->++++++++<]>.[-]]"
    "<<++++++[-<++++++++>]<.[-]<<[-<+>]<"
)


# Copies a byte into temporary cells and prints it once.
# Preserves the original byte.
COPY_AND_PRINT = "[->+>+<<]>>[-<<+>>]<<>[.[-]]<"


def split_concat(text):
    parts = []
    current = []
    quoted = False
    escaped = False

    for char in text:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\" and quoted:
            current.append(char)
            escaped = True
        elif char == '"':
            quoted = not quoted
            current.append(char)
        elif char == ";" and not quoted:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)

    parts.append("".join(current).strip())
    return parts


def compile_brainlang(source):
    bf = []
    pointer = 0
    variables = {}

    # Each dynamic variable reserves 300 cells.
    # 100 bytes with two temporary cells per byte.
    next_buffer = 1000
    BUFFER_SIZE = 100
    COUNT_CELL = 900

    def move_to(target):
        nonlocal pointer

        difference = target - pointer

        if difference > 0:
            bf.append(">" * difference)
        elif difference < 0:
            bf.append("<" * (-difference))

        pointer = target

    def emit_text(value):
        move_to(1)
        bf.append("[-]")

        previous = 0

        for byte in str(value).encode("utf-8"):
            difference = (byte - previous) % 256

            if difference <= 128:
                bf.append("+" * difference)
            else:
                bf.append("-" * (256 - difference))

            bf.append(".")
            previous = byte

    def allocate_buffer(name, line_number):
        nonlocal next_buffer

        existing = variables.get(name)

        if isinstance(existing, dict):
            return existing["base"]

        if next_buffer + 299 >= 30000:
            raise SyntaxError(
                f"Error on line {line_number}: "
                "not enough memory for another variable"
            )

        base = next_buffer
        next_buffer += 300

        return base

    def get_value(expression, line_number):
        expression = expression.strip()

        # Static string length
        match = re.fullmatch(r"lenstr\((.*)\)", expression)

        if match:
            try:
                value = ast.literal_eval(match.group(1))
            except (ValueError, SyntaxError):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "invalid string in lenstr()"
                )

            if not isinstance(value, str):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "lenstr() requires a string"
                )

            return len(value)

        # Variable reference
        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if isinstance(value, dict):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "input() variables cannot be used as static values"
                )

            return value

        try:
            value = ast.literal_eval(expression)
        except (ValueError, SyntaxError):
            raise SyntaxError(
                f"Error on line {line_number}: invalid value"
            )

        if not isinstance(value, (str, int)) or isinstance(value, bool):
            raise SyntaxError(
                f"Error on line {line_number}: "
                "expected a string or integer"
            )

        return value

    def emit_runtime_variable(base):
        for i in range(BUFFER_SIZE):
            position = base + i * 3
            move_to(position)
            bf.append(COPY_AND_PRINT)

    def emit_runtime_length(base):
        # Reset the length counter.
        move_to(COUNT_CELL)
        bf.append("[-]")

        for i in range(BUFFER_SIZE):
            position = base + i * 3

            # Copy the character into temporary cells.
            move_to(position)
            bf.append("[->+>+<<]>>[-<<+>>]<<>")

            # Increment the counter if the character is nonzero.
            bf.append("[-")

            distance = COUNT_CELL - (position + 1)

            if distance > 0:
                bf.append(">" * distance)
            elif distance < 0:
                bf.append("<" * (-distance))

            bf.append("+")

            if distance > 0:
                bf.append("<" * distance)
            elif distance < 0:
                bf.append(">" * (-distance))

            bf.append("]<")

        # Print the resulting length.
        move_to(COUNT_CELL)
        bf.append(ITOA)

        # ITOA ends one cell to the left of its starting position.
        pointer = COUNT_CELL - 1

    def emit_output_expression(expression, line_number):
        expression = expression.strip()

        # Dynamic string length
        match = re.fullmatch(
            r"lenstr\(\s*\$([a-zA-Z_]\w*)\s*\)",
            expression
        )

        if match:
            name = match.group(1)

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if not isinstance(value, dict):
                emit_text(len(value))
            else:
                emit_runtime_length(value["base"])

            return

        # Variable output
        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if isinstance(value, dict):
                emit_runtime_variable(value["base"])
            else:
                emit_text(value)

        else:
            emit_text(get_value(expression, line_number))

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        # Variable declaration
        if line.startswith("var "):
            declaration = line[4:]

            if "=" not in declaration:
                raise SyntaxError(
                    f"Error on line {line_number}: missing '='"
                )

            name, expression = declaration.split("=", 1)
            name = name.strip()
            expression = expression.strip()

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable name"
                )

            # Text input
            if expression == "input()":
                base = allocate_buffer(name, line_number)

                variables[name] = {
                    "type": "runtime",
                    "base": base
                }

                # Read up to 100 bytes.
                for i in range(BUFFER_SIZE):
                    move_to(base + i * 3)
                    bf.append(",")

            else:
                variables[name] = get_value(
                    expression, line_number
                )

        # Character input
        elif line == "inputchar":
            move_to(0)
            bf.append(",")

        # Number input
        elif line == "inputnum":
            move_to(10)
            bf.append(ATOI)

        # Character output
        elif line == "output $inputch":
            move_to(0)
            bf.append(".")

        # Number output
        elif line == "output $inputn":
            move_to(10)
            bf.append(ITOA)
            pointer = 9

        # Concatenation
        elif line.startswith("output concat(") and line.endswith(")"):
            content = line[len("output concat("):-1]
            parts = split_concat(content)

            for part in parts:
                emit_output_expression(part, line_number)

        # Variable or text output
        elif line.startswith("output "):
            emit_output_expression(line[7:], line_number)

        else:
            raise SyntaxError(
                f"Error on line {line_number}: "
                f"unknown instruction: {line}"
            )

    return "".join(bf)


def main():
    if len(sys.argv) != 2:
        print("Usage: python brainlang.py file.bl")
        return

    filename = Path(sys.argv[1])

    if not filename.is_file():
        print(f"File not found: {filename}")
        return

    source = filename.read_text(encoding="utf-8")

    try:
        result = compile_brainlang(source)
    except SyntaxError as error:
        print(error)
        return

    output_file = filename.with_suffix(".bf")
    output_file.write_text(result, encoding="utf-8")

    print("BrainLang compiled successfully!")
    print(f"Generated file: {output_file}")
    print(f"Instructions: {len(result)}")


if __name__ == "__main__":
    main()

import sys
import ast
import re
from pathlib import Path


# ATOI: converts decimal input (8-bit)
ATOI = (
    "[-]>[-]+[[-]>[-],[+[-----------"
    "[>[-]++++++[<------>-]<--<<"
    "[->>++++++++++<<]>>[-<<+>>]<+>]]]<]<"
)


# ITOA: prints a decimal number (8-bit)
ITOA = (
    ">>++++++++++<<[->+>-[>+>>]>[+[-<+>]>+>>]<<<<<<]"
    ">>[-]>>>++++++++++<[->-[>+>>]>[+[-<+>]>+>>]<<<<<]"
    ">[-]>>[>++++++[-<++++++++>]<.<<+>+>[-]]"
    "<[<[->-<]++++++[->++++++++<]>.[-]]"
    "<<++++++[-<++++++++>]<.[-]<<[-<+>]<"
)


# Copies a byte into temporary cells and prints it once.
# Preserves the original byte.
COPY_AND_PRINT = "[->+>+<<]>>[-<<+>>]<<>[.[-]]<"


def split_concat(text):
    parts = []
    current = []
    quoted = False
    escaped = False

    for char in text:
        if escaped:
            current.append(char)
            escaped = False
        elif char == "\\" and quoted:
            current.append(char)
            escaped = True
        elif char == '"':
            quoted = not quoted
            current.append(char)
        elif char == ";" and not quoted:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(char)

    parts.append("".join(current).strip())
    return parts


def compile_brainlang(source):
    bf = []
    pointer = 0
    variables = {}

    # Each dynamic variable reserves 300 cells.
    # 100 bytes with two temporary cells per byte.
    next_buffer = 1000
    BUFFER_SIZE = 100
    COUNT_CELL = 900

    def move_to(target):
        nonlocal pointer

        difference = target - pointer

        if difference > 0:
            bf.append(">" * difference)
        elif difference < 0:
            bf.append("<" * (-difference))

        pointer = target

    def emit_text(value):
        move_to(1)
        bf.append("[-]")

        previous = 0

        for byte in str(value).encode("utf-8"):
            difference = (byte - previous) % 256

            if difference <= 128:
                bf.append("+" * difference)
            else:
                bf.append("-" * (256 - difference))

            bf.append(".")
            previous = byte

    def allocate_buffer(name, line_number):
        nonlocal next_buffer

        existing = variables.get(name)

        if isinstance(existing, dict):
            return existing["base"]

        if next_buffer + 299 >= 30000:
            raise SyntaxError(
                f"Error on line {line_number}: "
                "not enough memory for another variable"
            )

        base = next_buffer
        next_buffer += 300

        return base

    def get_value(expression, line_number):
        expression = expression.strip()

        # Static string length
        match = re.fullmatch(r"lenstr\((.*)\)", expression)

        if match:
            try:
                value = ast.literal_eval(match.group(1))
            except (ValueError, SyntaxError):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "invalid string in lenstr()"
                )

            if not isinstance(value, str):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "lenstr() requires a string"
                )

            return len(value)

        # Variable reference
        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if isinstance(value, dict):
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    "input() variables cannot be used as static values"
                )

            return value

        try:
            value = ast.literal_eval(expression)
        except (ValueError, SyntaxError):
            raise SyntaxError(
                f"Error on line {line_number}: invalid value"
            )

        if not isinstance(value, (str, int)) or isinstance(value, bool):
            raise SyntaxError(
                f"Error on line {line_number}: "
                "expected a string or integer"
            )

        return value

    def emit_runtime_variable(base):
        for i in range(BUFFER_SIZE):
            position = base + i * 3
            move_to(position)
            bf.append(COPY_AND_PRINT)

    def emit_runtime_length(base):
        # Reset the length counter.
        move_to(COUNT_CELL)
        bf.append("[-]")

        for i in range(BUFFER_SIZE):
            position = base + i * 3

            # Copy the character into temporary cells.
            move_to(position)
            bf.append("[->+>+<<]>>[-<<+>>]<<>")

            # Increment the counter if the character is nonzero.
            bf.append("[-")

            distance = COUNT_CELL - (position + 1)

            if distance > 0:
                bf.append(">" * distance)
            elif distance < 0:
                bf.append("<" * (-distance))

            bf.append("+")

            if distance > 0:
                bf.append("<" * distance)
            elif distance < 0:
                bf.append(">" * (-distance))

            bf.append("]<")

        # Print the resulting length.
        move_to(COUNT_CELL)
        bf.append(ITOA)

        # ITOA ends one cell to the left of its starting position.
        pointer = COUNT_CELL - 1

    def emit_output_expression(expression, line_number):
        expression = expression.strip()

        # Dynamic string length
        match = re.fullmatch(
            r"lenstr\(\s*\$([a-zA-Z_]\w*)\s*\)",
            expression
        )

        if match:
            name = match.group(1)

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if not isinstance(value, dict):
                emit_text(len(value))
            else:
                emit_runtime_length(value["base"])

            return

        # Variable output
        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error on line {line_number}: "
                    f"undefined variable: {name}"
                )

            value = variables[name]

            if isinstance(value, dict):
                emit_runtime_variable(value["base"])
            else:
                emit_text(value)

        else:
            emit_text(get_value(expression, line_number))

    for line_number, raw_line in enumerate(source.splitlines(), 1):
        line = raw_line.strip()

        if not line or line.startswith("#"):
            continue

        # Variable declaration
        if line.startswith("var "):
            declaration = line[4:]

            if "=" not in declaration:
                raise SyntaxError(
                    f"Error on line {line_number}: missing '='"
                )

            name, expression = declaration.split("=", 1)
            name = name.strip()
            expression = expression.strip()

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error on line {line_number}: invalid variable name"
                )

            # Text input
            if expression == "input()":
                base = allocate_buffer(name, line_number)

                variables[name] = {
                    "type": "runtime",
                    "base": base
                }

                # Read up to 100 bytes.
                for i in range(BUFFER_SIZE):
                    move_to(base + i * 3)
                    bf.append(",")

            else:
                variables[name] = get_value(
                    expression, line_number
                )

        # Character input
        elif line == "inputchar":
            move_to(0)
            bf.append(",")

        # Number input
        elif line == "inputnum":
            move_to(10)
            bf.append(ATOI)

        # Character output
        elif line == "output $inputch":
            move_to(0)
            bf.append(".")

        # Number output
        elif line == "output $inputn":
            move_to(10)
            bf.append(ITOA)
            pointer = 9

        # Concatenation
        elif line.startswith("output concat(") and line.endswith(")"):
            content = line[len("output concat("):-1]
            parts = split_concat(content)

            for part in parts:
                emit_output_expression(part, line_number)

        # Variable or text output
        elif line.startswith("output "):
            emit_output_expression(line[7:], line_number)

        else:
            raise SyntaxError(
                f"Error on line {line_number}: "
                f"unknown instruction: {line}"
            )

    return "".join(bf)


def main():
    if len(sys.argv) != 2:
        print("Usage: python brainlang.py file.bl")
        return

    filename = Path(sys.argv[1])

    if not filename.is_file():
        print(f"File not found: {filename}")
        return

    source = filename.read_text(encoding="utf-8")

    try:
        result = compile_brainlang(source)
    except SyntaxError as error:
        print(error)
        return

    output_file = filename.with_suffix(".bf")
    output_file.write_text(result, encoding="utf-8")

    print("BrainLang compiled successfully!")
    print(f"Generated file: {output_file}")
    print(f"Instructions: {len(result)}")


if __name__ == "__main__":
    main()
