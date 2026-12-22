"""Gestionnaire de tâches en ligne de commande.

Les tâches sont enregistrées dans un fichier JSON (taches.json par défaut).

Exemples :
    python src/taches.py ajouter "Réviser les maths" --priorite haute --echeance 2026-12-30
    python src/taches.py lister
    python src/taches.py lister --toutes
    python src/taches.py terminer 2
    python src/taches.py supprimer 3
    python src/taches.py chercher maths
    python src/taches.py stats
"""

import argparse
import json
import os
import sys
from datetime import date

FICHIER_DEFAUT = "taches.json"
PRIORITES = ["basse", "normale", "haute"]


# --- Sauvegarde -------------------------------------------------------------

def charger(chemin):
    """Lit les tâches depuis le fichier JSON. Retourne [] si le fichier n'existe pas."""
    if not os.path.exists(chemin):
        return []
    with open(chemin, encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            print(f"Attention : {chemin} est illisible, on repart d'une liste vide.", file=sys.stderr)
            return []


def sauvegarder(taches, chemin):
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(taches, f, ensure_ascii=False, indent=2)


# --- Logique ----------------------------------------------------------------

def prochain_id(taches):
    return max((t["id"] for t in taches), default=0) + 1


def ajouter(taches, titre, priorite="normale", echeance=None):
    titre = titre.strip()
    if not titre:
        raise ValueError("Le titre ne peut pas être vide.")
    if priorite not in PRIORITES:
        raise ValueError(f"Priorité inconnue : {priorite} (choix : {', '.join(PRIORITES)}).")
    if echeance is not None:
        date.fromisoformat(echeance)  # lève ValueError si la date est mal écrite
    tache = {
        "id": prochain_id(taches),
        "titre": titre,
        "priorite": priorite,
        "echeance": echeance,
        "faite": False,
        "creee_le": date.today().isoformat(),
    }
    taches.append(tache)
    return tache


def trouver(taches, identifiant):
    for t in taches:
        if t["id"] == identifiant:
            return t
    raise KeyError(f"Aucune tâche avec le numéro {identifiant}.")


def terminer(taches, identifiant):
    t = trouver(taches, identifiant)
    t["faite"] = True
    return t


def supprimer(taches, identifiant):
    t = trouver(taches, identifiant)
    taches.remove(t)
    return t


def trier(taches):
    """Non faites d'abord, puis priorité haute avant basse, puis échéance la plus proche."""
    def cle(t):
        return (
            t["faite"],
            -PRIORITES.index(t["priorite"]),
            t["echeance"] or "9999-12-31",
            t["id"],
        )
    return sorted(taches, key=cle)


def chercher(taches, mot):
    mot = mot.lower()
    return [t for t in taches if mot in t["titre"].lower()]


def stats(taches, aujourd_hui=None):
    aujourd_hui = aujourd_hui or date.today().isoformat()
    total = len(taches)
    faites = sum(t["faite"] for t in taches)
    en_retard = sum(
        1 for t in taches if not t["faite"] and t["echeance"] and t["echeance"] < aujourd_hui
    )
    return {"total": total, "faites": faites, "restantes": total - faites, "en_retard": en_retard}


# --- Affichage --------------------------------------------------------------

SYMBOLES = {"haute": "!!!", "normale": " ! ", "basse": "   "}


def formater(t, aujourd_hui=None):
    aujourd_hui = aujourd_hui or date.today().isoformat()
    case = "[x]" if t["faite"] else "[ ]"
    ligne = f"{t['id']:>3}. {case} {SYMBOLES[t['priorite']]} {t['titre']}"
    if t["echeance"]:
        ligne += f"  (pour le {t['echeance']})"
        if not t["faite"] and t["echeance"] < aujourd_hui:
            ligne += "  EN RETARD"
    return ligne


def afficher(taches):
    if not taches:
        print("Aucune tâche.")
        return
    for t in trier(taches):
        print(formater(t))


# --- Ligne de commande ------------------------------------------------------

def construire_parser():
    p = argparse.ArgumentParser(description="Gestionnaire de tâches en ligne de commande")
    p.add_argument("--fichier", default=FICHIER_DEFAUT, help="fichier JSON des tâches")
    sous = p.add_subparsers(dest="commande", required=True)

    a = sous.add_parser("ajouter", help="ajouter une tâche")
    a.add_argument("titre")
    a.add_argument("--priorite", choices=PRIORITES, default="normale")
    a.add_argument("--echeance", help="date au format AAAA-MM-JJ")

    l = sous.add_parser("lister", help="lister les tâches")
    l.add_argument("--toutes", action="store_true", help="inclure les tâches terminées")

    for nom, aide in (("terminer", "marquer une tâche comme faite"), ("supprimer", "supprimer une tâche")):
        s = sous.add_parser(nom, help=aide)
        s.add_argument("id", type=int)

    c = sous.add_parser("chercher", help="chercher un mot dans les titres")
    c.add_argument("mot")

    sous.add_parser("stats", help="afficher un résumé")
    return p


def main(argv=None):
    args = construire_parser().parse_args(argv)
    taches = charger(args.fichier)
    try:
        if args.commande == "ajouter":
            t = ajouter(taches, args.titre, args.priorite, args.echeance)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} ajoutée : {t['titre']}")
        elif args.commande == "lister":
            visibles = taches if args.toutes else [t for t in taches if not t["faite"]]
            afficher(visibles)
        elif args.commande == "terminer":
            t = terminer(taches, args.id)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} terminée : {t['titre']}")
        elif args.commande == "supprimer":
            t = supprimer(taches, args.id)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} supprimée : {t['titre']}")
        elif args.commande == "chercher":
            afficher(chercher(taches, args.mot))
        elif args.commande == "stats":
            s = stats(taches)
            print(f"{s['total']} tâche(s) : {s['faites']} faite(s), {s['restantes']} restante(s), "
                  f"{s['en_retard']} en retard.")
    except (KeyError, ValueError) as e:
        print("Erreur :", e.args[0] if e.args else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
