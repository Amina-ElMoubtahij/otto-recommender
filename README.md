# OTTO Recommender System

Système de recommandation pour la compétition Kaggle
[**OTTO – Multi-Objective Recommender System**](https://www.kaggle.com/competitions/otto-recommender-system).

À partir de l'historique d'une session (clics, ajouts au panier, commandes), le modèle prédit
les **20 produits** les plus probables pour chacun des 3 types d'action : `clicks`, `carts`, `orders`.

**Approche : génération de candidats par co-visitation + reclassement avec LightGBM.**

| Métrique | Valeur |
|---|---|
| Recall@20 clicks (validation locale) | 0.4260 |
| Recall@20 carts (validation locale) | 0.1600 |
| Recall@20 orders (validation locale) | 0.3202 |
| **Score pondéré, validation locale** (0.1 / 0.3 / 0.6) | **0.2827** |
| **Score Kaggle, Private** | **0.57017** |
| **Score Kaggle, Public** | **0.57054** |

Le score de validation locale est calculé sur un découpage aléatoire des sessions du fichier d'entraînement.
Le score Kaggle est celui de la soumission sur le jeu de test officiel : les deux ne sont donc pas comparables directement.

---

## Schéma du pipeline


```mermaid
flowchart TD
    A["train.jsonl<br/>Sessions OTTO"] --> B{"Découpage par sessions"}
    B -->|"20 000 premières"| V["Validation locale"]
    B -->|"150 000 suivantes"| R["Jeu d'entraînement du ranker"]
    B -->|"Le reste ~ 12M"| C["Calcul de co-visitation"]

    C --> C1["Fenêtre 3600 s<br/>30 derniers événements<br/>poids clic 1 / panier 3 / commande 6"]
    C1 --> C2["Matrice co-visitation<br/>top 20 voisins par produit"]
    C --> P["Popularité globale<br/>top 20 produits"]

    R --> S["Coupure aléatoire de chaque session<br/>historique + futur"]
    S --> G["Génération de candidats"]
    C2 --> G
    G --> G1["Produits déjà vus : max 30"]
    G --> G2["Voisins co-visitation : max 20"]
    G1 --> F["Features : 16 variables"]
    G2 --> F
    P --> F
    F --> M["3 modèles LightGBM<br/>clicks / carts / orders"]
    S -->|"labels"| M

    V --> E["Score local<br/>0.1 clicks + 0.3 carts + 0.6 orders"]
    M --> E

    T["test.jsonl<br/>1,67M sessions"] --> G
    M --> TOP["Top 20 par type<br/>complété par la popularité"]
    TOP --> OUT["submission.csv"]
```

---

## Comment ça marche

1. **Co-visitation** : sur la majorité du fichier d'entraînement, on compte quels produits sont vus
   ensemble dans une même session (fenêtre d'1 heure, 30 derniers événements). Les commandes pèsent
   plus (6) que les paniers (3) et les clics (1). On garde les 20 meilleurs voisins par produit.
2. **Candidats** : pour une session, on prend ses propres produits (max 30) + les voisins des
   5 derniers produits vus (max 20).
3. **Features (16)** : nombre de clics/paniers/commandes, récence, score de voisinage, rang,
   popularité (log), taille de la session, durée, etc.
4. **Classement** : un modèle LightGBM par type (`clicks`, `carts`, `orders`) donne un score à chaque candidat.
5. **Sortie** : top 20 par type, complété par les 20 produits les plus populaires si besoin.

---

## Structure du projet

```
otto-recommender/
├── notebooks/
│   └── otto_recommender.ipynb   
├── src/
│   ├── __init__.py
│   └── config.py               
├── docs/
│   └── architecture.mmd         
├── data/                       
├── config.yaml                  
├── requirements.txt
├── .gitignore
├── LICENSE
└── README.md
```

---

## Installation et utilisation

```bash
git clone https://github.com/Amina-ElMoubtahij/Otto
cd otto-recommender

python -m venv .venv
source .venv/bin/activate         
pip install -r requirements.txt
```

### Données

Téléchargez `train.jsonl` et `test.jsonl` depuis la
[page de la compétition](https://www.kaggle.com/competitions/otto-recommender-system/data)
et placez-les dans `data/`.

### Exécution

```bash
jupyter notebook notebooks/otto_recommender.ipynb
```

>  Dans le notebook, les chemins `PATH`, `TEST_PATH` et `OUT_PATH` pointent vers
> `/kaggle/...`. Pour un usage local, remplacez-les par `data/train.jsonl`,
> `data/test.jsonl` et `submission.csv` (voir `config.yaml`).
> Sur Kaggle, le notebook fonctionne tel quel.

### Ressources et temps (observés sur Kaggle)

- Co-visitation : environ 45 à 50 min
- Prédiction sur le test (≈ 1,67 M sessions) : environ 19 min
- Mémoire : prévoir plusieurs dizaines de Go de RAM en local ; Kaggle est recommandé.

---

## Configuration

Tous les paramètres sont regroupés dans [`config.yaml`](config.yaml) :
découpage des sessions, co-visitation, génération de candidats, hyperparamètres LightGBM, poids de la métrique.

```python
from src.config import load_config
cfg = load_config()
```

---

## Pistes d'amélioration

- Ajouter des features sur les produits (taux de conversion, tendance récente)
- Plusieurs matrices de co-visitation (par type d'événement, par fenêtre)
- Plus de candidats et entraînement sur davantage de sessions
- Optimisation des hyperparamètres LightGBM
- Remplacer LightGBM par un `LGBMRanker` (lambdarank)

---

## Crédits

Données : [OTTO](https://www.kaggle.com/competitions/otto-recommender-system) sur Kaggle.

---

## Auteur

**Amina El Moubtahij**

---

## Vidéo 


