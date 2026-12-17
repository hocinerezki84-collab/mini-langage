
import re

MOTS_CLES = {
    "let", "show", "read",
    "if", "elif", "else", "while", "for",
    "func", "return", "break", "continue",
    "true", "false", "and", "or", "not",
    "int", "float", "bool", "string",
}


TOKEN_RE = re.compile(
    r"(?P<ESPACES>[ \t\r]+)"
    r"|(?P<COMMENTAIRE>//[^\n]*)"
    r"|(?P<NL>\n)"
    r'|(?P<CHAINE>"(?:\\.|[^"\\\n])*")'
    r'|(?P<CHAINE_OUVERTE>"[^\n]*)'
    r"|(?P<INVALIDE>[0-9]+(?:\.[0-9]+)?[A-Za-z_][A-Za-z0-9_]*|[0-9]+\.(?![0-9]))"
    r"|(?P<REEL>[0-9]+\.[0-9]+)"
    r"|(?P<ENTIER>[0-9]+)"
    r"|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)"
    r"|(?P<OPERATEUR>==|!=|<=|>=|[+\-*/%=<>])"
    r"|(?P<SEPARATEUR>[(){};:,])"
)


def analyser_lexicalement(source):
    """Retourne (tokens, erreurs)."""
    tokens = []
    erreurs = []
    position = 0
    ligne = 1
    colonne = 1

    def erreur(message):
        erreurs.append({"message": message, "ligne": ligne, "colonne": colonne})

    while position < len(source):
        match = TOKEN_RE.match(source, position)

        if match is None:
            erreur(f"Caractère illégal {source[position]!r}")
            position += 1
            colonne += 1
            continue

        categorie = match.lastgroup
        lexeme = match.group()

        if categorie == "NL":
            ligne += 1
            colonne = 1
            position = match.end()
            continue

        if categorie == "CHAINE_OUVERTE":
            erreur("Chaîne non fermée")
        elif categorie == "INVALIDE":
            erreur(f"Nombre ou identificateur invalide {lexeme!r}")
        elif categorie not in {"ESPACES", "COMMENTAIRE"}:
            if categorie == "IDENT" and lexeme in MOTS_CLES:
                categorie = "MOT_CLE"
            if categorie == "CHAINE" and re.search(r'\\[^n"]', re.sub(r"\\\\", "  ", lexeme)):
                erreur(f"Séquence d'échappement invalide dans {lexeme}")
            else:
                tokens.append({
                    "type": categorie,
                    "lexeme": lexeme,
                    "ligne": ligne,
                    "colonne": colonne,
                })

        colonne += len(lexeme)
        position = match.end()

    return tokens, erreurs


if __name__ == "__main__":
    programme = """func square(x : int) : int {
    return x * x;   // un commentaire
}
let n : int = 12abc;
let s : string = "hello;
for (let i : int = 0; i <= 10; i = i + 1) {
    if (i % 2 != 0) { continue; }
}
x = y @ 2;
"""
    tokens, erreurs = analyser_lexicalement(programme)

    for t in tokens:
        print(f"{t['ligne']:>2}:{t['colonne']:<3} {t['type']:<11} {t['lexeme']}")

    print("\n--- Erreurs lexicales ---")
    for e in erreurs:
        print(f"Ligne {e['ligne']}, colonne {e['colonne']} : {e['message']}")
    if not erreurs:
        print("Aucune erreur lexicale.")
