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
- Runtime string length calculation for dynamic variables.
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

This generates a `.bf` file.

## Syntax

### Output

```brainlang
output "Hello, World!"
```

### Input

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

```brainlang
var name = input()
output concat("Hello, "; $name; "!")
```

### String length

```brainlang
output lenstr("BrainLang")
```

Output:

```text
9
```

### Dynamic string length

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

### Character input

```brainlang
inputchar
output $inputch
```

### Number input

```brainlang
inputnum
output $inputn
```

## Example

```brainlang
var name = input()
output concat("Hello, "; $name; "!")
```

Input:

```text
BrainLang
```

Output:

```text
Hello, BrainLang!
```

## Compilation

BrainLang translates its instructions into Brainfuck code, which can be executed by a compatible Brainfuck interpreter.

Dynamic text variables support up to 100 bytes. `lenstr()` on dynamic variables counts nonzero bytes stored in the input buffer.

## Author

**[programming12321](https://github.com/programming12321)**

## License

MIT License
