# Règles de sûreté

- Pas d'énergie embarquée, pas de capacité à se copier.
- Interrupteur extérieur : sans champ, le robot ne bouge pas. Couper le champ suffit à tout arrêter.
- Désactivation définitive : le nickel est un aimant doux, il est aimanté par le champ du banc lui-même. Le chauffer au-delà de sa température de Curie (358 °C) ne le désactive donc **pas** de façon durable : il retrouve ses propriétés en refroidissant. Pour neutraliser un robot, dissoudre la couche de nickel (chlorure ferrique, sous hotte) ou détruire la structure ; pour un usage sans récupération, préférer les matériaux biodégradables (voir docs/idees.md).
- Banc de commande : double arrêt d'urgence (matériel en série avec EN et logiciel), chien de garde, budget thermique des bobines (voir controle/nomenclature.md). Les bobines peuvent dépasser 60 °C : ne pas les toucher en fonctionnement.
- Le nickel est toxique : couche de titane obligatoire, aucun usage sur le vivant sans comité d'éthique.
- Travail en plateforme encadrée.
