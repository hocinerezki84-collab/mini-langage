import re

MOTS_CLES = [
    "let", "show", "read",
    "if", "elif", "else", "while", "for",
    "func", "return", "break", "continue",
    "true", "false", "and", "or", "not",
    "int", "float", "bool", "string",
]


def est_entier(E):
    return bool(re.fullmatch(r"[0-9]+", E))

def est_float(S):
    return bool(re.fullmatch(r"[0-9]+\.[0-9]+", S))

def est_identificateur(S):
    return bool(re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", S))

def est_chaine(S):
    return bool(re.fullmatch(r'"[^"\n]*"', S))

def est_operateur(O):
    return bool(re.fullmatch(r"(==|!=|<=|>=|[+\-*/%<>=])", O))

def est_separateur(S):
    return bool(re.fullmatch(r"[(){};:,]", S))

def est_commentaire(S):
    return bool(re.fullmatch(r"//[^\n]*", S))

def est_erreur(S):
    motif1 = r"[0-9]+(\.[0-9]+)?[a-zA-Z_][a-zA-Z0-9_]*"
    motif2 = r'"[^"\n]*'
    return bool(re.fullmatch(motif1, S)) or bool(re.fullmatch(motif2, S))

def mot_cle(H):
    motif = "(" + "|".join(MOTS_CLES) + ")"
    return bool(re.fullmatch(motif, H))


TOKEN = (
    r"//[^\n]*|"
    r"[0-9]+(?:\.[0-9]+)?[a-zA-Z_][a-zA-Z0-9_]*|"
    r'"[^"\n]*"?|'
    r"[a-zA-Z_][a-zA-Z0-9_]*|"
    r"[0-9]+\.[0-9]+|[0-9]+|"
    r"==|!=|<=|>=|[+\-*/%<>=]|"
    r"[(){};:,]"
)


def analyze_lexical(text):
    tokens = []
    errors = []

    texte = text.split("\n")
    for n in range(len(texte)):
        num_ligne = n + 1
        ligne = texte[n]
        j = 0

        while j < len(ligne):

            if ligne[j] in " \t\r":
                j += 1

            else:
                m = re.match(TOKEN, ligne[j:])

                if m:
                    i = m.group()
                    col = j + 1

                    if est_commentaire(i):
                        pass

                    elif est_erreur(i):
                        if i.startswith('"'):
                            errors.append((num_ligne, col, "Unterminated string"))
                        else:
                            errors.append((num_ligne, col, f"Invalid number or identifier '{i}'"))

                    elif est_chaine(i):
                        tokens.append(("STRING", i, num_ligne, col))

                    elif mot_cle(i):
                        tokens.append(("KEYWORD", i, num_ligne, col))

                    elif est_entier(i):
                        tokens.append(("INT", i, num_ligne, col))

                    elif est_identificateur(i):
                        tokens.append(("IDENT", i, num_ligne, col))

                    elif est_float(i):
                        tokens.append(("FLOAT", i, num_ligne, col))

                    elif est_operateur(i):
                        tokens.append(("OPERATOR", i, num_ligne, col))

                    elif est_separateur(i):
                        tokens.append(("SEPARATOR", i, num_ligne, col))

                    j += len(i)

                else:
                    errors.append((num_ligne, j + 1, f"Unknown character '{ligne[j]}'"))
                    j += 1

    return tokens, errors


def print_report(text):
    tokens, errors = analyze_lexical(text)

    def lexemes(type_):
        return ", ".join(t[1] for t in tokens if t[0] == type_)

    print("--- Lexical analysis result ---")
    print("Entier :", lexemes("INT"))
    print("Identificateur :", lexemes("IDENT"))
    print("Float :", lexemes("FLOAT"))
    print("Chaine :", lexemes("STRING"))
    print("Operateur :", lexemes("OPERATOR"))
    print("Separateur :", lexemes("SEPARATOR"))
    print("Mot cles :", lexemes("KEYWORD"))

    print("\n--- Token list (type, lexeme, line, column) ---")
    for t in tokens:
        print(t)

    print("\n--- Errors ---")
    if errors:
        for line, col, msg in errors:
            print(f"Lexical error at line {line}, column {col}: {msg}")
    else:
        print("No lexical error.")


if __name__ == "__main__":
    code = '''func square(x : int) : int {
    return x * x;   // a comment
}
let n : int = 12abc;
let s : string = "hello;
for (let i : int = 0; i <= 10; i = i + 1) {
    if (i % 2 != 0) { continue; }
}
x = y @ 2;
'''
    print_report(code)