# MOA — Spécifications fonctionnelles détaillées (SFD)

Référence : application initiale, sans promotions — 20 novembre 2026. Présentation réorganisée le 22 novembre 2026, à exigences inchangées.

Ce document détaille le [cahier des charges](requirements_fr.md). Il décrit les comportements attendus, indépendamment du découpage interne choisi par l’équipe. Les formats de données et les codes de réponse externes sont précisés dans l’annexe HTTP.

Les références **SF-01 à SF-10** désignent les fonctionnalités ou les périmètres décrits. Les sous-références, comme **SF-05.2**, identifient leurs exigences détaillées. Un renvoi à SF-05 concerne l’ensemble de sa rubrique.

## SF-01 — Choisir un client et un restaurant

Clients, restaurants et plats sont des données de référence préexistantes.

| Référence | Exigence |
| --- | --- |
| SF-01.1 | Chaque espace possède sa propre sélection de restaurant, indépendante de celle de l’autre espace. |
| SF-01.2 | Le choix d’une identité client n’effectue aucune authentification. |

## SF-02 — Consulter une carte

La consultation porte sur la carte du restaurant sélectionné.

| Référence | Exigence |
| --- | --- |
| SF-02.1 | La carte présente l’identifiant, le nom, le prix unitaire courant et la disponibilité de chaque plat existant. |
| SF-02.2 | La lecture d’une carte ne modifie aucune donnée de l’application. |
| SF-02.3 | Un plat est identifié au sein de son restaurant. Le même identifiant peut être utilisé dans un autre restaurant. |

## SF-03 — Modifier une carte

Le restaurant peut modifier les plats existants de sa carte.

| Référence | Exigence |
| --- | --- |
| SF-03.1 | Les seules caractéristiques modifiables d’un plat sont son prix et sa disponibilité. |
| SF-03.2 | Le nom du plat reste inchangé. |
| SF-03.3 | Le prix et la disponibilité sont envoyés ensemble lors d’une modification. |
| SF-03.4 | Le prix est un montant positif ou nul en centimes d’euro entiers. |
| SF-03.5 | La disponibilité possède deux valeurs : disponible et indisponible. |
| SF-03.6 | Une modification acceptée change uniquement le plat concerné. |
| SF-03.7 | La modification acceptée est visible à la consultation suivante. |
| SF-03.8 | L’application ne permet ni de créer ni de supprimer un plat. |

| Référence | Situation | Comportement attendu |
| --- | --- | --- |
| SF-03.9 | La modification est invalide. | Refuser sans modifier la carte. |
| SF-03.10 | Le restaurant ou le plat est inconnu. | Refuser sans modifier la carte. |

## SF-04 — Préparer un panier

Le navigateur fourni prend en charge la préparation du panier, avant l’envoi d’une commande.

| Référence | Exigence |
| --- | --- |
| SF-04.1 | Le client peut ajouter une ligne au panier. |
| SF-04.2 | Le client peut modifier la quantité d’une ligne du panier. |
| SF-04.3 | Le client peut supprimer une ligne du panier. |
| SF-04.4 | Un panier concerne un seul restaurant. |
| SF-04.5 | Un changement d’identité client ou de restaurant vide le panier. |
| SF-04.6 | Le total affiché est indicatif. Il ne fixe pas le prix d’une commande ultérieure. |
| SF-04.7 | Le backend reçoit les lignes uniquement lors de l’envoi. Les modifications intermédiaires restent locales au navigateur. |
| SF-04.8 | Les modifications intermédiaires du panier n’enregistrent aucune commande. |

## SF-05 — Vérifier l’envoi d’une commande

Toutes les conditions ci-dessous doivent être satisfaites pour accepter l’envoi. Les garanties communes à chaque refus sont définies en SF-07.

| Référence | Condition d’acceptation | Si la condition n’est pas satisfaite |
| --- | --- | --- |
| SF-05.1 | La commande contient au moins une ligne. | Refuser la commande vide. |
| SF-05.2 | Chaque quantité est un entier compris entre 1 et 99 inclus, hors booléens. | Refuser la quantité invalide. |
| SF-05.3 | Un même plat n’apparaît pas dans plusieurs lignes. | Refuser les lignes dupliquées. |
| SF-05.4 | Chaque ligne identifie un plat existant de la carte du restaurant transmis. | Refuser la référence de plat inconnue pour ce restaurant. |
| SF-05.5 | Le client transmis existe. | Refuser la référence de client inconnue. |
| SF-05.6 | Le restaurant transmis existe. | Refuser la référence de restaurant inconnue. |
| SF-05.7 | Tous les plats demandés sont disponibles au traitement de l’envoi. | Refuser l’envoi si un plat est indisponible. |
| SF-05.8 | Les identifiants sont des entiers strictement positifs, hors booléens. | Refuser l’identifiant mal formé. |
| SF-05.9 | Toutes les données requises sont présentes et leurs types sont conformes. | Refuser les données manquantes ou de type incorrect. |

Si plusieurs motifs de refus coexistent, cette version de référence n’impose pas leur priorité de vérification.

## SF-06 — Appliquer les prix courants et enregistrer une commande acceptée

Le chiffrage et l’enregistrement sont deux comportements attendus. Leur regroupement dans cette rubrique ne décide pas de leur répartition entre services internes.

| Référence | Exigence |
| --- | --- |
| SF-06.1 | Les prix unitaires applicables sont ceux du restaurant au traitement de l’envoi, y compris les changements depuis le chargement de la carte par le client. |
| SF-06.2 | Le total éventuellement transmis par le client ne fixe pas le prix de référence. |
| SF-06.3 | Le total est la somme, sur toutes les lignes, de la quantité multipliée par le prix unitaire applicable. |
| SF-06.4 | Les montants sont en centimes d’euro entiers. |
| SF-06.5 | Une commande acceptée est enregistrée une fois pour cet envoi. |
| SF-06.6 | La commande enregistrée reçoit un identifiant. |
| SF-06.7 | La commande enregistrée reçoit une date/heure de création suivant la convention UTC de l’annexe technique. |
| SF-06.8 | Les informations enregistrées comprennent le client, le restaurant, les plats et quantités, les noms et prix unitaires applicables à cette commande, ainsi que son total. |
| SF-06.9 | La commande enregistrée devient accessible aux deux parcours de consultation. |

Formule de **SF-06.3**, avec les prix unitaires en centimes :

`total = somme(quantité × prix unitaire applicable)`

La détection automatique des requêtes dupliquées n’est pas demandée dans cette version de référence. La représentation interne utilisée pour préserver les informations enregistrées n’est pas imposée.

## SF-07 — Refuser une commande sans enregistrement partiel

Les refus sont des résultats attendus. Leur représentation technique interne est définie dans les choix MOE, sans imposer de mécanisme de gestion d’erreur dans les SFD.

| Référence | Exigence en cas de refus |
| --- | --- |
| SF-07.1 | L’application renvoie un refus avec un motif explicatif. |
| SF-07.2 | Aucune commande, même partielle, n’est enregistrée. |
| SF-07.3 | Les commandes précédemment enregistrées restent inchangées. |
| SF-07.4 | Les données des cartes restent inchangées. |
| SF-07.5 | Le client conserve son panier pour le corriger ou le renvoyer. |

En particulier, un plat devenu indisponible entre la consultation de carte et l’envoi relève de SF-05.7 : toute la commande est refusée, avec les garanties ci-dessus.

## SF-08 — Retrouver les commandes client et restaurant

Le client consulte ses commandes. Le restaurant consulte celles qui lui sont adressées.

| Référence | Exigence |
| --- | --- |
| SF-08.1 | L’espace client affiche les commandes de l’identité sélectionnée. |
| SF-08.2 | L’espace restaurant affiche les commandes adressées au restaurant sélectionné. |
| SF-08.3 | Les deux parcours présentent les mêmes informations et montants pour une commande donnée. |
| SF-08.4 | Les listes suivent l’ordre inverse d’enregistrement. |
| SF-08.5 | Un historique vide est représenté par une liste vide. |
| SF-08.6 | L’utilisateur demande l’actualisation des données. |

La liste des commandes reçues suffit au restaurant. Aucun mécanisme supplémentaire de transmission ou de notification n’est demandé. Interrogation automatique périodique, pagination et synchronisation entre les pages ne sont pas demandées.

## SF-09 — Préserver les informations enregistrées

Les informations d’une commande décrivent son état lors de l’enregistrement.

| Référence | Exigence |
| --- | --- |
| SF-09.1 | Une modification ultérieure des noms, prix ou disponibilités d’une carte ne modifie ni les informations ni les montants d’une commande enregistrée. |
| SF-09.2 | Les deux parcours de consultation continuent de concorder après une modification de la carte. |

La version de référence n’autorise pas la modification des noms de plats (SF-03.2), mais le nom enregistré fait néanmoins partie des informations à préserver.

## SF-10 — Version initiale et besoins ultérieurs

Les besoins d’étude de conception ci-dessous ne sont pas des fonctionnalités à implémenter dans la version initiale.

| Référence | Périmètre retenu |
| --- | --- |
| SF-10.1 | Aucune promotion ne s’applique dans la version de référence. |
| SF-10.2 | La règle de promotion ultérieure, son périmètre et ses arrondis doivent être précisés avant de construire les résultats de test attendus. |
| SF-10.3 | Un stockage volatil est accepté au départ. Un redémarrage peut effacer les modifications de carte et les commandes de la session. |
| SF-10.4 | La persistance fait uniquement l’objet d’une étude de conception. |
| SF-10.5 | Le futur traitement des commandes par le restaurant fait uniquement l’objet d’une étude de conception. |

Le futur refus par un restaurant porte sur une commande déjà enregistrée. Il est distinct du refus avant enregistrement de SF-07.

## Lecture avec les autres documents fournis

L’[annexe d’interface HTTP](interface_contract_fr.md) fixe les champs échangés, les URL et les réponses. Le [contrat du composant de données](data_access_contract_fr.md) fixe les services et garanties du composant fourni. Les [choix MOE](technical_choices_fr.md) identifient le cadre de réalisation déjà retenu. Aucun de ces documents ne répartit à la place de l’équipe les responsabilités métier restantes entre ses composants internes.
