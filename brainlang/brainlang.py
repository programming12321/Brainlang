
import sys
import ast
import re
from pathlib import Path


# ATOI: convierte entrada decimal (8 bits)
ATOI = (
    "[-]>[-]+[[-]>[-],[+[-----------"
    "[>[-]++++++[<------>-]<--<<"
    "[->>++++++++++<<]>>[-<<+>>]<+>]]]<]<"
)


# ITOA: imprime un numero decimal (8 bits)
ITOA = (
    ">>++++++++++<<[->+>-[>+>>]>[+[-<+>]>+>>]<<<<<<]"
    ">>[-]>>>++++++++++<[->-[>+>>]>[+[-<+>]>+>>]<<<<<]"
    ">[-]>>[>++++++[-<++++++++>]<.<<+>+>[-]]"
    "<[<[->-<]++++++[->++++++++<]>.[-]]"
    "<<++++++[-<++++++++>]<.[-]<<[-<+>]<"
)


# Copia un byte a celdas temporales y lo imprime una vez.
# Conserva el byte original.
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

    # Cada variable dinamica reserva 300 celdas.
    # 100 bytes, con dos celdas temporales por byte.
    next_buffer = 1000
    BUFFER_SIZE = 100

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

        for byte in value.encode("utf-8"):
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
                f"Error en linea {line_number}: "
                "memoria insuficiente para otra variable"
            )

        base = next_buffer
        next_buffer += 300

        return base

    def get_value(expression, line_number):
        expression = expression.strip()

        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error en linea {line_number}: variable invalida"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error en linea {line_number}: "
                    f"variable no definida: {name}"
                )

            value = variables[name]

            if isinstance(value, dict):
                raise SyntaxError(
                    f"Error en linea {line_number}: "
                    "no se puede usar una variable de input() "
                    "como valor estatico"
                )

            return value

        try:
            value = ast.literal_eval(expression)
        except (ValueError, SyntaxError):
            raise SyntaxError(
                f"Error en linea {line_number}: valor invalido"
            )

        if not isinstance(value, str):
            raise SyntaxError(
                f"Error en linea {line_number}: "
                "se necesita texto entre comillas"
            )

        return value

    def emit_runtime_variable(base):
        for i in range(BUFFER_SIZE):
            position = base + i * 3
            move_to(position)
            bf.append(COPY_AND_PRINT)

    def emit_output_expression(expression, line_number):
        expression = expression.strip()

        if expression.startswith("$"):
            name = expression[1:]

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error en linea {line_number}: variable invalida"
                )

            if name not in variables:
                raise SyntaxError(
                    f"Error en linea {line_number}: "
                    f"variable no definida: {name}"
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

        # Declarar variable
        if line.startswith("var "):
            declaration = line[4:]

            if "=" not in declaration:
                raise SyntaxError(
                    f"Error en linea {line_number}: falta '='"
                )

            name, expression = declaration.split("=", 1)
            name = name.strip()
            expression = expression.strip()

            if not re.fullmatch(r"[a-zA-Z_]\w*", name):
                raise SyntaxError(
                    f"Error en linea {line_number}: nombre invalido"
                )

            # Entrada de texto: var nombre = input()
            if expression == "input()":
                base = allocate_buffer(name, line_number)
                variables[name] = {
                    "type": "runtime",
                    "base": base
                }

                # Lee hasta 100 bytes.
                # Cada byte ocupa una celda cada 3 posiciones.
                for i in range(BUFFER_SIZE):
                    move_to(base + i * 3)
                    bf.append(",")

            else:
                variables[name] = get_value(
                    expression, line_number
                )

        # Entrada de caracter
        elif line == "inputchar":
            move_to(0)
            bf.append(",")

        # Entrada de numero
        elif line == "inputnum":
            move_to(10)
            bf.append(ATOI)

        # Salida de caracter
        elif line == "output $inputch":
            move_to(0)
            bf.append(".")

        # Salida de numero
        elif line == "output $inputn":
            move_to(10)
            bf.append(ITOA)
            pointer = 9

        # Concatenacion
        elif line.startswith("output concat(") and line.endswith(")"):
            content = line[len("output concat("):-1]
            parts = split_concat(content)

            for part in parts:
                emit_output_expression(part, line_number)

        # Salida de variable o texto
        elif line.startswith("output "):
            emit_output_expression(line[7:], line_number)

        else:
            raise SyntaxError(
                f"Error en linea {line_number}: "
                f"instruccion desconocida: {line}"
            )

    return "".join(bf)


def main():
    if len(sys.argv) != 2:
        print("Uso: python brainlang.py archivo.bl")
        return

    filename = Path(sys.argv[1])

    if not filename.is_file():
        print(f"Archivo no encontrado: {filename}")
        return

    source = filename.read_text(encoding="utf-8")

    try:
        result = compile_brainlang(source)
    except SyntaxError as error:
        print(error)
        return

    output_file = filename.with_suffix(".bf")
    output_file.write_text(result, encoding="utf-8")

    print("BrainLang compilado correctamente!")
    print(f"Archivo generado: {output_file}")
    print(f"Instrucciones: {len(result)}")


if __name__ == "__main__":
    main()
