# La Réserve — document de conception

> **Version 0.2 — brouillon de travail.**
> Tous les chiffres sont provisoires. Ils sont posés pour être testés par le
> simulateur d'agents, pas pour être implémentés tels quels. Aucune interface
> ne doit être écrite avant que le simulateur ait validé leur ordre de grandeur.
>
> *Changements depuis la 0.1 : le territoire remplace les objets comme dépense
> principale ; la Réserve devient continue ; les mouvements sont publics et
> nominatifs en direct ; plus aucun horaire contraint sauf le vote.*

---

## 1. Pitch

Un monde partagé, une seule ressource commune, une carte à occuper.

Chaque case de territoire que tu t'appropries pour te distinguer des autres
prélève sur la réserve qui fait vivre tout le monde — d'abord à l'achat, puis
en continu, tant que tu la possèdes. Si la réserve s'épuise, le monde s'effondre
et chacun repart de zéro.

Le score collectif est **l'âge du monde**. Le record à battre est celui des
mondes précédents.

---

## 2. Invariants

Règles de conception qui ne doivent jamais être cassées.

1. **La tentation n'est jamais étiquetée comme mauvaise.** Il n'existe aucun
   bouton « trahir ». Il n'existe qu'une carte à conquérir et une jauge qui
   descend.
2. **Tout est public et nominatif, en direct — mais le système n'éditorialise
   jamais.** Il énonce des faits chiffrés. Il ne qualifie personne, n'affiche
   aucun jugement, et ne propose aucun mécanisme dirigé contre un individu.
3. **Rien ne cible jamais un joueur nommément.** Les mesures collectives
   désignent des catégories définies par un seuil chiffré, jamais des pseudos.
   Sans cette règle, le projet devient une machine à harceler.
4. **Deux héritages mutuellement exclusifs** : ton territoire (sauvé uniquement
   par le Bunker) ou ta réputation. Jamais les deux.
5. **Le monde doit pouvoir mourir.** Un effondrement impossible tue la tension ;
   un effondrement systématique tue le jeu.
6. **Aucun argent réel**, à aucun moment, sous aucune forme.
7. **Aucun asset dessiné à la main.** Toute distinction visuelle est
   procédurale.
8. **Aucun horaire contraint**, sauf la clôture du vote. On joue quand on veut.

---

## 3. Le temps

Il n'y a **pas de résolution nocturne**, pas de fenêtre d'achat, pas d'heure de
distribution. Tout coule en continu : le revenu s'accumule, la Réserve
s'écoule, les Fissures tombent à la seconde où elles sont dues.

Trois seuls rendez-vous horodatés, en `Europe/Paris` :

| Heure | Événement |
|-------|-----------|
| `21:00` | **Clôture du vote**, quand un vote est ouvert (voir §11) |
| `09:00` | **Publication du bulletin** sur les réseaux (voir §15) |
| — | Le **Journal des 24 heures** est glissant, jamais figé |

---

## 4. La Réserve

Ressource unique, partagée, affichée en permanence et en direct.

### Modèle continu

La Réserve n'est pas un nombre mis à jour par un traitement périodique, mais une
fonction du temps, stockée comme un triplet :

```
(valeur_ref, instant_ref, taux)

Réserve(t) = clamp( valeur_ref + taux × (t − instant_ref),  0,  capacité )
```

Le triplet n'est réécrit qu'aux **événements réels** : achat ou abandon d'une
case, don, entrée ou sortie d'un joueur du décompte des actifs. Entre deux
événements, le client extrapole localement — la jauge coule sans aucun sondage
réseau.

### Le taux

Soit `N` le nombre de joueurs actifs (voir §13) et `E_i` l'entretien du
territoire du joueur `i` (voir §6) :

```
taux (par jour) = g × N  −  c × N  −  Σ E_i
                  └── régénération ──┘   └ entretien des territoires ┘
```

| Paramètre | Valeur | Rôle |
|-----------|--------|------|
| `g` | `10` | régénération par joueur actif et par jour |
| `c` | `6`  | consommation par joueur actif et par jour |
| `K` | `100` | capacité de la Réserve par joueur actif |
| — | `50 × N` | Réserve à la naissance d'un monde |

**Surplus écologique** = `(g − c) × N` = `4 × N` par jour.
C'est le budget d'entretien que le monde absorbe sans se dégrader. Tout ce qui
dépasse fait descendre la jauge.

### Le compte à rebours

Quand le taux est négatif, l'instant de la prochaine Fissure est **exactement
calculable** :

```
t_fissure = instant_ref + (valeur_ref / −taux)
```

Il est affiché en permanence — *« Fissure dans 14 h 22 »* — et recalculé à
chaque événement. Chaque case achetée par quelqu'un le fait bondir en avant,
sous les yeux de tous. C'est le principal dispositif de tension du jeu.

Côté technique, cela signifie **une seule tâche planifiée**, reprogrammée à
chaque événement. Aucun sondage, aucune boucle périodique.

---

## 5. Le joueur

**Revenu.** `10 éclats` par jour, accumulés **en continu**, sans condition et
sans action. Le revenu ne coûte rien à la Réserve : exister n'est pas une faute.

**Bourse.** Les éclats non dépensés s'accumulent sans limite ni décote en v1.
*(Question ouverte — voir §18.)*

**Territoire.** L'ensemble des cases possédées dans le monde courant. **Perdu à
l'effondrement**, sauf Bunker.

**Deux compteurs permanents**, publics, cumulés sur tous les mondes traversés :

- `rendu` — total des éclats versés à la Réserve et des cases abandonnées
- `prélevé` — total des ponctions et des entretiens causés par ton territoire

Ils survivent à tout et déterminent ton titre affiché : **Pilier**,
**Habitant**, **Prodigue**, **Déserteur**.

---

## 6. Le territoire

### La carte

Une grille d'hexagones, unique et partagée. Sa taille est de `8 × N` cases,
recalculée à mesure que la population évolue — la carte grandit avec le monde,
mais moins vite que l'appétit qu'il contient.

Chaque joueur a une couleur. La carte est l'écran principal, et elle raconte
tout d'un coup d'œil.

### Acquérir

On achète une case **adjacente** à son territoire. Une case isolée peut être
prise pour fonder une colonie, à surcoût. Deux prétendants sur la même case :
le premier arrivé l'emporte.

Pour la `n`-ième case d'un joueur :

| | Formule | n=1 | n=5 | n=10 | n=30 | n=50 |
|---|---|---|---|---|---|---|
| **Prix** (éclats) | `3 × n` | 3 | 15 | 30 | 90 | 150 |
| **Ponction** (Réserve, immédiate) | `2 × n^1.5` | 2 | 22 | 63 | 329 | 707 |

### Entretenir

Chaque case possédée prélève sur la Réserve **en continu**, tant qu'elle est
possédée. Pour un joueur détenant `n` cases :

```
E(n) = 0,5 × n^1,3   points de Réserve par jour
```

| n | 1 | 5 | 10 | 30 | 50 |
|---|---|---|---|---|---|
| **Entretien / jour** | 0,5 | 4,1 | 10 | 41 | 81 |

**C'est le mécanisme central du jeu.** Un joueur avide n'est pas un incident
ponctuel, c'est une fuite permanente. Le taux d'écoulement de la Réserve *est*
la somme de l'avidité de tout le monde, en direct.

### Le point de calibrage

À `N = 100`, le budget écologique est de `400`/jour.
Si chaque joueur possède **5 cases**, l'entretien total vaut `100 × 4,1 = 410`.

**Le monde soutient donc environ cinq cases par habitant**, alors que la carte
en offre huit. La modestie collective est exactement viable, il reste de la
place pour s'étendre, et chaque expansion au-delà creuse. C'est la propriété
qu'on veut, et c'est elle que le simulateur doit confirmer.

### Céder

Abandonner une case rend **la moitié de sa ponction d'achat** à la Réserve et
supprime son entretien. C'est le geste collectif du jeu — mais ce n'est pas un
bouton moral : c'est renoncer, publiquement, à du statut visible.

### Ce qu'on ne fait pas en v1

**Aucune conquête entre joueurs.** L'ennemi est l'effondrement, pas le voisin.
La pression foncière entre territoires est une piste de v3, pas un préalable.

### Le cosmétique, réduit à sa place

Couleur de territoire, motif de remplissage, emblème procédural, titre affiché.
Achetables, purement décoratifs, ponction faible et fixe. C'est un accessoire de
la carte, pas un système parallèle.

---

## 7. Contribuer

Verser des éclats à la Réserve, à tout moment, au taux **1 éclat → 2 points**.

Le taux est volontairement favorable : un effort coordonné doit pouvoir sauver
un monde en danger. À `N = 100`, si chacun verse son revenu du jour, la Réserve
gagne `2000`, soit cinq jours de budget écologique.

Contribuer ne procure **aucune distinction visuelle immédiate**. Cela n'alimente
que le compteur permanent `rendu`. C'est le prestige lent, opposé au prestige
éclatant du territoire.

---

## 8. Transparence

### Le flux en direct

Tout mouvement de la Réserve est publié immédiatement, **avec l'identité de son
auteur** :

```
14:02  Marc a pris la case F-17        −63 Réserve     Fissure avancée de 2 h 10
14:09  Inès a versé 40 éclats          +80 Réserve     Fissure repoussée de 41 min
```

Chaque ligne indique l'effet sur le compte à rebours. C'est ce qui rend la
conséquence collective d'un geste individuel immédiatement lisible.

Le système énonce des faits. Il n'y a **aucun bouton de réaction, aucun vote
dirigé contre une personne, aucun qualificatif** (invariant n°2).

### Le Journal des 24 heures

Un récapitulatif glissant, jamais figé : cases prises et abandonnées, éclats
versés, ponction totale, variation nette de la Réserve, plus gros contributeur,
plus grosse ponction.

### Le tableau des consommations

Pour chaque joueur : cases possédées, entretien quotidien, et **part du budget
écologique mondial** qu'il consomme. Factuel, trié, public.

---

## 9. Fissures, Effondrement, Renaissance

**Fissure** — déclenchée à l'instant exact où la Réserve atteint `0`.

- La Réserve est relevée à `20 × N`
- La capacité `K` est réduite de `25 %`, définitivement pour ce monde
- L'événement est affiché en grand et horodaté à la seconde

Le monde devient structurellement plus fragile après chaque Fissure.

**Effondrement** — à la troisième Fissure.

- Toutes les bourses et tous les territoires sont détruits
- Les compteurs permanents et les titres sont conservés
- Le monde est archivé dans la **Galerie des mondes morts** : durée de vie,
  courbe de la Réserve, carte finale, cause du décès, plus grands contributeurs,
  plus grands consommateurs
- Un nouveau monde naît immédiatement au Jour 1, carte vierge

**Le record** — l'âge du monde le plus vieux jamais atteint, affiché en
permanence. C'est le score collectif, et c'est ce qui fait du jeu un défi plutôt
qu'une leçon de morale.

---

## 10. Jalons

Aux jours `10`, `30` et `100` de la vie d'un monde :

- tous les habitants reçoivent une marque permanente attestant qu'ils étaient là
- la régénération `g` augmente de `+1` (jour 10) puis `+1` (jour 30) : un monde
  vieux produit davantage, ce qui récompense la longévité pour tous
- la carte s'agrandit légèrement

---

## 11. Le Bunker *(v2)*

L'objet central du jeu.

**Coût** : `500 éclats` — à peu près tout ce qu'un joueur peut gagner pendant la
vie entière d'un monde. L'acheter suppose de n'avoir presque rien acquis
d'autre.

**Ponction** : `2500`, prélevés d'un coup. Se sauver soi-même se paie
massivement sur les autres, et le compte à rebours bondit à la seconde.

**Effet** : **ton territoire traverse l'effondrement.** Au Jour 1 du monde
suivant, la carte vierge porte déjà une tache qui ne t'appartient pas.

**Contrepartie** : compteurs permanents remis à zéro, et marque **Déserteur**,
définitive, sur tous les mondes à venir.

**Riposte** : le vote peut cibler la catégorie « détenteurs de Bunker » —
surtaxe d'entretien, confiscation partielle, exclusion du prochain monde.

Le Bunker est la formulation la plus courte du thème : deux choses traversent
les mondes, ton bien ou ton honneur, et il faut choisir.

---

## 12. Le vote *(v2)*

**Le seul élément horodaté du jeu.** Déclenché à l'ouverture d'une Fissure, et
uniquement là : le scrutin est réservé aux moments de crise, c'est ce qui lui
donne son poids.

- ouverture immédiate à la Fissure, **clôture à `21:00`** le jour suivant
- trois options proposées par le système, adaptées à l'état du monde
- majorité simple, quorum minimal, statu quo en dessous du quorum
- application immédiate, à tous
- exemples : plafonner le territoire par habitant pendant une semaine ;
  surtaxer l'entretien au-delà d'un seuil de cases ; suspendre les
  acquisitions pendant vingt-quatre heures ; confisquer une part des Bunkers

Les options désignent toujours des **catégories chiffrées**, jamais des joueurs
(invariant n°3).

---

## 13. Paramètres initiaux — récapitulatif

| Symbole | Valeur | Description |
|---------|--------|-------------|
| `g` | 10 | régénération / joueur actif / jour |
| `c` | 6 | consommation / joueur actif / jour |
| `K` | 100 | capacité Réserve / joueur actif |
| — | 50 × N | Réserve à la naissance d'un monde |
| — | 20 × N | Réserve après une Fissure |
| — | −25 % | perte de capacité par Fissure |
| — | 3 | Fissures avant Effondrement |
| revenu | 10 / jour | continu |
| taille de carte | 8 × N | cases |
| prix d'une case | `3 n` | éclats |
| ponction d'achat | `2 n^1.5` | Réserve, immédiate |
| entretien | `0,5 n^1.3` | Réserve / jour, continu |
| remboursement d'abandon | 50 % | de la ponction d'achat |
| taux de don | 1 → 2 | éclat vers Réserve |
| maturation | 7 jours | avant revenu et comptage dans `N` |
| inactivité | 7 jours | avant sortie de `N` |
| clôture du vote | 21:00 | Europe/Paris |

---

## 14. Garde-fous

**Définition de `N`.** Seuls les joueurs **actifs** comptent : connectés au
moins une fois dans les 7 derniers jours, compte âgé de plus de 7 jours. Un
compte inactif ne contribue ni à `g` ni à `c`. Sans cette règle, créer des
comptes dormants augmenterait mécaniquement le surplus du monde — un exploit
trivial. *Un joueur qui sort du décompte conserve son territoire, mais son
entretien reste prélevé.*

**Résistance au multi-compte.** Risque vital : dix comptes qui s'étendent, c'est
un monde mort par semaine.

- maturation obligatoire de 7 jours avant tout revenu
- coût en temps croissant pour les créations répétées depuis une même origine
- audit public des schémas suspects, publié plutôt que masqué
- entrée sur invitation avec parrain visible *(v2)*

**Transparence sans mise au pilori.** L'identité est publique, le jugement ne
l'est pas. Aucun bouton de réaction, aucun classement intitulé « les pires »,
aucun qualificatif produit par le système. Les chiffres parlent, le produit se
tait.

**Jamais de ciblage nominatif.** Voir invariant n°3.

**Modération.** Les pseudos sont du contenu public : politique écrite avant le
lancement, renommage d'office possible, journal des décisions.

**Arrêt d'urgence.** Mécanisme documenté publiquement permettant de geler le
monde en cas de bug économique majeur. Documenté = pas de soupçon d'arbitraire.

---

## 15. Direction artistique

**Référence** : Mini Metro. Retenue pour une raison précise — c'est une
esthétique de **diagramme**, et le jeu parle d'une carte, d'une jauge et de
distributions. Le style et le sujet coïncident.

**Conséquence pratique** : aucune image bitmap dans le produit. Tout est SVG et
CSS. Aucun asset à produire, aucune incohérence possible, et le générateur
d'emblèmes partage les primitives de l'interface.

> L'IA sert à générer le **système** — palette, primitives, code du générateur —
> pas des images. Des rendus bitmap seraient incohérents entre eux, lourds et
> impossibles à garder homogènes sur des milliers de territoires.

### Principes

- **Primitives géométriques uniquement** : hexagone (case), barre (Réserve),
  ligne (frontière), trait fracturé (Fissure)
- **Aplats, pas de dégradés, pas d'ombres, pas de textures**
- **Traits fins et constants**, beaucoup de blanc
- **Typographie géométrique**, chiffres tabulaires partout
- **La retenue partout, le drame dans deux canaux seulement : la couleur et le
  mouvement.** La jauge change de teinte en s'écoulant, le compte à rebours
  bondit visiblement à chaque prise, une Fissure craquelle la mise en page,
  l'effondrement désature tout l'écran.
- **Rien ne bouge sans raison.** La seule animation permanente est l'écoulement
  de la jauge — et elle est le sujet.

### Palette de départ

| Rôle | Clair | Sombre |
|------|-------|--------|
| Fond | `#F5F3EE` | `#14171A` |
| Encre | `#16181B` | `#ECEAE4` |
| Réserve saine | `#2E7D62` | `#3FA37F` |
| Réserve tendue | `#D9A441` | `#E3B55C` |
| Réserve critique | `#C4452F` | `#D95C43` |
| Neutre / structure | `#4A6FA5` | `#6B8FC4` |

Les couleurs de territoire sont générées dans un espace perceptuellement
uniforme, à luminance fixe, pour que cent territoires restent distinguables sans
qu'aucun ne domine visuellement.

**Format** : portrait, une colonne, pensé pour le pouce. La carte occupe le
haut, la jauge et le compte à rebours sont fixes, le flux défile en dessous.

---

## 16. Le bulletin quotidien

Généré automatiquement à `09:00`, publié tel quel sur les réseaux.

Contenu fixe : jour du monde, niveau de la Réserve et sa variation sur 24 h,
compte à rebours courant, cases prises et abandonnées, ponction totale, plus
gros contributeur, plus gros consommateur, et **la carte** — qui est le visuel
principal, et qui raconte à elle seule l'état moral du monde.

Rendu par le **même générateur SVG que l'interface**, exporté en PNG. Cohérence
garantie, zéro production graphique, une publication par jour pendant des mois.

Gabarits d'événement : Fissure, Jalon, achat de Bunker, et surtout
**Effondrement** — le contenu majeur, récurrent, qui raconte la mort d'un monde
avec sa carte finale et ses responsables.

---

## 17. Architecture

- **Réserve continue.** Triplet `(valeur, instant, taux)`, réécrit uniquement
  aux événements. Aucun traitement périodique, aucun sondage. Le client
  extrapole localement entre deux événements.
- **Une seule tâche planifiée** : la Fissure, à l'instant exact calculé,
  reprogrammée à chaque événement qui modifie le taux.
- **Idempotence de la Fissure.** Clé unique par occurrence : une Fissure
  appliquée deux fois détruit la confiance définitivement.
- **Event sourcing.** Toute l'économie est un journal immuable, l'état courant
  une projection. On obtient gratuitement le rejeu d'un monde, l'audit d'une
  contestation et l'intégralité des courbes.
- **Concurrence sur les cases.** Deux acheteurs sur la même case : sérialisation
  stricte, contrainte d'unicité en base, pas d'optimisme.
- **Flux temps réel** vers les clients connectés, événements seulement.
- **Rendu du bulletin** côté serveur, SVG → PNG.
- **Simulateur d'agents** — premier livrable, avant toute interface.

---

## 18. Découpage

**v0 — le simulateur.** Agents synthétiques, mille mondes simulés, distribution
des durées de vie. Aucune interface. C'est ce qui décide des chiffres.

**v1 — le monde qui tourne.** Carte, acquisition et abandon de cases, entretien
continu, Réserve continue, compte à rebours, flux nominatif en direct, Journal
des 24 heures, contribution, Fissures, Effondrement, renaissance, compteurs
permanents, bulletin quotidien.

**v2 — le drame.** Bunker, vote de crise, Jalons, Galerie des mondes morts,
invitations, cosmétique.

**v3 — l'échelle.** Pression foncière entre territoires, coalitions déclarées,
cercles partageant une réserve commune.

---

## 19. Questions ouvertes, à trancher par le simulateur

1. **Les exposants sont-ils les bons ?** `n^1.5` à l'achat et `n^1.3` en
   entretien décident à eux seuls de la vitesse de concentration du territoire.
   C'est la question centrale.
2. **Un monde vit-il 3 à 6 semaines** avec des frayeurs régulières ?
3. **Faut-il une décote sur l'épargne ?** Sans elle, thésauriser est peut-être
   dominant. Avec elle, le Bunker devient inatteignable.
4. **La transparence nominative fait-elle converger vers la conformité ?** Si
   plus personne n'ose s'étendre, le monde devient immortel et le jeu s'éteint.
   C'est le risque symétrique de l'effondrement, et il faut le mesurer.
5. **Huit cases par habitant est-elle la bonne taille de carte ?** Trop grande :
   pas de rareté. Trop petite : blocage et frustration.
6. **Le taux de don 1→2 est-il trop généreux ?**
7. **Trois Fissures est-il le bon nombre ?**
8. **Comment se comporte le modèle à `N` très petit** (5 à 20 joueurs), qui est
   la situation réelle des premières semaines ?

### Agents à simuler

`conquérant` (s'étend dès qu'il peut) · `épargnant` (vise le Bunker) ·
`pilier` (verse tout, s'étend peu) · `suiveur` (s'étend si la jauge est haute,
se retient si elle est basse) · `opportuniste` (s'étend juste avant
l'effondrement prévisible) · `conformiste` (s'aligne sur la moyenne visible) ·
`inactif` (se connecte un jour sur trois, mais son entretien court toujours)

Le `suiveur` et le `conformiste` sont les plus proches du comportement humain
réel sous transparence totale. Ce sont eux qui décideront de tout.
