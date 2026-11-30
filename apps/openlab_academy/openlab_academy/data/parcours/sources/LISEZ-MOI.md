# Sources : des fichiers qui ne sont pas des parcours du catalogue

`charger_dossier` lit `data/parcours/*.yaml` et son `glob` **ne descend pas** : rien ici n'est semé,
et personne ne peut s'inscrire à ce qui s'y trouve.

## `06-ia-agentique.yaml`

Les dix-huit séances d'origine, d'un seul bloc. C'est d'elles que `docs/Ressources/decouper_agents_ia.py`
produit les quatre parties `19` à `22`, réunies par la filière « IA agentique ».

**Le fichier reste la source de vérité.** Une séance se corrige ici, puis on relance le script : les
quatre parties sont réécrites, et `tests/test_filiere_agents_ia.py` compare les deux copies séance par
séance. Corriger directement une partie fait rougir la suite.

Il a d'abord été livré **en plus** des quatre parties, et le catalogue a porté deux entrées pour la
même matière : « IA agentique », dix-neuf leçons, à côté de « Parcours Agents IA », vingt-deux séances.
C'était un oubli du découpage, pas un choix. Le fichier est revenu ici le 28 novembre 2026, et la
filière a repris son titre le 30 : « Parcours Agents IA » disait la forme, « IA agentique :
comprendre, concevoir et maîtriser les agents IA » dit la matière. Le nom ne désigne plus qu'une
seule chose, puisque le bloc a quitté le catalogue.
