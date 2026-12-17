# Kodex language

Kodex is a small programming language designed for the Compilation project (file extension `.kdx`).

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
- Assignment: `=`
- Separators: `( ) { } ; : ,`
- Comment: `//` until the end of the line

## Rules

- Every statement ends with `;`
- Declaration: `let name : type = expression;` (the initial value is optional)
- Function: `func name(p1 : type, p2 : type) : type { ... }` (the return type is optional)
- For loop: `for (init; condition; update) { ... }`
- `return` is only allowed inside a function; `break` and `continue` only inside a loop
- An identifier starts with a letter or `_`, followed by letters, digits or `_`
- Blocks are enclosed in `{ }`; braces are always required