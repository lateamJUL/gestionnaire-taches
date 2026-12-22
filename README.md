# Gestionnaire de tâches (Python)

Projet réalisé par **Martin Balsse** (EPF, 2A Montpellier) pour le TP guidé
« Utiliser GitHub pour gérer et suivre un projet informatique » (Culture Numérique 3).

## Contexte

On a tous une liste de choses à faire : devoirs, rendus, courses… Ce projet est un petit
gestionnaire de tâches qui s'utilise dans le terminal. Il sert aussi de support pour pratiquer
Git et GitHub : dépôt, commits réguliers, historique et version figée avec un tag.

## Objectifs

- Écrire un outil simple mais réellement utilisable au quotidien.
- Garder les tâches d'une utilisation à l'autre grâce à un fichier JSON.
- Séparer la logique (ajout, tri, recherche…) de l'affichage pour pouvoir la tester.
- Suivre le développement avec des commits courts et explicites, puis livrer la version `v1.0`.

## Fonctionnalités réalisées

- `ajouter` une tâche avec une priorité (`basse`, `normale`, `haute`) et une échéance facultative (AAAA-MM-JJ).
- `lister` les tâches à faire, ou toutes les tâches avec `--toutes`, triées : priorité haute d'abord, puis échéance la plus proche.
- `terminer` et `supprimer` une tâche par son numéro.
- `chercher` un mot dans les titres.
- `stats` : nombre de tâches faites, restantes et en retard.
- Signalement des tâches **EN RETARD**.
- Messages d'erreur clairs (numéro inconnu, date mal écrite, titre vide…).
- Sauvegarde automatique dans `taches.json` (autre fichier possible avec `--fichier`).
- Tests unitaires avec `unittest`.

## Technologies utilisées

- Python 3 (bibliothèque standard uniquement : `argparse`, `json`, `datetime`, `unittest`)
- Git et GitHub

## Organisation

```
gestionnaire-taches/
├── src/
│   └── taches.py        # le programme
├── tests/
│   └── test_taches.py   # tests unitaires
├── .gitignore
└── README.md
```

## Ouvrir et exécuter

Il faut Python 3.8 ou plus récent. Aucune installation supplémentaire n'est nécessaire.

```bash
git clone https://github.com/lateamJUL/gestionnaire-taches.git
cd gestionnaire-taches
python src/taches.py --help
```

Lancer les tests :

```bash
python -m unittest discover -s tests -v
```

## Exemple d'utilisation

```
$ python src/taches.py ajouter "Réviser les maths" --priorite haute --echeance 2026-12-30
Tâche 1 ajoutée : Réviser les maths
$ python src/taches.py ajouter "Rendre le TP GitHub" --echeance 2026-12-24
Tâche 2 ajoutée : Rendre le TP GitHub
$ python src/taches.py ajouter "Acheter un cadeau" --priorite basse
Tâche 3 ajoutée : Acheter un cadeau
$ python src/taches.py lister
  1. [ ] !!! Réviser les maths  (pour le 2026-12-30)
  2. [ ]  !  Rendre le TP GitHub  (pour le 2026-12-24)
  3. [ ]     Acheter un cadeau
$ python src/taches.py terminer 2
Tâche 2 terminée : Rendre le TP GitHub
$ python src/taches.py stats
3 tâche(s) : 1 faite(s), 2 restante(s), 0 en retard.
```
