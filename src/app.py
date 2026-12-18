import streamlit as st

from lexer import analyser_lexicalement
from parser import analyser_syntaxiquement
from semantic import analyser_semantiquement

EXEMPLES = {
    "Programme valide": '''func square(x : int) : int {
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
''',
    "Erreurs lexicales": '''let n : int = 12abc;      // nombre invalide
let s : string = "hello;  // chaîne non fermée
let x : int = 5 @ 2;      // caractère illégal
''',
    "Erreurs syntaxiques": '''let x int = 5;            // ':' manquant
show(x + );               // expression incomplète
if (x > 1 {               // ')' manquante
    show(x);
}
let y : int = 3           // ';' manquant
''',
    "Erreurs sémantiques": '''let a : int = "texte";     // type incompatible
show(b);                  // variable non déclarée
let a : int = 2;          // double déclaration
if (a + 1) { }            // condition non booléenne
let r : float = 5.0 % 2;  // % réservé aux entiers
break;                    // break hors boucle
''',
    "Éditeur vide": "",
}

st.set_page_config(page_title="Codex Compiler", page_icon="🛠️", layout="wide")


def charger_exemple():
    st.session_state.code = EXEMPLES[st.session_state.exemple]


if "code" not in st.session_state:
    st.session_state.code = EXEMPLES["Programme valide"]


def analyser(code):
    """Enchaîne les trois analyses. Retourne un dictionnaire de résultats."""
    tokens, err_lex = analyser_lexicalement(code)
    ast, err_syn = analyser_syntaxiquement(tokens)
    err_sem, sem_faite = [], False
    if not err_lex and not err_syn:       # l'AST n'est fiable que sans erreur avant
        err_sem = analyser_semantiquement(ast)
        sem_faite = True
    return {"tokens": tokens, "ast": ast, "lex": err_lex, "syn": err_syn,
            "sem": err_sem, "sem_faite": sem_faite}


def tableau_erreurs(res):
    lignes = []
    for phase, cle in (("Lexicale", "lex"), ("Syntaxique", "syn"), ("Sémantique", "sem")):
        for e in res[cle]:
            lignes.append({"Phase": phase, "Ligne": e["ligne"],
                           "Colonne": e["colonne"], "Message": e["message"]})
    return lignes


# ---------- Interface ----------

st.title("Codex Compiler")
st.caption("Mini-langage Codex (.cdx) : analyse lexicale, syntaxique et sémantique")

st.selectbox("Exemples", list(EXEMPLES), key="exemple", on_change=charger_exemple)
st.text_area("Code source", key="code", height=340)
lancer = st.button("Analyze", type="primary")

if lancer:
    res = analyser(st.session_state.code)
    erreurs = tableau_erreurs(res)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tokens", len(res["tokens"]) - 1)
    c2.metric("Erreurs lexicales", len(res["lex"]))
    c3.metric("Erreurs syntaxiques", len(res["syn"]))
    c4.metric("Erreurs sémantiques", len(res["sem"]) if res["sem_faite"] else "—")

    if not erreurs:
        st.success("Programme valide : aucune erreur détectée.")
    else:
        st.error(f"{len(erreurs)} erreur(s) détectée(s).")
        if not res["sem_faite"]:
            st.info("L'analyse sémantique n'est lancée que si le programme est "
                    "lexicalement et syntaxiquement correct.")

    onglet_tokens, onglet_erreurs, onglet_ast = st.tabs(
        ["Tokens", "Panneau d'erreurs", "Arbre syntaxique (AST)"])

    with onglet_tokens:
        st.dataframe([{"Ligne": t["ligne"], "Colonne": t["colonne"],
                       "Type": t["type"], "Lexème": t["lexeme"]}
                      for t in res["tokens"]], hide_index=True)

    with onglet_erreurs:
        if erreurs:
            st.dataframe(erreurs, hide_index=True)
        else:
            st.write("Aucune erreur.")

    with onglet_ast:
        if res["syn"] or res["lex"]:
            st.write("AST incomplet : le programme contient des erreurs.")
        st.json(res["ast"], expanded=False)