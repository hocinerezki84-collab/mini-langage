from lexer import analyser_lexicalement
from parser import analyser_syntaxiquement

NUMERIQUES = {"int", "float"}


def compatible(cible, valeur):
    """Peut-on affecter une valeur de type `valeur` à un type `cible` ?"""
    return valeur == "error" or cible == valeur or (cible == "float" and valeur == "int")


class Analyseur:
    def __init__(self):
        self.erreurs = []
        self.portees = [{}]       
        self.fonctions = {}       
        self.fonction = None      
        self.boucles = 0          

    # ---------- outils ----------

    def erreur(self, noeud, message):
        self.erreurs.append({"message": message, "ligne": noeud["ligne"],
                             "colonne": noeud["colonne"]})

    def pousser(self):
        self.portees.append({})

    def depiler(self):
        self.portees.pop()

    def chercher(self, nom):
        for portee in reversed(self.portees):
            if nom in portee:
                return portee[nom]
        return None

    def declarer(self, noeud, nom, type_):
        if nom in self.portees[-1]:
            self.erreur(noeud, f"variable '{nom}' déjà déclarée dans ce bloc")
        else:
            self.portees[-1][nom] = type_

    def visiter(self, noeud):
        getattr(self, "v_" + noeud["node"])(noeud)

    # ---------- programme ----------

    def analyser(self, programme):
    
        for item in programme["items"]:
            if item["node"] == "func":
                if item["name"] in self.fonctions:
                    self.erreur(item, f"fonction '{item['name']}' déjà définie")
                else:
                    self.fonctions[item["name"]] = {
                        "params": [p["type"] for p in item["params"]],
                        "return": item["return_type"],
                    }
        # 2e passe : analyse
        for item in programme["items"]:
            self.visiter(item)
        self.erreurs.sort(key=lambda e: (e["ligne"], e["colonne"]))
        return self.erreurs

    # ---------- instructions ----------

    def v_func(self, n):
        self.fonction = {"return": n["return_type"]}
        self.pousser()
        vus = set()
        for p in n["params"]:
            if p["name"] in vus:
                self.erreur(p, f"paramètre '{p['name']}' en double")
            else:
                vus.add(p["name"])
                self.declarer(p, p["name"], p["type"])
        for instruction in n["body"]["body"]:
            self.visiter(instruction)
        self.depiler()
        self.fonction = None

    def v_block(self, n):
        self.pousser()
        for instruction in n["body"]:
            self.visiter(instruction)
        self.depiler()

    def v_let(self, n):
        if n["init"] is not None:
            t = self.type_expr(n["init"])
            if not compatible(n["type"], t):
                self.erreur(n["init"], f"impossible d'affecter {t} à '{n['name']}' (type {n['type']})")
        self.declarer(n, n["name"], n["type"])

    def v_assign(self, n):
        cible = self.chercher(n["name"])
        t = self.type_expr(n["value"])
        if cible is None:
            self.erreur(n, f"variable '{n['name']}' non déclarée")
        elif not compatible(cible, t):
            self.erreur(n["value"], f"impossible d'affecter {t} à '{n['name']}' (type {cible})")

    def v_call(self, n):
        self.appel(n, expression=False)

    def v_show(self, n):
        self.type_expr(n["expr"])

    def v_read(self, n):
        if self.chercher(n["name"]) is None:
            self.erreur(n, f"variable '{n['name']}' non déclarée")

    def condition(self, expr, contexte):
        t = self.type_expr(expr)
        if t not in ("bool", "error"):
            self.erreur(expr, f"la condition de '{contexte}' doit être bool, trouvé {t}")

    def v_if(self, n):
        for i, branche in enumerate(n["branches"]):
            self.condition(branche["cond"], "if" if i == 0 else "elif")
            self.visiter(branche["body"])
        if n["else_body"] is not None:
            self.visiter(n["else_body"])

    def v_while(self, n):
        self.condition(n["cond"], "while")
        self.boucles += 1
        self.visiter(n["body"])
        self.boucles -= 1

    def v_for(self, n):
        self.pousser()                    
        self.visiter(n["init"])
        self.condition(n["cond"], "for")
        self.visiter(n["update"])
        self.boucles += 1
        self.visiter(n["body"])
        self.boucles -= 1
        self.depiler()

    def v_return(self, n):
        if self.fonction is None:
            self.erreur(n, "'return' en dehors d'une fonction")
            return
        attendu = self.fonction["return"]
        if n["value"] is None:
            if attendu is not None:
                self.erreur(n, f"'return' sans valeur dans une fonction de type {attendu}")
            return
        t = self.type_expr(n["value"])
        if attendu is None:
            self.erreur(n, "cette fonction n'a pas de type de retour : 'return' ne peut pas renvoyer de valeur")
        elif not compatible(attendu, t):
            self.erreur(n["value"], f"'return' de type {t} dans une fonction de type {attendu}")

    def v_break(self, n):
        if self.boucles == 0:
            self.erreur(n, "'break' en dehors d'une boucle")

    def v_continue(self, n):
        if self.boucles == 0:
            self.erreur(n, "'continue' en dehors d'une boucle")

    

    def type_expr(self, n):
        genre = n["node"]
        if genre == "literal":
            return n["type"]
        if genre == "var":
            t = self.chercher(n["name"])
            if t is None:
                self.erreur(n, f"variable '{n['name']}' non déclarée")
                return "error"
            return t
        if genre == "call":
            return self.appel(n, expression=True)
        if genre == "unary":
            return self.type_unaire(n)
        return self.type_binaire(n)

    def type_unaire(self, n):
        t = self.type_expr(n["operand"])
        if n["op"] == "not":
            if t not in ("bool", "error"):
                self.erreur(n, f"'not' n'accepte qu'un bool (trouvé {t})")
            return "bool"
        if t not in NUMERIQUES:
            if t != "error":
                self.erreur(n, f"le '-' unaire n'accepte qu'un nombre (trouvé {t})")
            return "error"
        return t

    def type_binaire(self, n):
        op = n["op"]
        a, b = self.type_expr(n["left"]), self.type_expr(n["right"])
        inconnu = "error" in (a, b)       

        if op in ("and", "or"):
            if not inconnu and (a != "bool" or b != "bool"):
                self.erreur(n, f"'{op}' n'accepte que des bool (trouvé {a} et {b})")
            return "bool"
        if op in ("==", "!="):
            if not inconnu and not (a == b or (a in NUMERIQUES and b in NUMERIQUES)):
                self.erreur(n, f"comparaison '{op}' impossible entre {a} et {b}")
            return "bool"
        if op in ("<", ">", "<=", ">="):
            if not inconnu and not (a in NUMERIQUES and b in NUMERIQUES):
                self.erreur(n, f"'{op}' n'accepte que des nombres (trouvé {a} et {b})")
            return "bool"

        # arithmétique : + - * / %
        if inconnu:
            return "error"
        if op == "%" and (a != "int" or b != "int"):
            self.erreur(n, f"'%' n'accepte que des int (trouvé {a} et {b})")
            return "error"
        if op == "+" and a == b == "string":
            return "string"
        if a in NUMERIQUES and b in NUMERIQUES:
            droite = n["right"]
            if op in ("/", "%") and droite["node"] == "literal" and droite["value"] == 0:
                self.erreur(n, "division par zéro")
            if op == "%":
                return "int"
            return "float" if "float" in (a, b) else "int"
        self.erreur(n, f"opérateur '{op}' invalide entre {a} et {b}")
        return "error"

    def appel(self, n, expression):
        nom = n["name"]
        types_args = [self.type_expr(a) for a in n["args"]]
        f = self.fonctions.get(nom)
        if f is None:
            self.erreur(n, f"fonction '{nom}' non définie")
            return "error"
        if len(types_args) != len(f["params"]):
            self.erreur(n, f"'{nom}' attend {len(f['params'])} argument(s), {len(types_args)} fourni(s)")
        else:
            for i, (attendu, t) in enumerate(zip(f["params"], types_args)):
                if not compatible(attendu, t):
                    self.erreur(n["args"][i], f"argument {i + 1} de '{nom}' : {attendu} attendu, {t} trouvé")
        if f["return"] is None:
            if expression:
                self.erreur(n, f"la fonction '{nom}' ne retourne aucune valeur")
                return "error"
            return "void"
        return f["return"]


def analyser_semantiquement(ast):
    """Retourne la liste des erreurs sémantiques."""
    return Analyseur().analyser(ast)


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
    ("int promu en float", "let a : float = 3;\nlet b : float = a * 2 + 1;\nshow(b / 2);", 0),
    ("Concaténation", 'let s : string = "a" + "b";\nshow(s);', 0),
    ("Portées imbriquées", 'let x : int = 1;\nif (x == 1) { let x : string = "a"; show(x); }\nshow(x + 1);', 0),
    ("Appel avant définition", "show(double(2));\nfunc double(n : int) : int { return n * 2; }", 0),
    ("Récursivité", "func fact(n : int) : int { if (n <= 1) { return 1; } return n * fact(n - 1); }", 0),
    ("1 == 1.0 accepté", "let b : bool = 1 == 1.0;", 0),
    ("Fonction sans retour", 'func hi() { show("hi"); }\nhi();', 0),
    ("Variable non déclarée", "show(y);", 1),
    ("Déclaration en double", "let x : int = 1;\nlet x : int = 2;", 1),
    ("string dans int", 'let x : int = "hello";', 1),
    ("float dans int", "let x : int = 3.5;", 1),
    ("Affectation incompatible", "let x : int = 1;\nx = true;", 1),
    ("% sur float", "let a : float = 5.0 % 2;", 1),
    ("+ string et int", 'let s : string = "a" + 1;', 1),
    ("and sur non-bool", "let b : bool = 1 and true;", 1),
    ("not sur non-bool", "let b : bool = not 5;", 1),
    ("Condition non bool", "let x : int = 1;\nif (x + 1) { }", 1),
    ("< sur des strings", 'let b : bool = "a" < "b";', 1),
    ("== de types différents", 'let b : bool = 1 == "a";', 1),
    ("Mauvais nombre d'arguments", "func f(a : int) : int { return a; }\nshow(f(1, 2));", 1),
    ("Mauvais type d'argument", 'func f(a : int) : int { return a; }\nshow(f("a"));', 1),
    ("Fonction void dans une expression", "func hi() { }\nlet a : int = hi();", 1),
    ("Fonction non définie", "show(g(1));", 1),
    ("return hors fonction", "return 5;", 1),
    ("return de mauvais type", 'func f() : int { return "a"; }', 1),
    ("return; dans fonction int", "func f() : int { return; }", 1),
    ("break hors boucle", "break;", 1),
    ("read non déclaré", "read(z);", 1),
    ("Division par zéro", "let a : int = 5 / 0;", 1),
    ("Variable du for hors portée", "for (let i : int = 0; i < 3; i = i + 1) { }\nshow(i);", 1),
    ("Pas de cascade", "let a : int = y + 1;", 1),
    ("Trois erreurs", 'let a : int = "x";\nshow(b);\nbreak;', 3),
]

if __name__ == "__main__":
    reussis = 0
    for description, code, attendu in TESTS:
        tokens, err_lex = analyser_lexicalement(code)
        ast, err_syn = analyser_syntaxiquement(tokens)
        assert not err_lex and not err_syn, f"{description} : erreur lex/syntaxe inattendue"
        erreurs = analyser_semantiquement(ast)
        ok = len(erreurs) == attendu
        reussis += ok
        verdict = "Acceptée" if not erreurs else "Refusée "
        print(f"[{'OK' if ok else 'ÉCHEC'}] {verdict} | {description}")
        for e in erreurs:
            print(f"        Ligne {e['ligne']}, colonne {e['colonne']} : {e['message']}")
    print(f"\n{reussis}/{len(TESTS)} tests conformes")
