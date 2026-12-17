# Codex grammar (BNF)

Conventions: non-terminals are written in CamelCase, terminals are written between quotes
or in UPPERCASE for token classes (IDENT, INT, FLOAT, STRING, COMPOP). `ε` is the empty word.
COMPOP is one of `==  !=  <  >  <=  >=`.

## Program and functions

```
Program     -> Item Program | ε
Item        -> Function | Stmt

Function    -> 'func' IDENT '(' Params ')' ReturnType Block
Params      -> Param ParamsTail | ε
ParamsTail  -> ',' Param ParamsTail | ε
Param       -> IDENT ':' Type
ReturnType  -> ':' Type | ε
Type        -> 'int' | 'float' | 'bool' | 'string'
```

## Statements

```
Stmt             -> Decl | AssignOrCall | Show | Read | If | While | For
                  | Return | Break | Continue

Decl             -> 'let' IDENT ':' Type DeclInit ';'
DeclInit         -> '=' Expr | ε
AssignOrCall     -> IDENT AssignOrCallTail
AssignOrCallTail -> '=' Expr ';' | '(' Args ')' ';'
Show             -> 'show' '(' Expr ')' ';'
Read             -> 'read' '(' IDENT ')' ';'

If               -> 'if' '(' Expr ')' Block IfTail
IfTail           -> 'elif' '(' Expr ')' Block IfTail | 'else' Block | ε
While            -> 'while' '(' Expr ')' Block
For              -> 'for' '(' ForInit ';' Expr ';' ForUpdate ')' Block
ForInit          -> 'let' IDENT ':' Type '=' Expr | IDENT '=' Expr
ForUpdate        -> IDENT '=' Expr

Return           -> 'return' ReturnValue ';'
ReturnValue      -> Expr | ε
Break            -> 'break' ';'
Continue         -> 'continue' ';'

Block            -> '{' StmtList '}'
StmtList         -> Stmt StmtList | ε
```

## Expressions

From the lowest to the highest precedence: `or`, `and`, `not`, comparison, `+ -`, `* / %`, unary minus.

Comparison is non-associative: `a < b < c` is a syntax error. `not a == b` means `not (a == b)`.

```
Expr        -> AndExpr OrTail
OrTail      -> 'or' AndExpr OrTail | ε
AndExpr     -> NotExpr AndTail
AndTail     -> 'and' NotExpr AndTail | ε
NotExpr     -> 'not' NotExpr | Comparison
Comparison  -> Arith CompTail
CompTail    -> COMPOP Arith | ε
Arith       -> Term ArithTail
ArithTail   -> '+' Term ArithTail | '-' Term ArithTail | ε
Term        -> Factor TermTail
TermTail    -> '*' Factor TermTail | '/' Factor TermTail | '%' Factor TermTail | ε
Factor      -> '(' Expr ')' | IDENT FactorTail | INT | FLOAT | STRING
             | 'true' | 'false' | '-' Factor
FactorTail  -> '(' Args ')' | ε
Args        -> Expr ArgsTail | ε
ArgsTail    -> ',' Expr ArgsTail | ε
```

## Why the grammar is LL(1)

- There is no left recursion (left recursion is removed with the `OrTail`, `AndTail`, `ArithTail` and `TermTail` rules).
- Every statement starts with a different token: `let`, `IDENT`, `show`, `read`, `if`, `while`, `for`, `return`, `break`, `continue`.
- `AssignOrCall` and `Factor` are left-factored: after an `IDENT`, the next token (`=` or `(`) chooses the rule.
- There is no dangling else, because braces are always required.
- The FIRST and FOLLOW sets were computed by a program: no table cell contains two rules (0 conflicts, 216 cells).

## Design decisions

- `show` takes exactly one expression: `show(expression);`
- Functions are defined at the top level only (a `Block` contains statements, not functions), so they cannot be nested.
- In a `for` header, the condition is required and the update is an assignment only (no function call).
- A function call can be used as a statement (`f(x);`) or inside an expression.
- When the parser is written, the `*Tail` rules are implemented with `while` loops so that `+ - * / %` are left-associative (`10 - 3 - 2` equals 5).