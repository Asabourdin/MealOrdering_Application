# Annexe MOE — Contrat d’interface d’accès aux données en mémoire

Version : 1.0 | Statut : composant V1 fourni | Fournisseur : `data_access.py`
Consommateurs : modules métier développés par les étudiants. Liaison : appels Python synchrones dans un même processus.

## 1. Périmètre et responsabilités

Ce contrat décrit un composant fourni dans le cadre des [choix techniques MOE](technical_choices_fr.md). Les [SFD MOA](functional_specification_fr.md) définissent le comportement de l’application ; ce fournisseur technique n’applique pas ces règles métier.

Le composant détient les utilisateurs, restaurants et cartes préchargés, ainsi que les commandes créées à l’exécution. Il lit et écrit des structures Python en mémoire. Il ne réalise ni HTTP, ni règles de disponibilité, ni sélection des prix, ni validation des quantités, ni calcul des totaux, ni horodatage, ni suivi des commandes. Utilisez ce contrat public, sans vous appuyer sur l’organisation privée du stockage.

Le squelette en couches raccorde la consultation de carte à ce composant via `business.menu` ; les autres routes renvoient encore des réponses statiques. Les étudiants conçoivent les responsabilités métier et collaborations restantes. Cette API technique ne décide pas du découpage métier interne. Ses exceptions Python documentées font partie de l’interface fournie ; elles ne sont pas une convention pour les refus métier, qui appartiennent aux résultats métier décrits dans le README du projet.

Une V2 pourra remplacer ce fournisseur par un stockage persistant. Décrivez seulement cette évolution dans le dossier de conception technique (DCT) ; ne réalisez ni base de données ni suivi des commandes.

## 2. Sémantique et types communs

- Tous les enregistrements renvoyés et stockés sont des copies profondes. Modifier une donnée reçue ne modifie pas le stockage ; une écriture explicite est nécessaire. Modifier une donnée transmise après son écriture ne modifie pas non plus le stockage.
- L’état est partagé par les appelants d’un même processus. Il survit aux requêtes, mais pas à un redémarrage ni à `reset()`.
- Les appels sont séquentiels dans cet exercice. Écritures concurrentes, transactions et cohérence entre plusieurs processus sont hors contrat.
- Les identifiants sont des entiers Python strictement positifs, hors booléens. Les montants sont des entiers positifs ou nuls en centimes d’euro ; la disponibilité est un booléen Python. Ce sont des préconditions de l’appelant, pas des validations effectuées par le composant.
- `User` / `Restaurant` : `{"id": int, "name": str}`.
- `Dish` : `{"id": int, "name": str, "price_cents": int, "available": bool}`. Les identifiants de plats sont locaux à un restaurant.
- `OrderInput` : `{"user_id": int, "restaurant_id": int, "created_at": str, "items": list[OrderLine], "total_cents": int}`.
- `OrderLine` : `{"dish_id": int, "name": str, "quantity": int, "unit_price_cents": int}`.
- `Order` : `OrderInput` avec `id: int` en plus. `created_at` respecte la convention UTC ISO 8601 du contrat HTTP.

L’appelant métier construit l’instantané de commande et le valide avant insertion. Le fournisseur conserve les valeurs reçues sans les calculer ni les vérifier. Les entrées qui violent les préconditions documentées n’ont aucun comportement garanti, à l’exception des erreurs explicites ci-dessous.

## 3. Registre des opérations

| ID | Signature Python | Résultat | Effet sur l’état | Erreurs explicites |
|---|---|---|---|---|
| DA-01 | `list_users() -> list[dict]` | Tous les utilisateurs, ordre initial | Aucun | Aucune |
| DA-02 | `list_restaurants() -> list[dict]` | Tous les restaurants, ordre initial | Aucun | Aucune |
| DA-03 | `read_menu(restaurant_id: int) -> list[dict]` | Plats du restaurant, ordre initial | Aucun | `KeyError(restaurant_id)` si inconnu |
| DA-04 | `replace_dish(restaurant_id: int, dish: dict) -> None` | `None` | Remplacement d’un plat existant à sa place | `KeyError(restaurant_id)` ou `KeyError(dish["id"])` si inconnu |
| DA-05 | `insert_order(order: dict) -> int` | Identifiant attribué à la commande | Ajout d’une commande détachée | Aucune pour une entrée valide |
| DA-06 | `list_orders(*, user_id: int \| None = None, restaurant_id: int \| None = None) -> list[dict]` | Commandes correspondantes, insertion la plus récente d’abord | Aucun | `ValueError` si le nombre de filtres fournis n’est pas exactement un |
| DA-07 | `reset() -> None` | `None` | Restauration des données initiales, suppression des commandes, reprise des identifiants à 1 | Aucune |

## 4. Préconditions et postconditions

### DA-01 et DA-02 — Données de référence

Aucun paramètre. Renvoient les enregistrements complets et détachés. Cette interface ne permet pas de modifier les données de référence.

### DA-03 — Lire une carte

Précondition : identifiant de restaurant entier strictement positif, hors booléens. L’existence du restaurant n’est pas une précondition. Un restaurant inconnu provoque `KeyError(restaurant_id)` ; un restaurant connu renvoie sa carte. Aucun changement d’état n’a lieu, même en cas d’erreur.

### DA-04 — Remplacer un plat existant

Préconditions : identifiant et enregistrement `Dish` complet conformes à la section 2 ; conserver le nom fixe lors du remplacement d’un plat connu. Il s’agit d’un remplacement complet, pas d’une mise à jour partielle. Le fournisseur ne valide pas les prix métier ni la disponibilité. Si restaurant et plat existent, le succès remplace uniquement ce plat, conserve l’ordre de la carte et renvoie `None`. Un restaurant inconnu provoque `KeyError(restaurant_id)` ; un plat inconnu provoque `KeyError(dish["id"])`. Dans les deux cas, l’état reste inchangé. Les références inconnues sont des erreurs explicitement couvertes, pas des préconditions d’existence à vérifier avant l’appel. Cette interface ne permet ni création ni suppression de plat.

### DA-05 — Insérer une commande

Précondition : `OrderInput` complet et validé par le métier, avec références existantes, lignes valides et non vides, horodatage, total calculé et noms/prix de plats copiés. Le fournisseur attribue des identifiants strictement croissants à partir de 1 après initialisation ou réinitialisation. Tout `id` transmis par l’appelant est remplacé. Les autres valeurs sont conservées. Une lecture ultérieure avec l’un ou l’autre filtre renvoie le même instantané enregistré. Les modifications de carte ne touchent pas les commandes enregistrées. Aucune modification ni suppression de commande n’est exposée.

### DA-06 — Rechercher des commandes

Précondition : exactement un filtre entier strictement positif. Un identifiant d’utilisateur ou de restaurant inconnu renvoie `[]` ; la validation des références relève du module métier. Les deux filtres ensemble, ou aucun filtre, provoquent `ValueError` sans changement d’état. Le tri suit l’ordre inverse d’insertion, pas l’horodatage. Toutes les commandes correspondantes sont renvoyées ; aucune pagination.

### DA-07 — Réinitialiser l’état de l’exercice

Aucun paramètre. Restaure toutes les données initiales et supprime toutes les modifications effectuées à l’exécution. Destiné à la pratique isolée et à la préparation des tests. Ne pas exposer cette opération dans le frontend fixé ni l’appeler à chaque requête HTTP.

## 5. Exemple d’utilisation — prise en main du contrat

```python
import data_access as data

data.reset()
menu = data.read_menu(1)
dish = menu[0]
dish["price_cents"] = 1300
assert data.read_menu(1)[0]["price_cents"] == 1250  # Lecture détachée.
data.replace_dish(1, dish)
assert data.read_menu(1)[0]["price_cents"] == 1300

# Instantané déjà validé, pour pratiquer uniquement les appels au stockage.
order_id = data.insert_order({
    "user_id": 1, "restaurant_id": 1,
    "created_at": "2026-10-07T12:00:00Z",
    "items": [{"dish_id": 101, "name": "Vegetable bowl",
               "quantity": 2, "unit_price_cents": 1300}],
    "total_cents": 2600
})
assert data.list_orders(user_id=1)[0]["id"] == order_id
assert data.list_orders(restaurant_id=1)[0]["total_cents"] == 2600
data.reset()
```

## 6. Conventions de documentation

Ce contrat utilise signatures d’opérations, définitions de données, préconditions, postconditions, effets de bord et erreurs explicites. Son organisation applique de manière simplifiée les recommandations du SEI sur la documentation d’interfaces (syntaxe et sémantique), sans revendiquer la conformité à une norme obligatoire.

Référence : [SEI — Documenting Software Architecture: Documenting Interfaces](https://www.sei.cmu.edu/library/documenting-software-architecture-documenting-interfaces/).

Utilisez la même structure pour les contrats des services internes rédigés par les étudiants. Définissez la responsabilité et les garanties utiles à un consommateur métier plutôt que recopier mécaniquement une opération de stockage. Aucun nom de composant interne ni frontière de service n’est imposé.
