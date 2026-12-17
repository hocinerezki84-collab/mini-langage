# Codex language

Codex is a small programming language designed for the Compilation project (file extension `.cdx`).

## Example

```
func square(x : int) : int {
    return x * x;
}

let n : int = 0;
let total : int = 0;
read(n);

for (let i : int = 1; i <= n; i = i + 1) {
    if (i % 2 == 0) {
        total = total + square(i);
    } elif (i == 7) {
        break;
    } else {
        continue;
    }
}

while (total > 100) {
    total = total - 100;
}
show(total);
```

## Keywords

| Keyword | Role |
|---|---|
| let | variable declaration |
| show | output |
| read | input |
| if / elif / else | conditional |
| while | while loop |
| for | for loop |
| func | function definition |
| return | return a value from a function |
| break / continue | leave a loop / go to the next iteration |
| true / false | boolean values |
| and / or / not | logical operators |
| int / float / bool / string | data types |

## Operators and separators

- Arithmetic: `+  -  *  /  %`  (`+` also concatenates two strings)
- Comparison: `==  !=  <  >  <=  >=`
- Logical: `and  or  not`
- Assignment: `=`
- Separators: `( ) { } ; : ,`
- Comment: `//` until the end of the line

## Operator precedence (highest to lowest)

1. unary `-`, `not`
2. `*  /  %`
3. `+  -`
4. `<  >  <=  >=`
5. `==  !=`
6. `and`
7. `or`

## Literals

- Integer: one or more digits (`0`, `42`)
- Float: digits, a dot, digits (`3.14`)
- String: characters between double quotes (`"hello"`), escapes `\n` and `\"`
- Boolean: `true` or `false`

## Rules

- Every statement ends with `;`
- Declaration: `let name : type = expression;` (the initial value is optional)
- Function: `func name(p1 : type, p2 : type) : type { ... }` (the return type is optional)
- For loop: `for (init; condition; update) { ... }`
- `return` is only allowed inside a function; `break` and `continue` only inside a loop
- An identifier starts with a letter or `_`, followed by letters, digits or `_`
- Blocks are enclosed in `{ }`; braces are always required

## Type rules (semantic analysis)

- `int op float` gives `float`; `int / int` gives `int`
- `%` only accepts `int`
- `+` accepts two numbers or two strings
- `and`, `or`, `not` only accept `bool`
- Conditions of `if`, `elif`, `while`, `for` must be `bool`
- Comparison `<  >  <=  >=` only accepts numbers; `==` and `!=` need operands of the same type
- Assigning `int` to a `float` variable is allowed; the opposite is an error
- A variable must be declared before use and cannot be declared twice in the same scope
- A function call must match the number and types of the parameters
- A function without a return type cannot be used inside an expression