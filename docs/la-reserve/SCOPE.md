# La Réserve — périmètre du projet

> **Périmètre fermé.** Ce document liste ce qui sera construit, dans quel ordre,
> et ce qui ne le sera pas. Il ne s'élargit pas en cours de route : toute idée
> qui survient pendant le développement va dans `PLUS-TARD.md`, sans discussion.

---

## 1. Ce qu'on cherche

Trois objectifs, par ordre de priorité. Ils servent d'arbitre en cas de doute.

1. **Finir.** Un projet solo qui n'est pas en ligne ne vaut rien. Toute décision
   qui rallonge le chemin vers la mise en ligne est suspecte.
2. **Produire du contenu sans effort.** Le jeu doit fabriquer lui-même une
   publication par jour et un événement spectaculaire toutes les quelques
   semaines.
3. **Valoir en entretien.** Trois sujets techniques défendables : la simulation
   continue, la cohérence transactionnelle, la résistance au multi-compte.

Ce qu'on ne cherche **pas** : la profondeur de jeu, la rétention à long terme,
la monétisation, l'application mobile native.

---

## 2. Ce qui est gelé

Décisions arrêtées. Elles ne se rediscutent plus avant la mise en ligne de la v1.

- **Une seule stat** : la Réserve. Pas de seconde jauge.
- **Quatre nombres** : bourse, Réserve, taux, compte à rebours.
- **Trois verbes** : acheter, donner, voter. Jamais quatre.
- **Quatre objets** au catalogue. Pas cinq.
- **Une parcelle par joueur**, définitive, non échangeable.
- **Les individus achètent, le collectif légifère.** Le vote ne choisit pas
  d'objet.
- **Un seuil, un événement** : la Réserve à zéro, l'effondrement. Pas de palier
  intermédiaire.
- **Le score d'une ville est son éclat cumulé**, pas sa durée.
- **Aucun horaire** sauf la clôture du vote à `21:00`.
- **Aucun asset bitmap.** SVG procédural uniquement.
- **Web, portrait, sans installation.** Pas d'application native.

---

## 3. Hors périmètre pour la v1

Explicitement exclu. Ce n'est pas « plus tard si on a le temps », c'est non.

| Exclu | Pourquoi |
|---|---|
| Le Bunker | Demande des habitués pour que le drame porte. v2. |
| Conquête, échange, marché entre joueurs | L'ennemi est l'effondrement, pas le voisin. |
| Messagerie, chat, commentaires | Coût de modération sans rapport avec le bénéfice. |
| Coalitions, guildes, cercles | Problème de riche. |
| Bâtiments illustrés, personnalisation fine | Production graphique infinie. |
| Ville, seconde stat, gestion de ressources | Écarté : la ville dilue le dilemme en problème d'optimisation collective, et les stats multiples sont l'usine à gaz. |
| Comptes sociaux, OAuth, profils riches | Un pseudo et un cookie suffisent. |
| Notifications push, application mobile | Le bulletin quotidien joue ce rôle. |
| Classements de joueurs | Contraire à l'invariant n°2. |
| Saisons thématiques, événements scénarisés | Contenu à produire à perpétuité. |

---

## 4. Les lots

Estimations en **soirées** de travail effectif, pour un développeur seul assisté
par Claude Code. Total : **16 à 21 soirées**, soit six à huit semaines à deux ou
trois soirées par semaine.

### Lot 0 — Le simulateur · 2 soirées

Un script, aucune interface. Il simule mille villes peuplées d'agents
synthétiques et sort la distribution des durées de vie et des éclats cumulés.

**Livre** : les chiffres définitifs du catalogue et des formules.
**Fini quand** : une ville médiane vit entre trois et six semaines, et
qu'aucune stratégie individuelle ne domine trivialement.
**Risque** : c'est le lot qui peut invalider le design. C'est exactement pour ça
qu'il est en premier.

Agents à simuler : `ostentatoire` · `épargnant` · `pilier` · `suiveur`
(construit si la jauge est haute) · `conformiste` (s'aligne sur la moyenne
visible) · `opportuniste` · `inactif`.

### Lot 1 — Le noyau · 3 à 4 soirées

Modèle de données, journal d'événements immuable, Réserve continue en triplet,
calcul du taux et du compte à rebours, tâche planifiée unique de l'effondrement,
renaissance.

**Livre** : une ville qui vit et meurt correctement, pilotée en ligne de
commande.
**Fini quand** : on peut rejouer l'histoire complète d'une ville depuis son
journal, et qu'un effondrement rejoué deux fois ne s'applique qu'une fois.
**Risque** : l'idempotence. À traiter sérieusement dès le premier jour.

### Lot 2 — La ville jouable · 4 à 5 soirées

Inscription, attribution de parcelle, boutique, achat et retrait d'objets, don,
carte en SVG, la jauge, le compte à rebours.

**Livre** : le jeu est jouable de bout en bout par un navigateur.
**Fini quand** : deux navigateurs sur deux machines voient la même carte évoluer
en direct.
**Risque** : le rendu de la carte à mille parcelles sur mobile. Prévoir les
niveaux de détail dès le départ.

### Lot 3 — Le vote quotidien · 2 soirées

Génération de la question du jour, trois options, scrutin, clôture à 21:00,
application de l'effet, historique public.

**Livre** : le rendez-vous quotidien.
**Fini quand** : un effet voté modifie visiblement le taux et l'historique le
montre.
**Risque** : faible. Garder la contrainte « un multiplicateur, une durée ».

### Lot 4 — Le flux et le bulletin · 3 soirées

Flux temps réel nominatif, Journal des 24 heures, générateur d'image SVG → PNG,
publication automatique à 09:00, gabarit d'effondrement.

**Livre** : la machine à contenu.
**Fini quand** : un bulletin part tout seul, sans intervention, deux jours de
suite.
**Risque** : la publication automatique sur les réseaux. Prévoir un repli manuel.

### Lot 5 — La mise en ligne · 2 à 3 soirées

Hébergement, sauvegardes, maturation des comptes, limitation par origine, audit
public, politique de modération, arrêt d'urgence, page « comment ça marche ».

**Livre** : le projet est public.
**Fini quand** : la première ville tourne avec de vrais inconnus dedans.
**Risque** : le multi-compte. C'est le seul risque qui peut tuer le projet après
le lancement.

---

## 5. Ce que « fini » veut dire

La v1 est terminée quand, **simultanément** :

- une ville tourne en continu avec des inconnus dedans ;
- un bulletin est publié automatiquement chaque matin depuis au moins une
  semaine ;
- au moins une ville s'est effondrée et une nouvelle a démarré toute seule ;
- le classement des villes mortes affiche au moins deux entrées.

Tant que ces quatre points ne sont pas atteints, **on n'ajoute rien**.

---

## 6. La règle anti-éparpillement

Une seule, et elle vaut pour toute la durée du projet.

> Toute idée qui n'est pas dans ce document va dans `PLUS-TARD.md`,
> immédiatement, sans être discutée. On y revient après la mise en ligne de la
> v1, jamais avant.

Le but de cette règle n'est pas de perdre les bonnes idées — elles sont notées.
Il est de ne jamais rouvrir le design pendant qu'on construit.
