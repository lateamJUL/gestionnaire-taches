"""Gestionnaire de tâches en ligne de commande.

Les tâches sont enregistrées dans un fichier JSON (taches.json par défaut).

Exemples :
    python src/taches.py ajouter "Réviser les maths" --priorite haute --echeance 2026-12-30
    python src/taches.py lister
    python src/taches.py terminer 2
    python src/taches.py supprimer 3
"""

import argparse
import json
import os
import sys
from datetime import date

FICHIER_DEFAUT = "taches.json"
PRIORITES = ["basse", "normale", "haute"]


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


def afficher(taches):
    if not taches:
        print("Aucune tâche.")
        return
    for t in taches:
        case = "[x]" if t["faite"] else "[ ]"
        ligne = f"{t['id']:>3}. {case} {t['titre']} ({t['priorite']})"
        if t["echeance"]:
            ligne += f"  pour le {t['echeance']}"
        print(ligne)


def main(argv=None):
    p = argparse.ArgumentParser(description="Gestionnaire de tâches en ligne de commande")
    p.add_argument("--fichier", default=FICHIER_DEFAUT)
    sous = p.add_subparsers(dest="commande", required=True)
    a = sous.add_parser("ajouter", help="ajouter une tâche")
    a.add_argument("titre")
    a.add_argument("--priorite", choices=PRIORITES, default="normale")
    a.add_argument("--echeance", help="date au format AAAA-MM-JJ")
    sous.add_parser("lister", help="lister les tâches")
    for nom, aide in (("terminer", "marquer une tâche comme faite"), ("supprimer", "supprimer une tâche")):
        s = sous.add_parser(nom, help=aide)
        s.add_argument("id", type=int)
    args = p.parse_args(argv)

    taches = charger(args.fichier)
    try:
        if args.commande == "ajouter":
            t = ajouter(taches, args.titre, args.priorite, args.echeance)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} ajoutée : {t['titre']}")
        elif args.commande == "lister":
            afficher(taches)
        elif args.commande == "terminer":
            t = terminer(taches, args.id)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} terminée : {t['titre']}")
        elif args.commande == "supprimer":
            t = supprimer(taches, args.id)
            sauvegarder(taches, args.fichier)
            print(f"Tâche {t['id']} supprimée : {t['titre']}")
    except (KeyError, ValueError) as e:
        print("Erreur :", e.args[0] if e.args else e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
