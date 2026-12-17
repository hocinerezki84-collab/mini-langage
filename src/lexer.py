import re

MOTS_CLES = [
    "let", "show", "read",
    "if", "elif", "else", "while", "for",
    "func", "return", "break", "continue",
    "true", "false", "and", "or", "not",
    "int", "float", "bool", "string",
]

PAT_ENTIER = r"[0-9]+"
PAT_FLOAT = r"[0-9]+\.[0-9]+"
PAT_IDENT = r"[a-zA-Z_][a-zA-Z0-9_]*"
PAT_CHAINE_FERMEE = r'"[^"\n]*"'
PAT_CHAINE_OUVERTE = r'"[^"\n]*'
PAT_ERREUR_LEX = r"[0-9]+(?:\.[0-9]+)?[a-zA-Z_][a-zA-Z0-9_]*"
PAT_OPERATEUR = r"==|!=|<=|>=|[+\-*/%<>=]"
PAT_SEPARATEUR = r"[(){};:,]"
PAT_COMMENTAIRE = r"//[^\n]*"
PAT_MOT_CLE = r"(?:" + "|".join(MOTS_CLES) + r")"


def est_entier(E):
    return bool(re.fullmatch(PAT_ENTIER, E))

def est_float(S):
    return bool(re.fullmatch(PAT_FLOAT, S))

def est_identificateur(S):
    return bool(re.fullmatch(PAT_IDENT, S))

def est_chaine(S):
    return bool(re.fullmatch(PAT_CHAINE_FERMEE, S))

def est_operateur(O):
    return bool(re.fullmatch(PAT_OPERATEUR, O))

def est_separateur(S):
    return bool(re.fullmatch(PAT_SEPARATEUR, S))

def est_commentaire(S):
    return bool(re.fullmatch(PAT_COMMENTAIRE, S))

def est_erreur(S):
    return bool(
        re.fullmatch(PAT_ERREUR_LEX, S)
        or re.fullmatch(PAT_CHAINE_OUVERTE, S)
    )

def mot_cle(H):
    return bool(re.fullmatch(PAT_MOT_CLE, H))




def analyze_lexical(text):
    tokens = []
    errors = []

    texte = text.split("\n")
    for n, ligne in enumerate(texte):
        num_ligne = n + 1
        j = 0

        while j < len(ligne):
            if ligne[j] in " \t\r":
                j += 1
                continue

            m = re.match(TOKEN, ligne[j:])

            if m:
                lexeme = m.group()
                col = j + 1

                if est_commentaire(lexeme):
                    pass
                elif est_erreur(lexeme):
                    if lexeme.startswith('"'):
                        errors.append((num_ligne, col, "Unterminated string"))
                    else:
                        errors.append((num_ligne, col, f"Invalid number or identifier '{lexeme}'"))
                elif est_chaine(lexeme):
                    tokens.append(("STRING", lexeme, num_ligne, col))
                elif mot_cle(lexeme):
                    tokens.append(("KEYWORD", lexeme, num_ligne, col))
                elif est_entier(lexeme):
                    tokens.append(("INT", lexeme, num_ligne, col))
                elif est_float(lexeme):
                    tokens.append(("FLOAT", lexeme, num_ligne, col))
                elif est_identificateur(lexeme):
                    tokens.append(("IDENT", lexeme, num_ligne, col))
                elif est_operateur(lexeme):
                    tokens.append(("OPERATOR", lexeme, num_ligne, col))
                elif est_separateur(lexeme):
                    tokens.append(("SEPARATOR", lexeme, num_ligne, col))

                j += len(lexeme)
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