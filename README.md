# BrainLang

**BrainLang** is a programming language that compiles BrainLang source code into Brainfuck.

Created by [programming12321](https://github.com/programming12321).

## Features

- Compile BrainLang (`.bl`) into Brainfuck (`.bf`).
- Text output with `output`.
- Text input with `input()`.
- Static and dynamic variables.
- String concatenation with `concat()`.
- String length calculation with `lenstr()`.
- Substring extraction with `substr()`.
- Convert strings to lowercase with `strlow()`.
- Convert strings to uppercase with `strupp()`.
- Character input with `inputchar`.
- Number input with `inputnum`.
- Number output with `output $inputn`.
- Multiline instructions.
- Nested string functions.
- 8-bit Brainfuck compatibility.
- Dynamic text buffers of up to 100 bytes.
- UTF-8 text support.
- Automatic Brainfuck code generation.

## Requirements

- Python 3
- A Brainfuck interpreter

## Usage

Compile a BrainLang file:

```bash
python brainlang.py program.bl
```

This generates a `.bf` file that can be executed with a compatible Brainfuck interpreter.

## Syntax

### Output

```brainlang
output "Hello, World!"
```

### Text input

```brainlang
var name = input()
output $name
```

### Static variables

```brainlang
var name = "BrainLang"
output $name
```

### String concatenation

Use `concat()` to combine strings, variables, and string functions.

Separate arguments with semicolons.

```brainlang
var name = "BrainLang"
output concat("Hello, "; $name; "!")
```

Output:

```text
Hello, BrainLang!
```

### String length

Use `lenstr()` to calculate the length of a string.

```brainlang
output lenstr("BrainLang")
```

Output:

```text
9
```

It also supports static variables:

```brainlang
var name = "BrainLang"
output lenstr($name)
```

#### Dynamic string length

`lenstr()` also supports dynamic text variables created with `input()`.

```brainlang
var name = input()
output concat("Length: "; lenstr($name))
```

Input:

```text
Hello
```

Output:

```text
Length: 5
```

Dynamic string length counts nonzero bytes in the input buffer.

### Substrings

Use `substr()` to extract part of a string.

Syntax:

```brainlang
substr("text"; start; length)
```

- `text`: The source string.
- `start`: Starting index (zero-based).
- `length`: Number of characters to extract.

Example:

```brainlang
output substr("Hello, World!"; 7; 5)
```

Output:

```text
World
```

It also supports static variables:

```brainlang
var name = "BrainLang"
output substr($name; 0; 5)
```

Output:

```text
Brain
```

### Lowercase conversion

Use `strlow()` to convert a string to lowercase.

```brainlang
output strlow("HELLO WORLD")
```

Output:

```text
hello world
```

It also supports static variables:

```brainlang
var name = "HELLO"
output strlow($name)
```

Output:

```text
hello
```

### Uppercase conversion

Use `strupp()` to convert a string to uppercase.

```brainlang
output strupp("hello world")
```

Output:

```text
HELLO WORLD
```

It also supports static variables:

```brainlang
var name = "BrainLang"
output strupp($name)
```

Output:

```text
BRAINLANG
```

### Nested string functions

String functions can be combined inside `concat()`.

```brainlang
var name = "BrainLang"

output concat(
    strupp(substr($name; 0; 5));
    " - ";
    strlow($name);
    " (";
    lenstr($name);
    ")"
)
```

Output:

```text
BRAIN - brainlang (9)
```

### Character input

Use `inputchar` to read a single character.

```brainlang
inputchar
output $inputch
```

### Number input

Use `inputnum` to read a decimal number.

```brainlang
inputnum
output $inputn
```

## Multiline Instructions

BrainLang supports instructions split across multiple lines.

For example:

```brainlang
output concat(
    "Hello, ";
    "BrainLang";
    "!"
)
```

Output:

```text
Hello, BrainLang!
```

## Complete Example

```brainlang
var name = "BrainLang"

output concat(
    strupp(substr($name; 0; 5));
    " - ";
    strlow($name);
    " (";
    lenstr($name);
    ")"
)
```

Output:

```text
BRAIN - brainlang (9)
```

## Compilation

BrainLang translates its instructions into Brainfuck code.

The generated code is compatible with 8-bit Brainfuck interpreters using 30,000 memory cells.

Dynamic text variables reserve 300 memory cells each and support up to 100 input bytes.

## Author

[programming12321](https://github.com/programming12321)

## License

MIT License
