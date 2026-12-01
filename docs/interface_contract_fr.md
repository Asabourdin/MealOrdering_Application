# Annexe MOE — Contrat d’interface HTTP

Version : 1.3 — 2026-10-29
Statut : référence d’interface externe conservée
Consommateurs : application navigateur fournie
Fournisseur : backend Python développé par les étudiants

## 1. Objet et frontières

Les [SFD MOA](functional_specification_fr.md) sont la référence pour les comportements attendus et les règles métier. Cette annexe précise leur réalisation HTTP externe : opérations, champs, codes de réponse et observations d’intégration. Les [choix MOE](technical_choices_fr.md) décrivent le cadre conservé.

Ce document définit l’interface HTTP observable conservée pour la reconstruction du backend. Le frontend fourni est fixé. Les étudiants identifient les responsabilités métier et choisissent leurs composants internes et contrats de services. Aucun découpage interne en modules métier ni responsable d’endpoint n’est imposé. La version 1.3 consigne le contexte de reconstruction du PoC et exclut explicitement les promotions de la référence de boucle 1. Requêtes, réponses, politique d’erreur et critères d’acceptation ne changent pas. Le squelette pédagogique fournit désormais la séparation HTTP / métier / accès aux données et un exemple de consultation raccordé, décrit en section 6.

Deux frontends fixés exposent les espaces client (`/`, client.html/client.js) et restaurant (`/restaurant`, restaurant.html/restaurant.js), sans authentification. Chaque page sélectionne son restaurant indépendamment ; sélections et panier ne sont pas partagés. Le CSS est intégré à chaque fichier HTML. Les boutons d’actualisation récupèrent les changements effectués depuis l’autre page ; aucune interrogation périodique automatique. Les actions restaurant sont volontairement accessibles pour les essais en séance. Les modifications de carte concernent uniquement les prix et disponibilités des plats existants ; ajout et suppression sont hors périmètre.

Le backend expose les cartes, prix et disponibilités, enregistre les commandes avec les informations courantes de la carte et retrouve les commandes des utilisateurs et restaurants. Ce sont des exigences de comportement, pas des noms de composants internes. Promotions, authentification, paiement, sessions, livraison, bases de données et hébergement en production sont hors de la référence de boucle 1. Une évolution de boucle 2 précisera la règle de promotion et les clarifications de contrat nécessaires avant la conception des tests. Trois utilisateurs sélectionnables représentent des identités sans authentification. Restaurants et utilisateurs sont préchargés. Un stockage en mémoire suffit ; redémarrer un backend terminé peut effacer les commandes et les modifications de carte.

Le futur traitement par le restaurant (acceptation/refus, préparation, livraison et confirmation) est uniquement un exercice de conception documentaire. Aucun endpoint ni code correspondant n’est demandé ici.

## 2. Conventions

URL de base : `/api`, sur la même origine que le frontend. Les lectures utilisent GET ; les modifications utilisent POST. Les requêtes avec corps utilisent `Content-Type: application/json`. Toutes les réponses de l’API sont en JSON. Identifiants et quantités sont des entiers strictement positifs ; les montants sont des entiers positifs ou nuls en centimes d’euro. La disponibilité est un booléen JSON. Les dates sont des chaînes UTC ISO 8601, par exemple `2026-10-07T12:00:00Z`.

Le navigateur détient le panier. Changer d’utilisateur ou de restaurant le vide. Le backend ne reçoit ni ne stocke ses modifications intermédiaires. Seul l’envoi de commande transmet les lignes. Le total affiché par le navigateur est indicatif : le backend calcule le total de référence à partir des prix courants.

## 3. Registre des endpoints

| ID | Méthode et chemin | Requête | Réponse de succès |
|---|---|---|---|
| IF-01 | GET /api/users | Aucune | 200, tableau de User |
| IF-02 | GET /api/restaurants | Aucune | 200, tableau de Restaurant |
| IF-03 | GET /api/restaurants/{restaurant_id}/menu | Identifiant du chemin | 200, tableau de Dish |
| IF-04 | POST /api/restaurants/{restaurant_id}/menu/{dish_id} | MenuUpdate | 200, `{"ok":true}` |
| IF-05 | POST /api/orders | OrderRequest | 201, `{"order_id":1}` (véritable identifiant nouvellement attribué) |
| IF-06 | GET /api/orders?user_id={user_id} | Filtre utilisateur obligatoire | 200, tableau de Order |
| IF-07 | GET /api/restaurants/{restaurant_id}/orders | Identifiant du chemin | 200, tableau de Order |

IF-06 et IF-07 renvoient les commandes les plus récentes d’abord. Un résultat vide est `[]`, jamais null. Aucune pagination n’est demandée à cette échelle. Le frontend actualise les historiques à la demande et après l’envoi d’une commande. IF-07 constitue la boîte de réception du restaurant ; aucun mécanisme de transmission séparé n’est nécessaire.

### Responsabilités internes

Dans la séparation en couches fournie, l’équipe détermine quelles parties métier fournissent chaque comportement et comment elles collaborent. L’opération `business.menu` est un exemple ; elle n’impose ni les autres composants internes ni les signatures de services. Un endpoint HTTP ne correspond pas nécessairement à un service ou composant métier distinct. En particulier, une URL restaurant identifie une ressource ou un lecteur observable de l’extérieur, pas un responsable logiciel interne. Spécifiez les interfaces métier nécessaires dans la conception.

### Consommateurs frontend

| Frontend | Endpoints utilisés |
|---|---|
| Client | IF-01, IF-02, IF-03, IF-05, IF-06 |
| Restaurant | IF-02, IF-03, IF-04, IF-07 |

Les deux pages utilisent les cartes et les commandes. Leurs frontières n’imposent ni découpage du backend ni attribution interne des responsabilités. Les routes servant les pages et les ressources statiques ne comptent pas parmi les sept endpoints de l’API.

## 4. Définitions des données

Les champs obligatoires figurent ci-dessous. Les réponses peuvent contenir des champs supplémentaires, ignorés par le frontend. Les requêtes ne contiennent que les champs indiqués.

```json
{"id":1,"name":"Alex"}
```

User et Restaurant partagent cette structure ; leurs espaces d’identifiants sont indépendants.

Dish :

```json
{"id":101,"name":"Vegetable bowl","price_cents":1250,"available":true}
```

Les identifiants de plats doivent être uniques seulement au sein d’un restaurant.

MenuUpdate (mise à jour complète de ces deux champs ; noms des plats fixes) :

```json
{"price_cents":1300,"available":false}
```

OrderRequest :

```json
{"user_id":1,"restaurant_id":1,"items":[{"dish_id":101,"quantity":2}]}
```

Order :

```json
{"id":1,"user_id":1,"restaurant_id":1,"created_at":"2026-10-07T12:00:00Z","items":[{"dish_id":101,"name":"Vegetable bowl","quantity":2,"unit_price_cents":1250}],"total_cents":2500}
```

Une commande stocke un instantané des noms et prix des plats. Les modifications ultérieures de carte ne changent pas les commandes historiques. Le total est la somme des quantité × unit_price_cents. Au moins une ligne est obligatoire, sans doublon d’identifiant de plat. La quantité est comprise entre 1 et 99. Une commande ne contient que des plats d’un même restaurant. Tous les utilisateurs, restaurants et plats référencés doivent exister. Un plat indisponible provoque le refus de toute la commande, sans enregistrement partiel. Les prix du backend à l’envoi s’appliquent, y compris les changements depuis le chargement de la carte. Le frontend recharge les commandes enregistrées pour afficher le total de référence. Un simple accusé de réception ne démontre pas l’enregistrement.

## 5. Refus HTTP attendus et erreurs inattendues

Utilisez cette structure pour chaque erreur de l’API :

```json
{"error":{"code":"INVALID_REQUEST","message":"Quantity must be between 1 and 99."}}
```

| Statut HTTP | Code | Signification |
|---|---|---|
| 400 | INVALID_REQUEST | JSON invalide, champs manquants, types incorrects, quantité invalide, lignes dupliquées ou commande vide |
| 404 | NOT_FOUND | Utilisateur, restaurant ou plat inconnu |
| 409 | DISH_UNAVAILABLE | Un plat demandé est indisponible |
| 415 | UNSUPPORTED_MEDIA_TYPE | Le corps d’une modification n’est pas envoyé en application/json |
| 500 | INTERNAL_ERROR | Erreur serveur inattendue ; ne pas exposer les détails internes |

Aucune modification n’a lieu en cas de refus. Un plat devenu indisponible entre le chargement de carte et l’envoi est un refus métier attendu : refusez toute la commande avec 409, pas 500. Les services métier renvoient des résultats explicites de succès/refus selon le README du projet ; la couche HTTP les traduit dans ce format d’échange inchangé. La clé `error` d’une réponse HTTP n’impose pas une exception Python. Les défaillances techniques inattendues restent distinctes et utilisent 500. Le navigateur affiche le message fourni et conserve le panier après un envoi refusé. Les booléens JSON ne sont pas des identifiants, prix ou quantités entiers valides, même si Python considère bool comme une sous-classe de int.

## 6. Comportement du squelette et cible de réalisation

Le code du PoC n’est pas fourni pour cette activité de conception. Agathe a demandé une reconstruction après les régressions apparues avec les promotions. Le fichier app.py livré est un nouveau squelette en couches préparé pour cette reconstruction ; ce n’est pas l’ancien PoC. Il journalise les appels API et fournit un chemin raccordé : IF-03 appelle `business.menu`, qui utilise `data_access.read_menu`. Cette opération vérifie l’identifiant du restaurant, renvoie des données de carte détachées et ne change aucun état. La route HTTP traduit identifiants invalides et restaurants inconnus dans les erreurs JSON prévues. Les autres routes renvoient encore des réponses statiques et restent à raccorder aux opérations métier conçues par l’équipe. Le fournisseur en mémoire fonctionnel est livré dans `data_access.py` ; son contrat Python public est dans `data_access_contract_fr.md`.

L’exemple de carte réalise IF-03. Les autres réponses de succès respectent les structures ci-dessus, mais leur comportement est volontairement incomplet :

- IF-01 et IF-02 renvoient des données de sélection fixes.
- IF-03 renvoie la carte de chaque restaurant existant à travers les couches fournies ; un identifiant invalide donne 400 et un restaurant inconnu donne 404. Un appel direct à `business.menu(restaurant_id)` renvoie `{"status": "ok", "data": [...]}` avec des données détachées, ou `{"status": "refused", "reason": ..., "message": ...}` avec `INVALID_REQUEST` pour un identifiant invalide ou `NOT_FOUND` pour un restaurant inconnu. Aucun résultat ne change l’état. L’opération ne renvoie jamais une réponse HTTP. La route extrait les données du succès ou traduit le refus dans la réponse HTTP existante.
- IF-04 accuse réception de toute modification, mais une relecture montre les valeurs inchangées.
- IF-05 accuse toujours réception avec l’identifiant 1 ; aucune commande n’est créée.
- IF-06 et IF-07 renvoient toujours des tableaux vides.

Des historiques vides après un accusé de réception sont donc attendus avec le squelette. Les étudiants réalisent le comportement métier restant et le raccordent aux routes ; l’interface externe reste stable. La politique d’erreur de la section 5 reste à réaliser pour les autres routes. Le premier exemple peut être réorganisé dans une conception justifiée, en conservant son contrat externe et la séparation HTTP / métier / accès aux données.

## 7. Vérifications d’acceptation de l’intégration

1. Charger les identités et restaurants, puis une carte ; prix et disponibilités s’affichent correctement.
2. Ajouter, modifier et supprimer des lignes de panier sans appels HTTP ; changer d’identité ou de restaurant vide le panier.
3. Envoyer une commande et retrouver la même commande enregistrée par les deux endpoints d’historique.
4. Modifier un prix ou une disponibilité et vérifier sa conservation à la relecture pendant l’exécution.
5. Vérifier que les totaux utilisent les prix courants du backend et que les instantanés historiques résistent aux modifications de carte ultérieures.
6. Refuser références inconnues, plats indisponibles et commandes mal formées sans écriture partielle.
7. Conserver le panier après un refus ; historiques vides et erreurs API restent utilisables dans le navigateur.

Consignez les observations dans un rapport d’intégration : identifiant d’endpoint, comportement attendu, observé, étapes de reproduction et résolution. Notez explicitement les écarts d’interface ; si une adaptation temporaire de compatibilité est nécessaire, documentez son emplacement, sa justification et sa condition de retrait. Aucun défaut d’interface intentionnel n’est inclus dans cette version.

## 8. Maîtrise des changements

Cette version constitue la référence d’intégration commune. Toute proposition de modification des champs, URL ou significations visibles de l’extérieur nécessite de mettre à jour ce document et de s’accorder avec le responsable du frontend avant réalisation. Les interfaces entre modules internes relèvent du dossier de conception technique (DCT). Le cas guidé de WS1.2 amorce ce travail, sans prescrire les autres composants ni leurs contrats. Le frontend ne doit pas être modifié pour contourner ce contrat.
