# La Réserve — document de conception

> **Version 0.3 — brouillon de travail.**
> Les chiffres sont provisoires, posés pour être testés par le simulateur.
>
> *Changements depuis la 0.2 : suppression des Fissures et de l'expansion
> territoriale. Une parcelle unique par joueur, des objets qui achètent de la
> visibilité, un vote quotidien. La population devient elle-même une charge.*

---

## 1. Pitch

Une carte, une parcelle par personne, une réserve commune qui s'écoule.

Ta parcelle est une vitrine publique. Tout ce que tu y poses te rend visible
parmi des milliers d'autres — et draine la réserve qui fait vivre tout le monde,
en continu, tant que tu le possèdes. Quand la réserve atteint zéro, le monde
s'effondre et chacun repart de zéro.

Le score collectif est **l'âge du monde**. Le record est celui des mondes passés.

---

## 2. Le contrat : quatre nombres, trois verbes

Règle structurelle destinée à empêcher toute dérive. Rien ne s'ajoute au jeu
qui ne se réduise pas à ceci.

**Quatre nombres** — ta bourse · la Réserve · son taux d'écoulement · le compte
à rebours avant l'effondrement.

**Trois verbes** — acheter · donner · voter.

Toute idée nouvelle doit s'exprimer comme une modification de l'un des quatre
nombres. Sinon elle est refusée.

---

## 3. Invariants

1. **La tentation n'est jamais étiquetée comme mauvaise.** Aucun bouton
   « trahir ». Une boutique, une carte, une jauge.
2. **Tout est public et nominatif en direct, mais le système n'éditorialise
   jamais.** Il énonce des faits chiffrés, ne qualifie personne, n'affiche aucun
   classement de la honte, ne propose aucun mécanisme dirigé contre un individu.
3. **Rien ne cible jamais un joueur nommément.** Les mesures collectives portent
   sur des catégories définies par un seuil chiffré.
4. **Deux héritages mutuellement exclusifs** : tes biens (sauvés uniquement par
   le Bunker) ou ta réputation.
5. **Le monde doit pouvoir mourir.**
6. **Aucun argent réel.**
7. **Aucun asset dessiné à la main.** Toute distinction est procédurale.
8. **Aucun horaire contraint**, sauf la clôture du vote.

---

## 4. La carte et la parcelle

Une carte unique, partagée, une grille d'hexagones. Elle s'agrandit à mesure
que la population arrive : **une parcelle par joueur, attribuée à l'inscription,
définitive.** On n'en achète jamais d'autre. Il n'y a rien à conquérir.

La parcelle est ton unique espace d'expression, et c'est ce qui rend les objets
désirables : sur une carte de mille parcelles, la valeur par défaut est
**l'invisibilité**.

**La carte est l'écran principal.** Les parcelles les plus hautes, les plus
larges et les plus lumineuses sont exactement celles qui consomment le plus.
L'image dit tout, sans tableau ni jugement. C'est aussi le visuel publié chaque
jour.

---

## 5. La Réserve

Ressource unique, partagée, affichée en direct.

### Modèle continu

Stockée non comme un nombre mais comme un triplet, donc comme une fonction du
temps :

```
(valeur_ref, instant_ref, taux)

Réserve(t) = clamp( valeur_ref + taux × (t − instant_ref),  0,  capacité )
```

Le triplet n'est réécrit qu'aux **événements réels** : achat, don, arrivée ou
départ d'un joueur du décompte des actifs, effet de vote. Entre deux événements,
le client extrapole localement — la jauge coule sans aucun sondage réseau.

### Le taux

```
taux (par jour) = R(N)  −  C(N)  −  Σ drains des objets posés

R(N) = 10 × N          production : linéaire avec la population
C(N) =  5 × N^1,1      charge : croît plus vite que la population
```

| `N` | Production | Charge | Surplus |
|-----|-----------|--------|---------|
| 10 | 100 | 63 | **+37** |
| 100 | 1 000 | 794 | **+206** |
| 500 | 5 000 | 4 306 | **+694** |
| 1 000 | 10 000 | 9 977 | **+23** |
| 1 200 | 12 000 | 12 220 | **−220** |

**Le monde a une population optimale.** Au-delà d'un millier d'habitants, la
population seule suffit à le tuer, même si personne n'achète rien. La
communauté doit s'en apercevoir, puis décider : fermer les frontières, ou voter
des travaux pour élever la production ? C'est la matière politique principale
du vote quotidien, et elle tombe de la formule.

| Paramètre | Valeur |
|-----------|--------|
| Capacité | `150 × N` |
| Réserve à la naissance d'un monde | `75 × N` |

### Le compte à rebours

Quand le taux est négatif, l'instant de l'effondrement est **exactement
calculable** :

```
t_effondrement = instant_ref + (valeur_ref / −taux)
```

Affiché en permanence — *« Effondrement dans 3 j 14 h »* — et recalculé à chaque
événement. Chaque achat le fait bondir en avant, sous les yeux de tous.

Une **seule tâche planifiée** dans tout le système, reprogrammée à chaque
événement. Aucun sondage, aucune boucle périodique.

---

## 6. Le joueur

**Revenu** — `10 éclats` par jour, accumulés en continu, sans condition et sans
action. Le revenu ne coûte rien à la Réserve : exister n'est pas une faute.

**Bourse** — s'accumule sans limite ni décote en v1. *(Question ouverte, §12.)*

**Parcelle et objets** — perdus à l'effondrement, sauf Bunker.

**Deux compteurs permanents**, publics, cumulés sur tous les mondes traversés :
`rendu` (éclats versés, objets retirés) et `prélevé` (drain total causé). Ils
survivent à tout et déterminent le titre affiché : **Pilier**, **Habitant**,
**Prodigue**, **Déserteur**.

---

## 7. La boutique

Ouverte en permanence, sans horaire ni stock. On achète quand on veut.

Chaque objet a deux caractéristiques et deux seulement : une **présence** — ce
qu'il ajoute à ta visibilité sur la carte — et un **drain**, prélevé sur la
Réserve en continu tant que l'objet est posé.

| Objet | Prix | Présence | Drain / jour | Drain ÷ présence |
|-------|------|----------|--------------|------------------|
| Balise | 25 | 1 | 0,6 | 0,60 |
| Fanion | 90 | 3 | 2,5 | 0,83 |
| Tour | 300 | 8 | 9 | 1,13 |
| Phare | 800 | 20 | 28 | 1,40 |

**Le drain croît plus vite que la présence.** Se faire remarquer un peu coûte
peu au monde ; se faire remarquer beaucoup lui coûte démesurément. Rien n'est
interdit, tout est facturé au collectif.

### Le point de calibrage

À `N = 100`, le surplus est de `206`/jour, soit **environ 2 points de drain par
habitant** — un Fanion chacun, à peu de chose près.

Le monde soutient donc à peu près **un objet moyen par personne**. Si chacun
reste là, tout tient. Si une minorité construit des Phares, la carte devient
magnifique et le compte à rebours s'emballe.

### Retirer un objet

Le rendre efface son drain et restitue **la moitié de son prix**. C'est le geste
collectif du jeu — et ce n'est pas un bouton moral : c'est renoncer,
publiquement, à sa visibilité.

### Les objets eux-mêmes

Aucune illustration. Formes géométriques procédurales : hauteur, largeur, halo,
motif de remplissage, couleur, emblème généré à partir d'une graine. Quelques
primitives suffisent à des milliers de parcelles uniques et cohérentes.

---

## 8. Donner

Verser des éclats à la Réserve, à tout moment, au taux **1 éclat → 2 points**.

Volontairement favorable : un effort coordonné doit pouvoir sauver un monde en
danger. À `N = 100`, si chacun verse son revenu du jour, la Réserve gagne
`2 000`.

Donner ne procure **aucune visibilité**. Cela n'alimente que le compteur `rendu`.
C'est le prestige lent, exactement opposé au prestige éclatant de la parcelle.

---

## 9. Le vote quotidien

**Le seul élément horodaté du jeu.** Une question par jour, trois options,
majorité simple, clôture à **21:00** (`Europe/Paris`), application immédiate à
tous. Quorum minimal ; en dessous, le statu quo l'emporte.

**Contrainte de conception, non négociable** : une option de vote est toujours
**un multiplicateur sur l'un des quatre nombres, assorti d'une durée**. Jamais
un système nouveau. C'est ce qui empêche le vote de devenir un moteur de règles
tentaculaire.

Exemples de questions :

- *Travaux* — `+5 %` de production, définitif, contre `20 %` de la Réserve
  actuelle
- *Rationnement* — `−50 %` de revenu et `−30 %` de drain pendant 24 h
- *Fête* — `+100 %` de revenu et `+50 %` de drain pendant 24 h
- *Frontières* — inscriptions fermées pendant 3 jours
- *Taxe de présence* — drain doublé au-delà d'un seuil de présence, 48 h

Les options désignent toujours des **catégories chiffrées**, jamais des joueurs.

Le vote est public et nominatif comme le reste, et l'historique de vote figure
sur le profil.

---

## 10. Effondrement et renaissance

**Effondrement** — à l'instant exact où la Réserve atteint `0`. Pas de palier,
pas d'avertissement autre que le compte à rebours qui était affiché depuis le
début.

- toutes les bourses, parcelles et objets sont détruits
- les compteurs permanents et les titres sont conservés
- le monde est archivé dans la **Galerie des mondes morts** : durée de vie,
  courbe de la Réserve, **carte finale**, plus grands contributeurs, plus grands
  consommateurs, décisions votées
- un nouveau monde naît immédiatement au Jour 1, carte vierge

**Le record** — l'âge du monde le plus vieux jamais atteint, affiché en
permanence. C'est le score collectif, et c'est ce qui fait du jeu un défi plutôt
qu'une leçon de morale.

---

## 11. Le Bunker *(v2)*

**Coût** `500 éclats` — à peu près tout ce qu'on peut gagner dans la vie d'un
monde ; l'acheter suppose de n'avoir presque rien acheté d'autre.
**Drain immédiat** `2 500`, d'un coup : le compte à rebours bondit à la seconde.
**Effet** — ta parcelle et tes objets traversent l'effondrement. Au Jour 1 du
monde suivant, la carte vierge porte déjà une tache qui ne t'appartient pas.
**Contrepartie** — compteurs remis à zéro, marque **Déserteur** définitive.
**Riposte** — le vote peut surtaxer la catégorie « détenteurs de Bunker ».

Deux choses traversent les mondes, ton bien ou ton honneur. Il faut choisir.

---

## 12. Paramètres — récapitulatif

| Symbole | Valeur | Description |
|---------|--------|-------------|
| production | `10 × N` | par jour |
| charge | `5 × N^1.1` | par jour |
| capacité | `150 × N` | Réserve maximale |
| naissance | `75 × N` | Réserve initiale |
| revenu | `10 / jour` | continu |
| don | `1 → 2` | éclat vers Réserve |
| retrait d'objet | `50 %` | du prix restitué |
| maturation | 7 jours | avant revenu et comptage dans `N` |
| inactivité | 7 jours | avant sortie de `N` |
| clôture du vote | `21:00` | Europe/Paris |

---

## 13. Garde-fous

**Définition de `N`.** Seuls les joueurs actifs comptent : connectés dans les
7 derniers jours, compte âgé de plus de 7 jours. Un compte inactif ne compte ni
en production ni en charge — sans quoi créer des comptes dormants enrichirait
mécaniquement le monde. *Son drain d'objets, lui, continue de courir.*

**Résistance au multi-compte.** Risque vital. Maturation obligatoire de 7 jours
avant tout revenu ; coût en temps croissant pour les créations répétées depuis
une même origine ; audit public des schémas suspects, publié plutôt que masqué ;
entrée sur invitation avec parrain visible *(v2)*.

**Transparence sans mise au pilori.** L'identité est publique, le jugement ne
l'est pas. Aucun bouton de réaction, aucun classement des « pires », aucun
qualificatif produit par le système. Les chiffres et la carte parlent ; le
produit se tait.

**Modération.** Les pseudos sont publics : politique écrite avant le lancement,
renommage d'office possible, journal des décisions.

**Arrêt d'urgence.** Mécanisme documenté publiquement permettant de geler le
monde en cas de bug économique. Documenté = pas de soupçon d'arbitraire.

---

## 14. Direction artistique

**Référence** : Mini Metro — une esthétique de **diagramme**, pour un jeu qui
parle d'une carte, d'une jauge et de distributions. Le style et le sujet
coïncident.

Aucune image bitmap. Tout est SVG et CSS : aucun asset à produire, aucune
incohérence possible, et le générateur de parcelles partage les primitives de
l'interface.

> L'IA sert à générer le **système** — palette, primitives, code du générateur —
> pas des images. Des rendus bitmap seraient incohérents, lourds et impossibles
> à garder homogènes sur des milliers de parcelles.

**Principes** — primitives géométriques seulement (hexagone, barre, halo, trait)
· aplats, aucun dégradé, aucune ombre, aucune texture · traits fins et
constants, beaucoup de blanc · typographie géométrique, chiffres tabulaires
partout · **la retenue partout, le drame dans deux canaux : la couleur et le
mouvement** — la jauge change de teinte en s'écoulant, le compte à rebours bondit
à chaque achat, l'effondrement désature tout l'écran · rien ne bouge sans
raison, la seule animation permanente est l'écoulement de la jauge, et elle est
le sujet.

**Palette de départ**

| Rôle | Clair | Sombre |
|------|-------|--------|
| Fond | `#F5F3EE` | `#14171A` |
| Encre | `#16181B` | `#ECEAE4` |
| Réserve saine | `#2E7D62` | `#3FA37F` |
| Réserve tendue | `#D9A441` | `#E3B55C` |
| Réserve critique | `#C4452F` | `#D95C43` |
| Neutre / structure | `#4A6FA5` | `#6B8FC4` |

Les couleurs de parcelle sont générées à luminance fixe dans un espace
perceptuellement uniforme, pour que mille parcelles restent distinguables sans
qu'aucune ne domine par accident.

**Format** — portrait, une colonne. La carte en haut, la jauge et le compte à
rebours fixes, le flux en dessous.

---

## 15. Transparence et contenu

**Le flux en direct** — tout mouvement est publié immédiatement, nominativement,
avec son effet sur le compte à rebours :

```
14:02  Marc a posé un Phare        −28 / jour     Effondrement avancé de 9 h
14:09  Inès a versé 40 éclats      +80            Effondrement repoussé de 41 min
```

**Le Journal des 24 heures** — récapitulatif glissant : objets posés et retirés,
éclats versés, drain total, variation nette, plus gros contributeur, plus gros
consommateur.

**Le bulletin quotidien**, publié à `09:00` — jour du monde, niveau de la
Réserve, compte à rebours, décision votée la veille, et **la carte**, qui est le
visuel principal et raconte à elle seule l'état moral du monde. Rendu par le
même générateur SVG que l'interface, exporté en PNG : cohérence garantie, zéro
production graphique, une publication par jour pendant des mois.

Gabarits d'événement : vote décisif, achat de Bunker, et surtout
**Effondrement** — le contenu majeur, récurrent, qui raconte la mort d'un monde
avec sa carte finale.

---

## 16. Architecture

- **Réserve continue** en triplet `(valeur, instant, taux)`, réécrit uniquement
  aux événements. Aucun traitement périodique, aucun sondage.
- **Une seule tâche planifiée** : l'effondrement, à l'instant exact,
  reprogrammée à chaque événement modifiant le taux.
- **Idempotence de l'effondrement.** Clé unique par occurrence.
- **Event sourcing.** Journal immuable, état courant en projection : rejeu d'un
  monde, audit d'une contestation et toutes les courbes, gratuitement.
- **Flux temps réel** vers les clients, événements seulement.
- **Rendu du bulletin** côté serveur, SVG → PNG.
- **Simulateur d'agents** — premier livrable, avant toute interface.

---

## 17. Découpage

**v0 — le simulateur.** Agents synthétiques, mille mondes simulés, distribution
des durées de vie. Aucune interface. C'est ce qui décide des chiffres.

**v1 — le monde qui tourne.** Carte et parcelles, boutique, drain continu,
Réserve continue, compte à rebours, don, flux nominatif, Journal des 24 heures,
vote quotidien, effondrement et renaissance, compteurs permanents, bulletin.

**v2 — le drame.** Bunker, Galerie des mondes morts, invitations, catalogue
d'objets élargi.

**v3 — l'échelle.** Cercles partageant une réserve, coalitions déclarées.

---

## 18. Questions ouvertes, à trancher par le simulateur

1. **L'exposant `1,1` de la charge de population** décide de la population
   optimale, donc de tout le débat politique du jeu. C'est le paramètre le plus
   sensible.
2. **La courbe drain ÷ présence** est-elle assez punitive pour que l'ostentation
   soit un vrai choix, et assez douce pour qu'on ose acheter ?
3. **Un monde vit-il 3 à 6 semaines** avec des frayeurs régulières ?
4. **La transparence nominative fait-elle converger vers la conformité ?** Si
   plus personne n'ose acheter, le monde devient immortel et le jeu s'éteint par
   le haut. Risque symétrique de l'effondrement, à mesurer.
5. **Faut-il une décote sur l'épargne ?** Sans elle, thésauriser est peut-être
   dominant ; avec elle, le Bunker devient inatteignable.
6. **Le don à 1→2 est-il trop généreux ?**
7. **Comment se comporte le modèle à `N` très petit** (5 à 20 joueurs), qui est
   la réalité des premières semaines ?

### Agents à simuler

`ostentatoire` (achète le plus visible dès qu'il peut) · `épargnant` (vise le
Bunker) · `pilier` (verse tout, n'achète rien) · `suiveur` (achète si la jauge
est haute, se retient si elle est basse) · `opportuniste` (achète juste avant
l'effondrement prévisible) · `conformiste` (s'aligne sur la présence moyenne
visible) · `inactif` (se connecte un jour sur trois, mais son drain court)

Le `suiveur` et le `conformiste` sont les plus proches du comportement humain
réel sous transparence totale. Ce sont eux qui décideront de tout.
