from lexer import analyser_lexicalement

TYPES = {"int", "float", "bool", "string"}
COMP_OPS = {"==", "!=", "<", ">", "<=", ">="}
DEBUTS_INSTRUCTION = {"let", "show", "read", "if", "while", "for",
                      "return", "break", "continue", "func"}


class ErreurSyntaxique(Exception):
    def __init__(self, message, ligne, colonne):
        super().__init__(message)
        self.message, self.ligne, self.colonne = message, ligne, colonne

    def vers_dict(self):
        return {"message": self.message, "ligne": self.ligne, "colonne": self.colonne}


def noeud(genre, tok, **champs):
    """Crée un noeud de l'AST (la position sert aux messages d'erreur sémantiques)."""
    return {"node": genre, "ligne": tok["ligne"], "colonne": tok["colonne"], **champs}


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0
        self.erreurs = []

    # ---------- outils ----------

    @property
    def courant(self):
        return self.tokens[self.i]

    def est(self, lexeme):
        return self.courant["type"] != "EOF" and self.courant["lexeme"] == lexeme

    def avancer(self):
        tok = self.courant
        if tok["type"] != "EOF":
            self.i += 1
        return tok

    def decrire(self):
        tok = self.courant
        return "fin de fichier" if tok["type"] == "EOF" else f"'{tok['lexeme']}'"

    def erreur(self, message):
        raise ErreurSyntaxique(message, self.courant["ligne"], self.courant["colonne"])

    def match(self, attendu):
        """Consomme le terminal attendu, sinon erreur."""
        if self.est(attendu):
            return self.avancer()
        self.erreur(f"'{attendu}' attendu, mais {self.decrire()} trouvé")

    def match_type(self, type_token, description):
        if self.courant["type"] == type_token:
            return self.avancer()
        self.erreur(f"{description} attendu, mais {self.decrire()} trouvé")

    def synchroniser(self):
        """Mode panique : saute jusqu'à la fin de l'instruction courante.
        Un bloc { ... } rencontré en chemin est sauté en entier."""
        profondeur = 0
        while self.courant["type"] != "EOF":
            lex = self.courant["lexeme"]
            if lex == "{":
                profondeur += 1
            elif lex == "}":
                if profondeur == 0:
                    return
                profondeur -= 1
                if profondeur == 0:
                    self.avancer()
                    return
            elif profondeur == 0:
                if lex == ";":
                    self.avancer()
                    return
                if lex in DEBUTS_INSTRUCTION:
                    return
            self.avancer()

    

    def parse(self):
        """Lance l'analyse. Retourne (ast, erreurs)."""
        debut = self.courant
        items = self.suite(None)
        return noeud("program", debut, items=items), self.erreurs

    def suite(self, fermeture):
        """Liste d'instructions jusqu'à `fermeture` ('}') ou la fin du fichier."""
        elements = []
        while self.courant["type"] != "EOF" and not (fermeture and self.est(fermeture)):
            debut = self.i
            try:
                if fermeture is None and self.est("func"):
                    elements.append(self.function())
                else:
                    elements.append(self.stmt())
            except ErreurSyntaxique as e:
                self.erreurs.append(e.vers_dict())
                self.synchroniser()
                if self.i == debut:          
                    self.avancer()
        return elements

    def function(self):
        debut = self.match("func")
        nom = self.match_type("IDENT", "nom de fonction")
        self.match("(")
        params = []
        if not self.est(")"):
            params.append(self.param())
            while self.est(","):
                self.avancer()
                params.append(self.param())
        self.match(")")
        type_retour = None
        if self.est(":"):
            self.avancer()
            type_retour = self.type_()
        corps = self.block()
        return noeud("func", debut, name=nom["lexeme"], params=params,
                     return_type=type_retour, body=corps)

    def param(self):
        nom = self.match_type("IDENT", "nom de paramètre")
        self.match(":")
        return {"name": nom["lexeme"], "type": self.type_(),
                "ligne": nom["ligne"], "colonne": nom["colonne"]}

    def type_(self):
        if self.courant["type"] == "KEYWORD" and self.courant["lexeme"] in TYPES:
            return self.avancer()["lexeme"]
        self.erreur(f"type attendu (int, float, bool ou string), mais {self.decrire()} trouvé")

    def block(self):
        debut = self.match("{")
        corps = self.suite("}")
        self.match("}")
        return noeud("block", debut, body=corps)

   

    def stmt(self):
        tok = self.courant
        lex = tok["lexeme"] if tok["type"] in ("KEYWORD", "IDENT") else None

        if lex == "let":
            resultat = self.decl(init_obligatoire=False)
        elif lex == "show":
            self.avancer(); self.match("(")
            resultat = noeud("show", tok, expr=self.expr())
            self.match(")")
        elif lex == "read":
            self.avancer(); self.match("(")
            nom = self.match_type("IDENT", "identificateur")
            resultat = noeud("read", tok, name=nom["lexeme"])
            self.match(")")
        elif lex == "return":
            self.avancer()
            valeur = None if self.est(";") else self.expr()
            resultat = noeud("return", tok, value=valeur)
        elif lex in ("break", "continue"):
            self.avancer()
            resultat = noeud(lex, tok)
        elif lex == "if":
            return self.if_stmt()
        elif lex == "while":
            return self.while_stmt()
        elif lex == "for":
            return self.for_stmt()
        elif lex == "func":
            self.erreurs.append({"message": "une fonction ne peut être définie qu'au niveau supérieur",
                                 "ligne": tok["ligne"], "colonne": tok["colonne"]})
            return self.function()
        elif tok["type"] == "IDENT":
            resultat = self.assign_or_call()
        else:
            self.erreur(f"instruction attendue, mais {self.decrire()} trouvé")

        self.match(";")
        return resultat

    def decl(self, init_obligatoire):
        debut = self.match("let")
        nom = self.match_type("IDENT", "nom de variable")
        self.match(":")
        type_ = self.type_()
        init = None
        if init_obligatoire or self.est("="):
            self.match("=")
            init = self.expr()
        return noeud("let", debut, name=nom["lexeme"], type=type_, init=init)

    def assign(self):
        nom = self.match_type("IDENT", "identificateur")
        self.match("=")
        return noeud("assign", nom, name=nom["lexeme"], value=self.expr())

    def assign_or_call(self):
        nom = self.courant
        suivant = self.tokens[self.i + 1]
        if suivant["lexeme"] == "=":
            return self.assign()
        if suivant["lexeme"] == "(":
            return self.appel()
        self.avancer()
        self.erreur(f"'=' ou '(' attendu après '{nom['lexeme']}', mais {self.decrire()} trouvé")

    def if_stmt(self):
        debut = self.match("if")
        branches = []
        while True:
            self.match("(")
            cond = self.expr()
            self.match(")")
            branches.append({"cond": cond, "body": self.block()})
            if self.est("elif"):
                self.avancer()
            else:
                break
        sinon = None
        if self.est("else"):
            self.avancer()
            sinon = self.block()
        return noeud("if", debut, branches=branches, else_body=sinon)

    def while_stmt(self):
        debut = self.match("while")
        self.match("(")
        cond = self.expr()
        self.match(")")
        return noeud("while", debut, cond=cond, body=self.block())

    def for_stmt(self):
        debut = self.match("for")
        self.match("(")
        init = self.decl(True) if self.est("let") else self.assign()
        self.match(";")
        cond = self.expr()
        self.match(";")
        maj = self.assign()
        self.match(")")
        return noeud("for", debut, init=init, cond=cond, update=maj, body=self.block())

    

    def binaire(self, operande, operateurs):
        """Règles du type  X -> Y { op Y }  (les *Tail deviennent une boucle)."""
        gauche = operande()
        while self.courant["type"] in ("KEYWORD", "OPERATOR") and self.courant["lexeme"] in operateurs:
            op = self.avancer()
            droite = operande()
            gauche = noeud("binary", op, op=op["lexeme"], left=gauche, right=droite)
        return gauche

    def expr(self):
        return self.binaire(self.and_expr, {"or"})

    def and_expr(self):
        return self.binaire(self.not_expr, {"and"})

    def not_expr(self):
        if self.est("not"):
            op = self.avancer()
            return noeud("unary", op, op="not", operand=self.not_expr())
        return self.comparison()

    def comparison(self):
        gauche = self.arith()
        if self.courant["type"] == "OPERATOR" and self.courant["lexeme"] in COMP_OPS:
            op = self.avancer()
            droite = self.arith()
            gauche = noeud("binary", op, op=op["lexeme"], left=gauche, right=droite)
            if self.courant["type"] == "OPERATOR" and self.courant["lexeme"] in COMP_OPS:
                self.erreur("comparaison non associative : combinez-les avec 'and'")
        return gauche

    def arith(self):
        return self.binaire(self.term, {"+", "-"})

    def term(self):
        return self.binaire(self.factor, {"*", "/", "%"})

    def factor(self):
        tok = self.courant
        if tok["type"] == "INT":
            self.avancer()
            return noeud("literal", tok, type="int", value=int(tok["lexeme"]))
        if tok["type"] == "FLOAT":
            self.avancer()
            return noeud("literal", tok, type="float", value=float(tok["lexeme"]))
        if tok["type"] == "STRING":
            self.avancer()
            return noeud("literal", tok, type="string", value=tok["lexeme"][1:-1])
        if self.est("true") or self.est("false"):
            self.avancer()
            return noeud("literal", tok, type="bool", value=tok["lexeme"] == "true")
        if tok["type"] == "IDENT":
            if self.tokens[self.i + 1]["lexeme"] == "(":
                return self.appel()
            self.avancer()
            return noeud("var", tok, name=tok["lexeme"])
        if self.est("("):
            self.avancer()
            e = self.expr()
            self.match(")")
            return e
        if self.est("-"):
            self.avancer()
            return noeud("unary", tok, op="-", operand=self.factor())
        self.erreur(f"expression attendue, mais {self.decrire()} trouvé")

    def appel(self):
        nom = self.match_type("IDENT", "nom de fonction")
        self.match("(")
        args = []
        if not self.est(")"):
            args.append(self.expr())
            while self.est(","):
                self.avancer()
                args.append(self.expr())
        self.match(")")
        return noeud("call", nom, name=nom["lexeme"], args=args)


def analyser_syntaxiquement(tokens):
    """Retourne (ast, erreurs_syntaxiques)."""
    return Parser(tokens).parse()


# ---------- Tests ----------

TESTS = [
   
    ("Exemple complet", '''func square(x : int) : int {
    return x * x;
}
let n : int = 0;
let total : int = 0;
read(n);
for (let i : int = 1; i <= n; i = i + 1) {
    if (i % 2 == 0) { total = total + square(i); }
    elif (i == 7) { break; }
    else { continue; }
}
while (total > 100) { total = total - 100; }
show(total);''', 0),
    ("Déclarations et expressions", "let a : float = (1 + 2) * 3.5 - 4 / 2;\nlet b : bool = not a == 2.0 and true or false;", 0),
    ("Entrée/sortie et appel", 'show("salut");\nread(n);\nf(1, 2 + 3);', 0),
    ("Fonction sans type de retour", 'func hello() { show("hi"); return; }', 0),
    ("; manquant", "let x : int = 5", 1),
    ("Expression incomplète", "show(a + );", 1),
    (": manquant dans let", "let x int = 5;", 1),
    (") manquante", "if (a > 1 { show(a); }", 1),
    ("Accolades obligatoires", "while (x < 3) show(x);", 1),
    ("Comparaison chaînée", "let a : bool = 1 < 2 < 3;", 1),
    ("Bloc non fermé", "if (a) { show(a);", 1),
    ("Affectation sans valeur", "x = ;", 1),
    ("else sans if", "else { show(1); }", 1),
    ("for incomplet", "for (i = 0; i < 3) { }", 1),
    ("Fonction imbriquée", "func f() { func g() { } }", 1),
    ("Trois erreurs, trois lignes", "let x int = 5;\nshow(x +);\nlet y : int = ;", 3),
]

if __name__ == "__main__":
    reussis = 0
    for description, code, attendu in TESTS:
        tokens, _ = analyser_lexicalement(code)
        _, erreurs = analyser_syntaxiquement(tokens)
        ok = len(erreurs) == attendu
        reussis += ok
        verdict = "Acceptée" if not erreurs else "Refusée "
        print(f"[{'OK' if ok else 'ÉCHEC'}] {verdict} | {description}")
        for e in erreurs:
            print(f"        Ligne {e['ligne']}, colonne {e['colonne']} : {e['message']}")
    print(f"\n{reussis}/{len(TESTS)} tests conformes")
