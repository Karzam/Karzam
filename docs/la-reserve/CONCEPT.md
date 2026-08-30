# La Réserve — document de conception

> **Version 0.1 — brouillon de travail.**
> Tous les chiffres de ce document sont provisoires. Ils sont posés pour être
> testés par le simulateur d'agents, pas pour être implémentés tels quels.
> Aucune interface ne doit être écrite avant que le simulateur ait validé
> l'ordre de grandeur des paramètres.

---

## 1. Pitch

Un monde partagé, une seule ressource commune, une boutique quotidienne.

Chaque objet que tu t'offres pour te distinguer des autres prélève sur la
réserve qui fait vivre tout le monde. Si la réserve s'épuise, le monde
s'effondre et chacun repart de zéro.

Le score collectif est **l'âge du monde**. Le record à battre est celui des
mondes précédents.

---

## 2. Invariants

Règles de conception qui ne doivent jamais être cassées, quelle que soit
l'évolution du jeu.

1. **La tentation n'est jamais étiquetée comme mauvaise.** Il n'existe aucun
   bouton « trahir ». Il n'existe que de beaux objets et une jauge.
2. **L'égoïsme est toujours visible, jamais puni par le système.** Le jeu
   révèle ; il ne sanctionne pas. La sanction, s'il y en a une, est sociale.
3. **Rien ne cible jamais un joueur nommément.** Les mesures collectives
   désignent des catégories, jamais des pseudos. Sans cette règle, le projet
   devient une machine à harceler.
4. **Deux monnaies éternelles, mutuellement exclusives** : tes possessions
   (sauvées uniquement par le Bunker) ou ta réputation. Jamais les deux.
5. **Le monde doit pouvoir mourir.** Un effondrement impossible tue la tension ;
   un effondrement systématique tue le jeu. Le calibrage vise l'entre-deux.
6. **Aucun argent réel**, à aucun moment, sous aucune forme.
7. **Aucun asset dessiné à la main.** Toute distinction visuelle est
   procédurale.

---

## 3. Boucle quotidienne

Fuseau de référence : `Europe/Paris`.

| Heure   | Événement |
|---------|-----------|
| `08:00` | **Aube.** Révélation intégrale des achats de la veille (qui, quoi, quelle ponction). Versement du revenu. Ouverture de la Boutique du Jour. |
| `08:00` → `23:00` | **Journée.** Achats, contributions. La jauge de Réserve est publique et en direct ; les auteurs des mouvements ne le sont pas. |
| `23:00` | **Fermeture.** Plus aucune transaction. |
| `00:00` | **Nuit.** Résolution : régénération, consommation, test de Fissure. |

La journée `J` est révélée à l'aube de `J+1`. Cette asymétrie est le cœur de la
tension : on agit en aveugle, mais sans impunité.

> **Note d'échelle.** À faible effectif, la jauge en direct désanonymise de fait
> les achats importants. C'est acceptable, et même souhaitable : à dix joueurs,
> le jeu est intime et chacun compte visiblement.

---

## 4. La Réserve

Ressource unique, partagée, visible en permanence.

Soit `N` le nombre de **joueurs actifs** (voir §13 pour la définition).

```
Réserve(J+1) = Réserve(J)
             + g × N          régénération naturelle
             - c × N          consommation nocturne
             - Σ ponctions    achats de la journée
             + 2 × Σ dons     contributions volontaires
```

Bornée par `0` et par la **capacité** `K × N`.

Valeurs initiales :

| Paramètre | Valeur | Rôle |
|-----------|--------|------|
| `g` | `10` | régénération par joueur actif et par jour |
| `c` | `6`  | consommation par joueur actif et par jour |
| `K` | `100` | capacité de la Réserve par joueur actif |
| Réserve à la naissance d'un monde | `50 × N` | la moitié de la capacité |

**Surplus écologique** = `(g − c) × N` = `4 × N` par jour.
C'est le budget de ponction que le monde absorbe sans se dégrader. Tout ce qui
dépasse creuse.

---

## 5. Le joueur

**Revenu.** `10 éclats` par jour, automatiquement, sans condition. Le revenu ne
coûte rien à la Réserve : exister n'est pas une faute.

**Bourse.** Les éclats non dépensés s'accumulent sans limite ni décote en v1.
*(La question d'une décote sur l'épargne est ouverte — voir §18.)*

**Possessions.** Les objets achetés dans le monde courant. Visibles sur le
profil et à côté du pseudo partout dans l'interface. **Détruits à
l'effondrement**, sauf Bunker.

**Deux compteurs permanents**, publics, cumulés sur tous les mondes traversés :

- `donné` — total des éclats versés à la Réserve
- `dépensé` — total des ponctions causées par tes achats

Ils survivent à tout, et déterminent ton titre affiché : **Pilier**,
**Habitant**, **Prodigue**, **Déserteur**.

---

## 6. La Boutique du Jour

Une sélection d'objets renouvelée chaque aube, **en stock limité**. Le stock est
ce qui empêche la thésaurisation pure et crée l'urgence quotidienne : si tu
n'es pas là, quelqu'un d'autre l'aura.

| Rareté | Prix | Ponction | Ponction / prix | Stock quotidien |
|--------|------|----------|-----------------|-----------------|
| Commun   | `20`  | `8`   | 0,40 | illimité |
| Rare     | `70`  | `45`  | 0,64 | `max(3, N/20)` |
| Insigne  | `220` | `200` | 0,91 | `1` |
| Relique  | `450` | `520` | 1,16 | `1` tous les 3 jours |
| Bunker   | `500` | `2500`| 5,00 | `1` par monde *(v2)* |

**La ponction croît plus vite que le prix.** L'ostentation coûte au monde
davantage qu'elle ne coûte à son acheteur. C'est le mécanisme central : rien
n'est interdit, tout est facturé au collectif.

### Point de calibrage

À `N = 100` : budget écologique = `400`/jour, revenu total de la population =
`1000`/jour.

- Si toute la population dépense tout en **Communs** : `50 achats × 8 = 400`.
  **Le monde tient exactement.**
- Les mêmes éclats en **Rares** : `≈14 achats × 45 = 630`. Déficit `230`/jour.
- Les mêmes éclats en **Insignes** : `≈4 achats × 200 = 800`. Déficit `400`/jour.

Autrement dit : la modestie collective est exactement soutenable, et chaque
degré de luxe creuse. C'est la propriété qu'on veut, et c'est elle que le
simulateur doit confirmer.

### Les objets eux-mêmes

Aucune illustration. La distinction est **typographique et générative** :

- titres affichés à côté du pseudo
- couleurs et effets de pseudo
- cadres et fonds de profil
- **emblèmes procéduraux** : `(forme de base, subdivision, rotation, palette,
  graine)` → SVG. Quelques primitives suffisent à produire des milliers de
  combinaisons uniques et cohérentes.
- position sur le Mur d'honneur

---

## 7. Contribuer

Verser des éclats à la Réserve, à tout moment, au taux **1 éclat → 2 points de
Réserve**.

Le taux est volontairement favorable : un effort coordonné doit pouvoir sauver
un monde en danger. À `N = 100`, si chacun verse son revenu du jour, la Réserve
gagne `2000` — cinq jours de budget écologique.

Contribuer ne procure **aucune distinction visuelle immédiate**. Cela n'alimente
que le compteur permanent `donné`. C'est le prestige lent, opposé au prestige
éclatant des objets.

---

## 8. Fissures, Effondrement, Renaissance

**Fissure** — déclenchée quand la Réserve atteint `0` à la résolution nocturne.

- La Réserve est relevée à `20 × N`
- La capacité `K` est réduite de `25 %`, définitivement pour ce monde
- L'événement est affiché en grand et daté

Le monde devient donc structurellement plus fragile après chaque Fissure. La
spirale existe, mais elle prend du temps.

**Effondrement** — à la troisième Fissure.

- Toutes les bourses et toutes les possessions sont détruites
- Les compteurs permanents et les titres sont conservés
- Le monde est archivé dans la **Galerie des mondes morts** : durée de vie,
  courbe de la Réserve, cause du décès, plus grands contributeurs, plus grandes
  ponctions
- Un nouveau monde naît immédiatement au Jour 1, avec un nouveau numéro et un
  nouveau nom

**Le record** — l'âge du monde le plus vieux jamais atteint est affiché en
permanence sur l'écran d'accueil. C'est le score collectif, et c'est ce qui
transforme le jeu en défi plutôt qu'en leçon de morale.

---

## 9. Jalons

Aux jours `10`, `30` et `100` de la vie d'un monde :

- tous les habitants reçoivent une marque permanente attestant qu'ils étaient là
- la régénération `g` augmente de `+1` (jour 10) puis `+1` (jour 30) : un monde
  vieux est un monde plus riche, ce qui récompense la longévité pour tous
- les plus gros détenteurs du moment reçoivent un objet exclusif

---

## 10. Le Bunker *(v2)*

L'objet central du jeu, et le plus dangereux à équilibrer.

**Coût** : `500 éclats` — soit à peu près tout ce qu'un joueur peut gagner
pendant la vie entière d'un monde. L'acheter suppose de n'avoir rien acheté
d'autre, jamais.

**Ponction** : `2500`, prélevés d'un coup. Se sauver soi-même se paie
massivement sur les autres, et cela se voit à la seconde.

**Effet** : tes possessions et ta bourse traversent l'effondrement et
t'accompagnent dans le monde suivant.

**Contrepartie** : tes compteurs permanents sont remis à zéro et tu es marqué
**Déserteur**, définitivement, sur tous les mondes à venir.

**Publicité** : l'achat déclenche une annonce mondiale immédiate.

**Riposte** : le vote d'urgence peut cibler la catégorie « détenteurs de
Bunker » — surtaxe, confiscation partielle, exclusion du prochain monde. Le
Déserteur est riche, jamais intouchable.

Le Bunker est la formulation la plus courte du thème du jeu : deux choses
traversent les mondes, tes biens ou ton honneur, et il faut choisir.

---

## 11. Vote d'urgence *(v2)*

Déclenché à l'ouverture d'une Fissure, et uniquement là. Le vote formel est
réservé aux moments de crise : c'est ce qui lui donne son poids.

- trois options proposées par le système, adaptées à l'état du monde
- majorité simple, quorum minimal, statu quo en dessous du quorum
- application immédiate, à tous
- exemples : rationner le revenu pendant trois jours ; surtaxer les catégories
  les plus dépensières ; fermer la Boutique pendant vingt-quatre heures ;
  confisquer une part des Bunkers

---

## 12. Paramètres initiaux — récapitulatif

| Symbole | Valeur | Description |
|---------|--------|-------------|
| `g` | 10 | régénération / joueur actif / jour |
| `c` | 6 | consommation / joueur actif / jour |
| `K` | 100 | capacité Réserve / joueur actif |
| — | 50 × N | Réserve à la naissance d'un monde |
| — | 20 × N | Réserve après une Fissure |
| — | −25 % | perte de capacité par Fissure |
| — | 3 | Fissures avant Effondrement |
| revenu | 10 | éclats / joueur / jour |
| taux de don | 1 → 2 | éclat vers Réserve |
| maturation | 7 jours | avant revenu et comptage dans `N` |
| inactivité | 7 jours | avant sortie de `N` |

---

## 13. Garde-fous

**Définition de `N`.** Seuls les joueurs **actifs** comptent : connectés au
moins une fois dans les 7 derniers jours, et dont le compte a plus de 7 jours.
Un compte inactif ne contribue ni à `g` ni à `c`. Sans cette règle, créer des
comptes dormants augmenterait mécaniquement le surplus du monde — un exploit
trivial.

**Résistance au multi-compte.** C'est le risque vital du projet : dix comptes
qui dépensent, c'est un monde mort par semaine.

- maturation obligatoire de 7 jours avant tout revenu
- coût en temps croissant pour les créations répétées depuis une même origine
- audit public des schémas suspects, publié plutôt que masqué
- entrée sur invitation avec parrain visible *(v2)*

**Jamais de ciblage nominatif.** Voir invariant n°3. Toute mesure collective
porte sur une catégorie définie par un critère chiffré.

**Modération.** Les pseudos sont du contenu public : politique écrite avant le
lancement, possibilité de renommer d'office, journal des décisions.

**Arrêt d'urgence.** Un mécanisme documenté publiquement permettant de geler le
monde en cas de bug économique majeur. Documenté = pas de soupçon
d'arbitraire.

---

## 14. Direction artistique

**Référence** : Mini Metro. Retenue pour une raison précise — c'est une
esthétique de **diagramme**, et le jeu parle de jauges, de distributions et de
bulletins. Le style et le sujet coïncident.

**Conséquence pratique** : aucune image bitmap dans le produit. Tout est SVG et
CSS. Aucun asset à produire, aucune incohérence possible entre objets, et le
générateur d'emblèmes suit exactement les mêmes primitives que l'interface.

### Principes

- **Primitives géométriques uniquement** : cercle (joueur), barre (Réserve),
  hexagone (objet), trait fracturé (Fissure)
- **Aplats, pas de dégradés, pas d'ombres, pas de textures**
- **Traits fins et constants**, beaucoup de blanc
- **Typographie géométrique**, chiffres tabulaires obligatoires partout
- **La retenue partout, le drame dans deux canaux seulement : la couleur et le
  mouvement.** La jauge change de teinte en se vidant. Une Fissure craquelle
  littéralement la mise en page. L'effondrement désature tout l'écran.
- **Rien ne bouge sans raison.** Aucune animation décorative.

### Palette de départ

| Rôle | Clair | Sombre |
|------|-------|--------|
| Fond | `#F5F3EE` | `#14171A` |
| Encre | `#16181B` | `#ECEAE4` |
| Réserve saine | `#2E7D62` | `#3FA37F` |
| Réserve tendue | `#D9A441` | `#E3B55C` |
| Réserve critique | `#C4452F` | `#D95C43` |
| Neutre / structure | `#4A6FA5` | `#6B8FC4` |

Raretés : commun `gris`, rare `bleu`, insigne `violet`, relique `or`,
bunker `noir`.

**Format** : portrait, une colonne, pensé pour le pouce. La référence de mise
en page n'est pas Mini Metro (qui est spatial et paysage) mais plutôt un
tableau d'affichage de gare : une grande valeur, une liste dessous.

---

## 15. Le bulletin quotidien

Généré automatiquement à l'aube, publié tel quel sur les réseaux.

Contenu fixe : jour du monde, niveau de la Réserve et sa variation, nombre
d'achats par rareté, ponction totale, plus gros contributeur, plus grosse
ponction, et la courbe des sept derniers jours.

Rendu par le **même générateur SVG que l'interface**, exporté en PNG. Cohérence
de marque garantie, zéro production graphique, une publication par jour pendant
des mois sans écrire une ligne.

Les événements exceptionnels ont leur propre gabarit : Fissure, Jalon, achat de
Bunker, et surtout **Effondrement** — le contenu majeur, récurrent, qui raconte
la mort d'un monde avec sa courbe et ses responsables.

---

## 16. Architecture

Esquisse, à trancher avant la v1.

- **Résolution nocturne exactement-une-fois.** Une nuit appliquée deux fois
  détruit la confiance définitivement. Idempotence par clé de jour, transaction
  unique, reprise après panne testée.
- **Event sourcing.** Toute l'économie est un journal d'événements immuable ;
  l'état courant est une projection. On obtient gratuitement le rejeu d'un
  monde, l'audit des contestations et l'intégralité des courbes.
- **Cohérence sur le stock limité.** Trois exemplaires, quatre acheteurs
  simultanés : sérialisation stricte, pas d'optimisme.
- **Rendu du bulletin** côté serveur, SVG → PNG.
- **Simulateur d'agents** — le premier livrable, avant toute interface.

---

## 17. Découpage

**v0 — le simulateur.** Agents synthétiques, mille mondes simulés, distribution
des durées de vie. Aucune interface. C'est ce qui décide des chiffres.

**v1 — le monde qui tourne.** Revenu, Boutique du Jour à stock limité, ponction,
contribution, révélation à l'aube, Fissures, Effondrement, renaissance,
compteurs permanents, bulletin quotidien.

**v2 — le drame.** Bunker, vote d'urgence, Jalons, Galerie des mondes morts,
invitations.

**v3 — l'échelle.** Cercles partageant une réserve commune, coalitions
déclarées, audit par les joueurs.

---

## 18. Questions ouvertes, à trancher par le simulateur

1. **Quelle courbe de ponction** fait qu'un monde vit typiquement 3 à 6 semaines
   avec des frayeurs régulières ? C'est la question centrale.
2. **Faut-il une décote sur l'épargne ?** Sans elle, la thésaurisation pure est
   peut-être dominante. Avec elle, le Bunker devient inatteignable. À mesurer.
3. **Le stock limité suffit-il** à forcer la dépense, ou faut-il une pression
   supplémentaire ?
4. **Le taux de don 1→2 est-il trop généreux ?** Un sauvetage doit être possible
   mais coûteux.
5. **Trois Fissures est-il le bon nombre ?** Trop peu : mort brutale. Trop :
   agonie sans tension.
6. **Comment se comporte le modèle à `N` très petit** (5 à 20 joueurs), qui est
   la situation réelle des premières semaines ?

### Agents à simuler

`collectionneur` (achète dès qu'il peut) · `épargnant` (vise le Bunker) ·
`pilier` (verse tout) · `suiveur` (achète si la jauge est haute, se retient si
elle est basse) · `opportuniste` (achète juste avant l'effondrement prévisible)
· `inactif` (se connecte un jour sur trois)

Le `suiveur` est le plus proche du comportement humain réel. C'est lui qui
décidera de tout.
