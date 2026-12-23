# BrainLang

**BrainLang** is a programming language that compiles BrainLang source code into Brainfuck.

Created by [programming12321](https://github.com/programming12321).

## Features

- Compile BrainLang (`.bl`) into Brainfuck (`.bf`).
- Text output with `output`.
- Text input with `input()`.
- Static and dynamic variables.
- String concatenation with `concat()`.
- Character input with `inputchar`.
- Number input with `inputnum`.
- Number output with `output $inputn`.
- 8-bit Brainfuck compatibility.
- Maximum of 100 bytes per dynamic text variable.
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
var name = "Brainlang"
output $name
```

### String concatenation

```brainlang
var name = input()
output concat("Hello, "; $name; "!")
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
Brainlang
```

Output:
```text
Hello, Brainlang!
```

## Compilation

BrainLang translates its instructions into Brainfuck code, which can be executed by a compatible Brainfuck interpreter.

## Author

**[programming12321](https://github.com/programming12321)**

## License

MIT License
