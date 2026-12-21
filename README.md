# Modélisations mathématiques (BUT3) - Constant Suchet

Rendu du module de Christophe Guyeux. Le dépôt contient deux parties distinctes :

- `tp/` : mes solutions aux 3 TP dans les carnets fournis (complétés, exécutés et prolongés par des essais personnels)
- `projet/` : le projet personnel, un recommandeur de cartes Clash Royale par SVD tronquée et PageRank personnalisé (voir [`projet/README.md`](projet/README.md))

## Les TP

| Carnet | Sujet | Essais personnels (au-delà de l'énoncé) |
|---|---|---|
| [`tp/TP1_matrice_svd.ipynb`](tp/TP1_matrice_svd.ipynb) | SVD, rang *k*, Eckart-Young, rang effectif, puissance itérée | Effet d'une rotation de 30° sur le rang d'une image géométrique, courbe débit-distorsion SVD (`float32`/`float64`) vs JPEG, débruitage par troncature (courbe en U et seuil de Marchenko-Pastur), déflation sur puissance itérée pour `S[:10]` |
| [`tp/TP2_marche_aleatoire.ipynb`](tp/TP2_marche_aleatoire.ipynb) | Matrices de transition, PageRank, bigrammes, entropie | Gestion des nœuds puits dans PageRank (comparée à `networkx`), PageRank pondéré sur *Les Misérables* + comparaison au degré pondéré + personnalisation par personnage, entropie croisée sur texte inconnu avec lissage de Laplace et comparaison bigrammes / trigrammes |
| [`tp/TP3_gradient_bifurcation.ipynb`](tp/TP3_gradient_bifurcation.ipynb) | Différences finies, nombres duaux, descente de gradient, seuil 2/L, bifurcations | Encadré « départ malheureux » (`0.4` vs `0.4 + 1e-12`), exposant de Lyapunov superposé au diagramme de bifurcation, extension des duaux (`cos`, `log`, `sqrt`, négation) et limite en 0, pas optimal `2/(L+μ)` vs momentum de Polyak sur `κ = 100` et Rosenbrock |

Dans chaque carnet, le code donné sur le site est repris en haut pour que le carnet soit autonome, suivi de chaque exercice (énoncé, code, réponse) puis d'une section `Essais perso` en fin de carnet.

Quelques écarts observés par rapport aux valeurs indicatives du corrigé (expliqués dans les carnets) :
- **TP1 ex 4.1** : le seuil de stockage bascule à `k = 277` au lieu de `276` (`276 × 1113 = 307 188 ≤ 307 200`, dépassement à `277`).
- **TP2 ex 5.2** : `3.9814` au lieu de `3.9813` bits selon que les fréquences sont comptées sur les `1229` caractères ou les `1228` lettres de départ.
- **TP3 ex 1.1** : le pas optimal des différences finies oscille en dents de scie selon la grille (`20 pts/décade` retrouve exactement le corrigé).
- **TP3 ex 5.2** : à `η = 2.8`, l'écart après 50 itérations vaut `4.7e-07` contre `5.2e-06` dans le corrigé, car le régime chaotique amplifie les arrondis du calcul initial.

## Le projet

Les détails sont dans [`projet/README.md`](projet/README.md). En bref : 20 052 decks Clash Royale récupérés par l'API officielle, une matrice decks × cartes, une SVD tronquée qui retrouve les archétypes et devine la carte qui manque à un deck, testée sur des decks mis de côté et comparée à une marche aléatoire sur le graphe des cartes.

## Lancer

Python 3.10 ou plus (testé sous Python 3.12).

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -r requirements.txt
jupyter lab
```

Ouvrir ensuite les carnets dans `tp/`, et `projet/recommandeur.ipynb` pour le projet (les données sont dans `projet/data/`). Aucun téléchargement externe n'est nécessaire : l'image vient de `matplotlib`, le graphe des *Misérables* de `networkx`, et le corpus des fables est inclus dans le carnet.

## Utilisation de l'IA

Un assistant IA a été utilisé pour aider à rédiger et structurer le code ainsi que pour explorer et formuler certains essais personnels. Pour le projet, il a aussi servi à écrire le script de collecte et à structurer le carnet ; les chiffres cités dans les réponses ont été relus sur les sorties du carnet. L'ensemble des trois carnets de TP a été réexécuté de bout en bout, chaque sortie numérique a été comparée aux résultats attendus de l'énoncé et aux formules théoriques, et les écarts ou limites rencontrés ont été vérifiés et expliqués dans les cellules de réponse.
