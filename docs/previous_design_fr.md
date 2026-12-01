# Annexe historique MOE — Note d’organisation de l’équipe du PoC

Cette annexe accompagne les choix MOE. Elle décrit le prototype précédent, et non le cadre technique conservé pour la reconstruction.

L’équipe chargée de la preuve de concept et des interfaces a construit un petit backend pour valider les parcours. La démonstration utilisait des cartes fixes et des données d’essai. L’ajout des promotions a révélé des montants historiques modifiés et des totaux différents pour une même commande dans les historiques Client et Restaurant. Les premières corrections ont demandé de modifier plusieurs traitements.

Agathe a décidé de reconstruire ce petit backend avant son exploitation, en conservant les pages validées et leurs échanges HTTP. Le code du PoC n’est pas fourni pour cette activité de conception. L’extrait ci-dessous décrit l’organisation précédente, et non le nouveau découpage à adopter.

> Pour avancer en parallèle, nous avons réparti le backend entre deux modules, Client et Restaurant, correspondant aux usages des deux pages.
>
> Client prend en charge la consultation des cartes, l’envoi des commandes et l’historique d’un client. Restaurant prend en charge les modifications de carte et la consultation des commandes reçues. Dans chaque module, les fonctions réunissent échanges HTTP, contrôles et manipulation des données.
>
> Les deux modules lisent et écrivent dans un stockage commun. Chaque historique prépare séparément les descriptions et les montants d’une commande. Aucun appel direct entre Client et Restaurant n’est prévu. Les appels internes sont décrits par leurs noms, leurs arguments et leurs résultats.

Appuyez-vous sur les symptômes rapportés et les choix documentés pour formuler des hypothèses et justifier votre reconstruction. L’extrait ne fournit ni la réalisation exacte ni un diagnostic complet.

Les promotions sont exclues de la boucle 1. Elles seront introduites comme cas d’évolution et de test dans la boucle 2. La boucle 1 exige néanmoins les prix courants à l’envoi, la stabilité des noms et prix enregistrés et la cohérence des historiques.

Le nouveau squelette Flask en couches et le fournisseur de données fonctionnel sont des supports de reconstruction. La consultation de carte est raccordée à titre d’exemple ; les autres routes restent statiques. Dans la reconstruction, les refus métier sont des résultats explicites, comme le décrit le README du projet. Ces supports ne sont pas l’ancien PoC. Leurs contrats figurent dans `interface_contract_fr.md` et `data_access_contract_fr.md`.
