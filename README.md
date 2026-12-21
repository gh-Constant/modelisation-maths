# Modélisations mathématiques (BUT3) - Constant Suchet

Rendu du module de Christophe Guyeux. Le dépôt contient deux choses séparées :

- `tp/` : mes solutions des 3 TP, dans les carnets fournis (complétés et exécutés)
- `projet/` : le projet perso (voir `projet/README.md`)

## Les TP

| Carnet | Sujet | En plus de l'énoncé |
|---|---|---|
| `tp/TP1_matrice_svd.ipynb` | SVD, rang k, Eckart-Young, rang effectif, puissance itérée | image qui se compresse bien vs la même tournée de 30°, comparaison avec JPEG |
| `tp/TP2_marche_aleatoire.ipynb` | matrices de transition, PageRank, bigrammes, entropie | PageRank avec gestion des puits (comparé à networkx), PageRank sur les Misérables, entropie croisée sur une fable jamais vue + lissage |
| `tp/TP3_gradient_bifurcation.ipynb` | différences finies, nombres duaux, descente, seuil 2/L, bifurcations | plusieurs départs pour la bifurcation, duaux avec cos/log/sqrt, pas optimal 2/(L+μ) |

Dans chaque carnet j'ai remis en haut le code donné sur le site (sinon le carnet ne tourne pas tout seul), puis pour chaque exercice : la question du prof, mon code, ma réponse. Les "essais perso" sont à la fin.

Quelques endroits où je ne trouve pas exactement le corrigé, et pourquoi (c'est expliqué dans les carnets) :
- TP1 ex 4.1 : le seuil de stockage, je trouve k = 277 et pas 276 (question de < ou ≤)
- TP2 ex 5.2 : 3.9814 au lieu de 3.9813 (on ne compte pas les lettres sur le même nombre de caractères)
- TP3 ex 1.1 : le "meilleur h" dépend de la grille utilisée, je retrouve le corrigé avec 20 points par décade
- TP3 ex 5.2 : à η = 2.8 l'écart dépend des arrondis du départ, c'est le régime chaotique

## Lancer

Python 3.10 ou plus.

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
jupyter lab
```

Puis ouvrir les carnets dans `tp/`. Rien à télécharger, l'image vient de matplotlib et le corpus est dans le code.

## Utilisation de l'IA

J'ai utilisé Claude pour m'aider à écrire le code et à mettre en forme les réponses. J'ai relancé tous les carnets et comparé chaque résultat aux valeurs attendues de l'énoncé, les écarts sont expliqués au-dessus.
