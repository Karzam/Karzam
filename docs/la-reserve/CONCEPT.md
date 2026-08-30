# La Réserve — règles du jeu

> **Version 1.0 — design gelé.**
> Toute idée nouvelle va dans `PLUS-TARD.md`, jamais ici.
> Les chiffres restent à valider par le simulateur (lot 0), la structure est
> arrêtée.

---

## 1. Le jeu en trois phrases

Une carte partagée, une parcelle par habitant. Ce que tu poses sur la tienne te
rend visible parmi des milliers d'autres — et draine une réserve commune qui
s'écoule en continu. Quand la réserve atteint zéro, le monde s'effondre et tout
le monde repart de zéro.

**Le score d'un monde est son éclat cumulé** : la somme de ce qu'il a montré,
multipliée par le temps qu'il a tenu. Un monde vide qui dure cent jours vaut
moins qu'un monde éclatant qui en a tenu quarante.

---

## 2. Le contrat structurel

Rien ne s'ajoute au jeu qui ne s'y réduise pas.

**Quatre nombres** — ta bourse · la Réserve · son taux d'écoulement · le compte
à rebours.

**Trois verbes** — acheter · donner · voter.

**Deux nombres par objet** — sa **présence** (ce qu'il ajoute à ta visibilité)
et son **drain** sur la Réserve, par jour.

---

## 3. Invariants

1. **La tentation n'est jamais étiquetée comme mauvaise.** Aucun bouton
   « trahir ». Une boutique, une carte, une jauge.
2. **Tout est public et nominatif en direct, mais le système n'éditorialise
   jamais.** Il énonce des faits chiffrés, ne qualifie personne, n'affiche aucun
   classement de la honte.
3. **Rien ne cible jamais un joueur nommément.** Les mesures collectives portent
   sur des catégories définies par un seuil chiffré.
4. **Le monde doit pouvoir mourir.**
5. **Aucun argent réel.**
6. **Aucun asset dessiné à la main.** Tout est SVG procédural.
7. **Aucun horaire contraint**, sauf la clôture du vote à `21:00`.

---

## 4. La carte et la parcelle

Une grille d'hexagones partagée, qui s'étend à mesure que les habitants
arrivent. **Une parcelle par joueur**, attribuée à l'inscription, définitive.
On n'en achète jamais d'autre, il n'y a rien à conquérir.

Sur une carte de mille parcelles, la valeur par défaut est **l'invisibilité**.
C'est ce qui rend les objets désirables : ta parcelle est une vitrine publique.

**La carte est l'accusation.** Les parcelles les plus hautes et les plus
lumineuses sont exactement celles qui coûtent le plus. L'image dit tout, sans
tableau ni jugement du système.

---

## 5. La boutique

Ouverte en permanence, sans horaire ni stock. On achète quand on veut. Les
objets se cumulent sur la parcelle.

| Objet | Prix | Présence | Drain / jour | Drain ÷ présence |
|-------|------|----------|--------------|------------------|
| Balise | 25 | 1 | 0,6 | 0,60 |
| Fanion | 90 | 3 | 2,5 | 0,83 |
| Tour | 300 | 8 | 9 | 1,13 |
| Phare | 800 | 20 | 28 | 1,40 |

**Le drain croît plus vite que la présence.** Se faire remarquer un peu coûte
peu au monde ; se faire remarquer beaucoup lui coûte démesurément.

**Retirer un objet** efface son drain et rembourse la moitié de son prix. C'est
le geste collectif du jeu — et ce n'est pas un bouton moral : c'est renoncer,
publiquement, à sa visibilité.

---

## 6. La Réserve

Ressource unique, partagée, affichée en direct. Modèle **continu** : stockée
comme un triplet `(valeur_ref, instant_ref, taux)`, donc comme une fonction du
temps.

```
Réserve(t) = clamp( valeur_ref + taux × (t − instant_ref), 0, capacité )
```

Le triplet n'est réécrit qu'aux **événements réels** — achat, retrait, don,
arrivée ou départ d'un habitant, effet de vote. Entre deux événements le client
extrapole localement : la jauge coule sans aucun sondage réseau.

```
taux (par jour) = production − charge − Σ drains

production = 10 × N          linéaire avec la population
charge     =  5 × N^1,1      croît plus vite que la population
```

| `N` | Production | Charge | Surplus |
|-----|-----------|--------|---------|
| 10 | 100 | 63 | **+37** |
| 100 | 1 000 | 794 | **+206** |
| 1 000 | 10 000 | 9 977 | **+23** |
| 1 200 | 12 000 | 12 220 | **−220** |

**Le monde a une population optimale**, autour d'un millier d'habitants, au-delà
de laquelle la seule présence des gens le tue. C'est la matière politique
principale du vote quotidien.

| Paramètre | Valeur |
|-----------|--------|
| Capacité | `150 × N` |
| Réserve à la naissance | `75 × N` |
| Revenu | `10 éclats / jour`, continu |
| Don | `1 éclat → 2 points de Réserve` |

**Le point de calibrage** : à `N = 100`, le surplus vaut `206`/jour, soit
environ **2 points de drain par habitant** — un Fanion chacun. Le monde soutient
à peu près un objet moyen par personne. Au-delà, il s'écoule.

---

## 7. Le compte à rebours

Quand le taux est négatif, l'instant de l'effondrement est exactement
calculable :

```
t_effondrement = instant_ref + valeur_ref / (−taux)
```

Affiché en permanence — *« Effondrement dans 3 j 14 h »* — et recalculé à chaque
événement. Chaque Phare allumé le fait bondir en avant, sous les yeux de tous.

Une **seule tâche planifiée** dans tout le système.

---

## 8. Donner

Verser des éclats à la Réserve, à tout moment, au taux `1 → 2`. Un effort
coordonné doit pouvoir sauver un monde en danger.

Donner n'apporte **aucune visibilité**. Cela n'alimente que le compteur
permanent `rendu`. C'est le prestige lent, opposé au prestige éclatant de la
parcelle.

---

## 9. Le vote quotidien

**Le seul élément horodaté.** Une question par jour, trois options, majorité
simple, clôture à `21:00` (`Europe/Paris`), application immédiate à tous. Quorum
minimal ; en dessous, statu quo.

**Contrainte non négociable** : une option de vote est toujours **un
multiplicateur sur l'un des quatre nombres, assorti d'une durée**. Jamais un
système nouveau.

Exemples : *Travaux* (`+5 %` de production, définitif, contre `20 %` de la
Réserve) · *Rationnement* (`−50 %` de revenu, `−30 %` de drain, 24 h) ·
*Frontières* (inscriptions fermées 3 jours) · *Taxe de faste* (drain doublé
au-delà d'un seuil de présence, 48 h).

Les options désignent toujours des catégories chiffrées, jamais des joueurs. Le
vote est public et nominatif, et figure sur le profil.

---

## 10. Effondrement et renaissance

À l'instant exact où la Réserve atteint `0`. Pas de palier, pas d'avertissement
autre que le compte à rebours affiché depuis le début.

- bourses, parcelles et objets détruits
- compteurs permanents et titres conservés
- le monde est archivé : durée, **éclat cumulé** (son score), courbes, carte
  finale, plus grands donateurs, plus grands consommateurs, votes
- un nouveau monde naît immédiatement au Jour 1

**Le score d'un monde est son éclat cumulé** — l'intégrale de la présence totale
dans le temps. C'est un simple compteur de tableau d'honneur, sans effet sur
l'économie. Il existe pour une raison précise : sans lui, la stratégie
collectivement optimale serait de n'acheter jamais rien, et le monde deviendrait
un désert éternel. Durer ne suffit pas ; il faut durer en brillant.

---

## 11. Le joueur

**Revenu** `10 éclats / jour`, continu, sans condition. Exister n'est pas une
faute.

**Bourse** — s'accumule sans limite ni décote.

**Deux compteurs permanents**, publics, cumulés sur tous les mondes traversés :
`rendu` (éclats versés, objets retirés) et `prélevé` (drain total causé). Ils
survivent à tout et déterminent le titre affiché : **Pilier**, **Habitant**,
**Prodigue**.

---

## 12. Garde-fous

**Définition de `N`.** Seuls les habitants actifs comptent : connectés dans les
7 derniers jours, compte âgé de plus de 7 jours. Un compte inactif ne compte ni
en production ni en charge — sans quoi créer des comptes dormants enrichirait le
monde. *Son drain, lui, continue de courir.*

**Résistance au multi-compte.** Risque vital. Maturation de 7 jours avant tout
revenu ; coût en temps croissant pour les créations répétées depuis une même
origine ; audit public des schémas suspects, publié plutôt que masqué.

**Transparence sans mise au pilori.** L'identité est publique, le jugement ne
l'est pas. Aucun bouton de réaction, aucun classement des « pires », aucun
qualificatif produit par le système.

**Modération.** Les pseudos sont publics : politique écrite avant le lancement,
renommage d'office possible, journal des décisions.

**Arrêt d'urgence.** Mécanisme documenté publiquement permettant de geler le
monde en cas de bug économique. Documenté = pas de soupçon d'arbitraire.

---

## 13. Direction artistique

**Référence** : Mini Metro — une esthétique de **diagramme**, pour un jeu qui
parle d'une carte, d'une jauge et de distributions.

Aucune image bitmap. Tout est SVG et CSS. Un objet est une forme, une hauteur,
une couleur, un halo.

> L'IA sert à générer le **système** — palette, primitives, code du générateur —
> pas des images.

**Principes** — primitives géométriques seulement · aplats, aucun dégradé,
aucune ombre, aucune texture · traits fins et constants, beaucoup de blanc ·
typographie géométrique, chiffres tabulaires partout · **la retenue partout, le
drame dans deux canaux : la couleur et le mouvement** — la jauge change de teinte
en s'écoulant, le compte à rebours bondit à chaque achat, l'effondrement
désature tout l'écran · rien ne bouge sans raison, la seule animation permanente
est l'écoulement de la jauge, et elle est le sujet.

| Rôle | Clair | Sombre |
|------|-------|--------|
| Fond | `#F5F3EE` | `#14171A` |
| Encre | `#16181B` | `#ECEAE4` |
| Réserve saine | `#2E7D62` | `#3FA37F` |
| Réserve tendue | `#D9A441` | `#E3B55C` |
| Réserve critique | `#C4452F` | `#D95C43` |
| Neutre / structure | `#4A6FA5` | `#6B8FC4` |

**Format** — portrait, une colonne. La carte en haut, la jauge et le compte à
rebours fixes, le flux en dessous.

---

## 14. Transparence et contenu

**Le flux en direct** — tout mouvement publié immédiatement, nominativement,
avec son effet sur le compte à rebours :

```
14:02  Marc a posé un Phare      −28 / jour   Effondrement avancé de 9 h
14:09  Inès a versé 40 éclats    +80          Effondrement repoussé de 41 min
```

**Le Journal des 24 heures** — récapitulatif glissant : objets posés et retirés,
dons, drain total, variation nette, plus gros donateur, plus gros consommateur.

**Le bulletin quotidien**, publié à `09:00` — jour du monde, la jauge, le compte
à rebours, la décision votée la veille, et **la carte**, qui est le visuel
principal. Rendu par le même générateur SVG que l'interface, exporté en PNG.

Gabarits d'événement : vote décisif, et surtout **Effondrement** — le contenu
majeur et récurrent, qui raconte la mort d'un monde avec sa carte finale et son
score.
