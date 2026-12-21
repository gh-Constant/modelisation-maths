# Projet perso : retrouver la carte qui manque à un deck Clash Royale

Un deck de Clash Royale, c'est 8 cartes choisies parmi un peu plus de 120. Les joueurs ne les mettent pas au hasard : certaines cartes vont presque toujours ensemble (Golem + Night Witch, Goblin Barrel + Princess…). J'écris tous les decks dans une matrice et je regarde si une SVD tronquée, comme celle du TP1 sur l'image, retrouve ces familles toute seule et devine la 8e carte d'un deck dont on donne 7 cartes. Je compare avec une marche aléatoire sur le graphe des cartes (PageRank personnalisé, TP2).

## Fichiers

| Fichier | Rôle |
|---|---|
| [`recommandeur.ipynb`](recommandeur.ipynb) | le carnet du projet, avec le code, les graphiques, les réponses et les limites |
| [`collecte.py`](collecte.py) | le script qui a récupéré les decks par l'API officielle |
| `data/decks.csv` | 20 052 decks (date, mode, résultat, 8 cartes), sans aucun tag de joueur |
| `data/cartes.json` | la liste des cartes renvoyée par l'API |

## Lancer

Depuis la racine du dépôt, une fois l'environnement installé (voir le README principal) :

```bash
jupyter lab projet/recommandeur.ipynb
```

Le carnet tourne en quelques secondes et n'a pas besoin de clé API, puisque les données sont dans `data/`. Pour refaire une collecte, il faut une clé de https://developer.clashroyale.com, liée à l'IP de la machine qui lance le script :

```bash
export CR_API_KEY="..."   # ou mettre la clé dans ~/.cr_api_key
python projet/collecte.py --max-decks 20000
```

## Démarche

1. On construit la matrice `M` : une ligne par deck différent (3 748), une colonne par carte (183, les versions évoluées comptées à part), et un 1 quand la carte est dans le deck.
2. On regarde le spectre de `M` : le rang, l'énergie, et `σ₁` retrouvé à la main par puissance itérée puis comparé à `np.linalg.svd`.
3. On lit les directions de la SVD et on cherche les cartes « voisines » dans l'espace des `k` premières directions.
4. Pour recommander, on calcule `x̂ = V_k V_kᵀ x` à partir des 7 cartes données dans `x`, et on propose les cartes absentes qui ont le plus grand score.
5. On mesure sur des decks jamais vus : 60 % des decks servent à l'entraînement, 20 % à la validation pour choisir `k`, et 20 % au test final. Pour chaque deck, on retire une carte et on regarde si elle revient en top 1, top 3 ou top 10. Deux méthodes simples servent de référence : la popularité et le comptage des co-occurrences.
6. On refait la même chose avec PageRank, codé à la main et comparé à networkx, puis personnalisé sur les 7 cartes du deck. On décompose ensuite son avance sur la SVD : normalisation, nombre de pas, correction par la popularité, et type de carte à retrouver.
7. On refait tout le protocole sur 5 découpages au hasard pour vérifier que les écarts sont stables.

## Ce qu'on doit observer

- **Les archétypes sortent tout seuls.** Le programme ne voit que quelles cartes apparaissent ensemble, et il trouve pourtant Golem → Night Witch, Goblin Barrel (évo) → Princess et Dart Goblin, Lava Hound → Mega Minion et Tombstone, Graveyard → Poison et Freeze.
- **La première direction n'est que la popularité :** sa corrélation avec la fréquence des cartes vaut 0.988. La puissance itérée met ~30 itérations à converger, contre 8 pour la photo du TP1, parce que `σ₂/σ₁` vaut 0.725 contre 0.26.
- **Le critère de l'énergie ne marche pas ici.** Garder 90 % de l'énergie donne `k = 109`, et un top 3 de 17.5 % en validation. Le `k = 25` choisi sur la validation ne garde que 50 % de l'énergie et fait 26.3 %. À `k = 183`, le modèle recopie le deck et ne devine plus rien.
- **Résultats sur le test** (6 008 cas, une carte retirée à chaque fois) :

| Méthode | top 1 | top 3 | top 10 |
|---|---|---|---|
| popularité | 3.0 % | 10.0 % | 22.9 % |
| co-occurrence brute `x C` | 10.5 % | 21.8 % | 41.8 % |
| SVD, `k = 25` | 12.5 % | 25.3 % | 43.8 % |
| co-occurrence normalisée `x P` (un pas de marche) | 12.6 % | 26.3 % | 48.1 % |
| marche aléatoire, `d = 0.5`, divisée par le PageRank global au même `d` | **17.6 %** | **31.6 %** | **53.3 %** |

- **La SVD n'est pas la meilleure méthode.** Elle bat la popularité et la co-occurrence brute, mais une co-occurrence simplement normalisée fait aussi bien qu'elle, et la marche aléatoire du TP2 corrigée par la popularité fait nettement mieux.
- **D'où vient l'avance de la marche.** La normalisation des lignes de `P` rapporte ~4.5 points. Ensuite, plusieurs pas sans correction font baisser le score, parce que la marche dérive vers les cartes populaires. Plusieurs pas avec la division par le PageRank global le font monter à 31.6 %. Diviser la SVD par la popularité, en revanche, la fait baisser (26.3 % → 15.2 %).
- **Où se fait la différence.** Par tiers de popularité de la carte à retrouver, la SVD gagne sur les cartes moyennes (34.5 % contre 28.6 %), mais la marche l'écrase sur les cartes très jouées (50.0 % contre 29.9 %). Ce sont les petits sorts (The Log, Arrows…), le gros point faible de la SVD.
- **C'est stable :** sur 5 découpages, le top 3 vaut 26.0 % ± 1.1 pour la SVD, 27.4 % ± 1.3 pour la co-occurrence normalisée et 33.6 % ± 2.0 pour la marche, qui bat la SVD à chaque fois (de 6.2 à 9.2 points). On trouve `d = 0.5` et `k` entre 15 et 25 pour toutes les graines.
- **Une règle du jeu manque au modèle :** il propose parfois la version évoluée d'une carte déjà dans le deck (7 % des 1res propositions pour la SVD). L'interdire rapporte ~1 point aux deux méthodes.
- **Une erreur corrigée en route :** au début, je divisais la marche par un PageRank calculé à `d = 0.85` pour tous les `d`, ce qui faussait le choix de `d`. Le carnet explique la correction (partie 7).

Les limites sont détaillées à la fin du carnet : 5 découpages seulement, des joueurs du haut du classement seulement, une matrice de 0 et de 1 qui ignore les victoires et le type des cartes.
