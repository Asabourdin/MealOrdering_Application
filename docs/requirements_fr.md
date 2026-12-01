# MOA — Cahier des charges

Référence : application initiale, sans promotions — 20 novembre 2026.

## Objet

La plateforme de commande de repas a besoin d’une petite application permettant aux clients de consulter les cartes des restaurants, de passer commande et de retrouver leurs commandes. Les restaurants doivent pouvoir mettre à jour leurs plats existants et consulter les commandes reçues.

Le premier prototype a permis de démontrer ces parcours. Ses évolutions ont révélé des incohérences, alors que l’application n’est pas encore exploitée. La plateforme a demandé une reconstruction du backend, en conservant les pages validées et leurs échanges externes.

## Utilisateurs et services attendus

| Utilisateur | Services attendus |
|---|---|
| Client | Choisir une identité et un restaurant ; consulter une carte ; préparer un panier ; envoyer une commande ; retrouver ses commandes. |
| Restaurant | Choisir son espace ; mettre à jour les prix et les disponibilités ; retrouver les commandes reçues. |

Une commande doit refléter les informations applicables au moment de son envoi. Une fois enregistrée, elle conserve ses informations d’origine et doit être présentée de manière cohérente dans les espaces client et restaurant. Un envoi refusé ne doit laisser aucune commande partiellement enregistrée.

## Périmètre initial

La première version livrée couvre la consultation et la modification des cartes, l’envoi des commandes et leur consultation. Utilisateurs, restaurants et plats existent déjà. L’application ne crée ni ne supprime de plats.

L’authentification, le paiement, les promotions et le suivi opérationnel de livraison sont hors de cette première version. Une règle de promotion ultérieure sera précisée séparément.

Deux autres besoins sont étudiés uniquement sur le plan de la conception : conserver les données après un redémarrage et suivre l’acceptation ou le refus d’une commande par le restaurant, sa préparation, sa livraison et la confirmation de livraison. Leur réalisation n’est pas demandée dans cette version de référence.

## Contraintes et acceptation

Les espaces navigateur validés et leur interface externe sont conservés. La reconstruction respecte le cadre technique et le composant fourni décrits par la MOE. Le démonstrateur initial peut utiliser des données volatiles.

La plateforme évaluera l’application au regard des [spécifications fonctionnelles détaillées](functional_specification_fr.md). L’annexe d’interface technique précise comment observer ces comportements à travers les pages fournies. L’équipe de développement conçoit les composants métier internes et leurs contrats ; ce document ne les impose pas.
