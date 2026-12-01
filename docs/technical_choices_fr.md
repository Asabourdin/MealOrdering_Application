# MOE — Choix techniques déjà faits

Référence : squelette de reconstruction — 20 novembre 2026.

Les documents MOA définissent le besoin et les comportements attendus. Cette note consigne le cadre technique déjà retenu pour la reconstruction. Elle ne constitue pas la future conception des composants métier de l’équipe.

## CT-01 — Espaces navigateur conservés

Les pages client et restaurant sont fournies et conservées. HTML, JavaScript et CSS intégré sont déjà réalisés. Leur interface HTTP est fixée par l’[annexe d’interface HTTP](interface_contract_fr.md). Les pages et l’API sont servies par la même application locale ; aucun serveur frontend supplémentaire n’est nécessaire.

## CT-02 — Python et exécution locale

Le squelette utilise Python 3.10 ou plus récent et Flask. Les appels s’exécutent dans un même processus, avec des appels séquentiels entre composants. La livraison initiale n’exige ni SQL, ni authentification, ni hébergement en production, ni mécanismes de cohérence concurrente. Le README donne les instructions d’installation et de lancement.

## CT-03 — Séparation en couches existante

Le squelette sépare traitement HTTP, opérations métier et accès aux données. Conservez cette séparation. La consultation d’une carte est raccordée depuis la route HTTP, via une opération métier, jusqu’au composant de données fourni. Les autres routes de l’API renvoient encore des accusés de réception ou des listes statiques : le backend n’est pas terminé.

Les responsabilités métier internes, leurs regroupements, les signatures des services et leurs collaborations restent à concevoir. WS1.2 accompagne un premier cas guidé avec une hypothèse de regroupement et une signature proposées. Ce point de départ ne fixe pas le découpage du reste du projet. Une page, un endpoint ou un fichier ne détermine pas un composant métier. L’opération de consultation fournie n’impose pas de placer toutes les opérations métier dans le même module.

## CT-04 — Composant de données fourni

Le fournisseur de données en mémoire fonctionne. Utilisez ses opérations publiques selon le [contrat du composant de données](data_access_contract_fr.md), sans vous appuyer sur sa représentation privée. Il fournit des lectures et des écritures détachées et conserve les valeurs reçues ; il ne décide pas de l’acceptation d’une commande et ne calcule pas son total.

Ses exceptions Python documentées font toujours partie de cette interface technique. Son remplacement par un stockage persistant est une étude de conception future, pas une réalisation de base de données demandée dans cette version de référence.

## CT-05 — Résultats métier et traduction HTTP

Les refus métier attendus font partie du résultat renvoyé par le service :

- Succès : `{"status": "ok", "data": ...}`. Chaque opération définit ses données.
- Refus : `{"status": "refused", "reason": ..., "message": ...}`, sans `data` de succès ou partielle.

L’opération précise les motifs couverts et les garanties sur l’état. Une violation de précondition constitue un usage hors garanties, sauf prise en charge explicite. Les défaillances techniques inattendues restent distinctes et ne doivent pas être silencieusement transformées en refus métier attendus.

La couche HTTP traduit le résultat interne dans la réponse externe fixée par son annexe. Les services métier internes ne renvoient pas de réponses HTTP. Le chemin de consultation fourni illustre cette traduction ; il n’impose ni toutes les opérations internes ni l’emplacement de chaque validation.

## CT-06 — Conception et intégration restant à réaliser

L’équipe choisit son découpage métier interne et spécifie les contrats nécessaires entre ses parties. Elle consigne ses choix, diagrammes et contrats dans le dossier de conception technique (DCT). Le document de contrats amorcé dans WS1.2 fait partie de ce dossier. Elle raccorde ses opérations aux autres routes fournies et vérifie le comportement observable au regard des SFD et de l’annexe HTTP. Aucune répartition des endpoints entre les membres du binôme n’est imposée.

La [note de l’équipe précédente](previous_design_fr.md) est une annexe historique. Elle décrit l’ancien PoC, pas le nouveau squelette ni un découpage à reproduire. Appuyez-vous sur ses choix documentés et ses symptômes pour examiner et justifier la reconstruction.

## Annexes à consulter au besoin

| Annexe | Rôle |
|---|---|
| Contrat d’interface HTTP | Opérations externes, données échangées, codes de réponse et vérifications d’intégration. |
| Contrat du composant de données | Opérations Python disponibles, conditions, données détachées et garanties sur l’état. |
| Note de l’équipe précédente | Organisation documentée du PoC, à comparer à la reconstruction proposée. |

Les choix fournis et leurs annexes ne contiennent ni architecture métier de référence ni contrats internes terminés. Ils font partie du travail de l’équipe.
