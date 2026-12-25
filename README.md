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
- Character input with `inputchar`.
- Number input with `inputnum`.
- Number output with `output $inputn`.
- 8-bit Brainfuck compatibility.
- Maximum of 100 bytes per dynamic text variable.
- UTF-8 text support.
- Automatic Brainfuck code generation.

## Requirements

- Python 3
- A Brainfuck interpreter

## Usage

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

Use `concat()` to combine multiple strings and variables. Separate arguments with semicolons.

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

### Dynamic string length

`lenstr()` also supports dynamic text variables.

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

Substrings also support static variables:

```brainlang
var name = "BrainLang"
output substr($name; 0; 5)
```

Output:

```text
Brain
```

### Substrings with concatenation

You can use `substr()` inside `concat()`.

```brainlang
var name = "BrainLang"
output concat("Hello, "; substr($name; 0; 5); "!")
```

Output:

```text
Hello, Brain!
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

## Complete Example

```brainlang
var name = input()
output concat("Hello, "; substr($name; 0; 5); "!")
```

Input:

```text
BrainLang
```

Output:

```text
Hello, Brain!
```

## Compilation

BrainLang translates its instructions into Brainfuck code, which can be executed by a compatible Brainfuck interpreter.

The generated Brainfuck code uses 8-bit cells and supports dynamic text input buffers of up to 100 bytes.

## Author

**[programming12321](https://github.com/programming12321)**

## License

MIT License
