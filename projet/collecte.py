# Collecte de decks Clash Royale via l'API officielle
# On part des meilleurs joueurs puis on suit leurs adversaires (parcours en largeur).
# Sortie : projet/data/decks.csv (sans aucun tag de joueur) + projet/data/cartes.json

import argparse
import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from pathlib import Path

API = "https://api.clashroyale.com/v1"
DOSSIER = Path(__file__).parent / "data"

# combats 1v1 qu'on garde (le reste = défis, amicaux, 2v2, guerre de clan...)
TYPES_OK = {"PvP", "pathOfLegend"}


def lire_cle():
    cle = os.environ.get("CR_API_KEY")
    if not cle:
        fichier = Path.home() / ".cr_api_key"
        if fichier.exists():
            cle = fichier.read_text().strip()
    if not cle:
        raise SystemExit("Pas de clé : mettre CR_API_KEY ou ~/.cr_api_key")
    return cle


def appel(chemin, cle):
    req = urllib.request.Request(API + chemin, headers={"Authorization": "Bearer " + cle})
    for essai in range(5):
        try:
            with urllib.request.urlopen(req, timeout=20) as rep:
                return json.load(rep)
        except urllib.error.HTTPError as e:
            if e.code == 429:  # trop de requêtes -> on attend
                time.sleep(2 * (essai + 1))
                continue
            if e.code == 404:
                return None
            if e.code == 403:
                raise SystemExit("403 : clé refusée (mauvaise IP ?)")
            raise
        except urllib.error.URLError:
            time.sleep(2)
    return None


def tag_url(tag):
    return urllib.parse.quote(tag)  # le # devient %23


def graines(cle, n):
    # l'API a changé plusieurs fois de classement, on essaie dans l'ordre
    for chemin in ["/locations/global/pathoflegend/players", "/locations/global/rankings/players"]:
        rep = appel(f"{chemin}?limit={n}", cle)
        if rep and rep.get("items"):
            print(f"graines : {len(rep['items'])} joueurs depuis {chemin}")
            return [j["tag"] for j in rep["items"]]
    return []


def nom_carte(c):
    # une carte évoluée ne se joue pas pareil, on la garde à part
    if c.get("evolutionLevel", 0) > 0:
        return c["name"] + " (évo)"
    return c["name"]


def decks_du_combat(combat):
    """Renvoie [(cartes, resultat), (cartes, resultat)] ou [] si combat ignoré."""
    if combat.get("type") not in TYPES_OK:
        return []
    equipe, adv = combat.get("team", []), combat.get("opponent", [])
    if len(equipe) != 1 or len(adv) != 1:
        return []
    a, b = equipe[0], adv[0]
    if len(a.get("cards", [])) != 8 or len(b.get("cards", [])) != 8:
        return []
    ca, cb = a.get("crowns", 0), b.get("crowns", 0)
    res_a = 1 if ca > cb else (0 if ca < cb else 0.5)
    return [
        (sorted(nom_carte(c) for c in a["cards"]), res_a),
        (sorted(nom_carte(c) for c in b["cards"]), 1 - res_a),
    ]


def id_combat(combat):
    tags = sorted(j["tag"] for j in combat.get("team", []) + combat.get("opponent", []))
    return combat.get("battleTime", "") + "|" + "|".join(tags)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--max-decks", type=int, default=20000)
    p.add_argument("--graines", type=int, default=200, help="nb de joueurs du classement au départ")
    p.add_argument("--tags", nargs="*", default=[], help="tags de départ si le classement est vide")
    p.add_argument("--pause", type=float, default=0.05)
    args = p.parse_args()

    cle = lire_cle()
    DOSSIER.mkdir(exist_ok=True)

    cartes = appel("/cards", cle)
    if cartes:
        (DOSSIER / "cartes.json").write_text(json.dumps(cartes["items"], ensure_ascii=False, indent=1))
        print(f"{len(cartes['items'])} cartes enregistrées")

    file = deque(graines(cle, args.graines) + args.tags)
    if not file:
        raise SystemExit("Aucun joueur de départ, passer des tags avec --tags")

    vus, combats_vus = set(file), set()
    nb = traites = 0
    with open(DOSSIER / "decks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "mode", "victoire"] + [f"carte{i}" for i in range(1, 9)])
        while file and nb < args.max_decks:
            tag = file.popleft()
            log = appel(f"/players/{tag_url(tag)}/battlelog", cle) or []
            time.sleep(args.pause)
            traites += 1
            for combat in log:
                # on rajoute l'adversaire à la file même si le combat est ignoré
                for j in combat.get("opponent", []):
                    if j["tag"] not in vus:
                        vus.add(j["tag"])
                        file.append(j["tag"])
                cid = id_combat(combat)
                if cid in combats_vus:
                    continue
                combats_vus.add(cid)
                for deck, res in decks_du_combat(combat):
                    w.writerow([combat["battleTime"][:8], combat["type"], res] + deck)
                    nb += 1
            if traites % 100 == 0:
                print(f"{nb} decks, {traites} joueurs lus, file = {len(file)}")
    print(f"fini : {nb} decks dans {DOSSIER / 'decks.csv'}")


if __name__ == "__main__":
    main()
