# La Réserve — règles du jeu

> **Version 1.0 — design gelé.**
> Ce document décrit le jeu tel qu'il sera construit. Il ne s'enrichit plus.
> Toute idée nouvelle va dans `PLUS-TARD.md`, jamais ici.
> Les chiffres restent à valider par le simulateur (lot 0), mais la structure
> est arrêtée.

---

## 1. Le jeu en trois phrases

Une ville partagée, une parcelle par habitant. Ce que tu bâtis sur la tienne te
distingue et embellit la ville — mais l'entretient sur une réserve commune qui
s'écoule en continu. Quand la réserve atteint zéro, la ville s'effondre et tout
le monde repart de zéro.

**Le score de la ville est sa beauté cumulée dans le temps.** Une ville grise
qui dure cent jours vaut moins qu'une ville splendide qui en a duré quarante.

---

## 2. Le contrat structurel

Destiné à empêcher toute dérive. Rien ne s'ajoute au jeu qui ne s'y réduise pas.

**Deux stats, jamais trois** — la **Réserve** et la **Renommée**.

**Trois verbes, jamais quatre** — bâtir · donner · voter.

**Deux nombres par bâtiment, jamais trois** — son **éclat** (ce qu'il ajoute à
la Renommée) et son **effet** sur la Réserve, par jour.

**Les individus bâtissent, le collectif légifère.** Le vote ne choisit jamais
un bâtiment ; il fixe les règles qui contraignent tout le monde.

---

## 3. Invariants

1. **La tentation n'est jamais étiquetée comme mauvaise.** Aucun bouton
   « trahir ». Un catalogue, une ville, deux jauges.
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

## 4. La ville et la parcelle

Une grille partagée. **Une parcelle par joueur**, attribuée à l'inscription,
définitive. On n'en achète jamais d'autre, il n'y a rien à conquérir.

La ville s'étend à mesure que des habitants arrivent. Elle est l'écran
principal, et elle raconte tout d'un coup d'œil : les bâtiments les plus hauts
et les plus lumineux sont exactement ceux qui coûtent le plus à la Réserve.
**La ville est l'accusation** — aucun tableau, aucun jugement du système n'est
nécessaire.

---

## 5. Bâtir

Chaque joueur démarre avec une **Cabane** gratuite. À tout moment, sans horaire
ni stock, il peut la remplacer par un autre bâtiment. L'ancien est démoli et
rembourse la moitié de son prix.

| Bâtiment | Prix | Éclat | Réserve / jour |
|----------|------|-------|----------------|
| Cabane | — | 0 | 0 |
| Atelier | 25 | 0 | **+3** |
| Maison | 60 | 2 | −1,4 |
| Jardin | 140 | 6 | −4,5 |
| Tour | 320 | 16 | −13,6 |
| Palais | 800 | 45 | −43 |

Le coût pour la Réserve **croît plus vite que l'éclat**. Se faire remarquer un
peu coûte peu à la ville ; se faire remarquer beaucoup lui coûte démesurément.

L'**Atelier** est le seul bâtiment qui alimente la Réserve. Il n'apporte aucune
beauté : une ville d'Ateliers survit indéfiniment et ne vaut rien.

---

## 6. Les deux stats

### La Renommée

```
Renommée = Σ éclat de tous les bâtiments
```

Elle a deux effets, et deux seulement :

- elle **augmente la production** de la Réserve par habitant
- elle **attire de nouveaux habitants**

### La Réserve

Ressource unique, partagée, affichée en direct. Modèle **continu** : stockée
comme un triplet `(valeur_ref, instant_ref, taux)`, donc comme une fonction du
temps.

```
Réserve(t) = clamp( valeur_ref + taux × (t − instant_ref), 0, capacité )
```

Le triplet n'est réécrit qu'aux **événements réels** — construction, démolition,
don, arrivée ou départ d'un habitant, effet de vote. Entre deux événements le
client extrapole localement : la jauge coule sans aucun sondage réseau.

```
taux (par jour) = production − charge − entretien

production = N × ( 8 + 2 × √(Renommée / N) )
charge     = 5 × N^1,1
entretien  = − Σ effets Réserve des bâtiments
```

| Paramètre | Valeur |
|-----------|--------|
| Capacité | `150 × N` |
| Réserve à la naissance | `75 × N` |
| Revenu | `10 éclats / jour`, continu |
| Don | `1 éclat → 2 points de Réserve` |

### L'équilibre, à `N = 100`

| Si toute la ville bâtit… | Solde / habitant / jour |
|---|---|
| Atelier | **+3,1** — la ville est éternelle et sans valeur |
| Maison | **+1,5** — tient confortablement |
| Jardin | **+0,5** — tient de justesse, et brille |
| Tour | **−5,5** — meurt |
| Palais | **−29,5** — meurt vite |

Le point d'équilibre est autour de la Maison et du Jardin : un ornement modeste,
généralisé. Tout le jeu consiste à trouver et tenir ce mélange, alors que chacun
voudrait, individuellement, sa Tour.

### La population

La charge croît plus vite que la population. **La ville a une taille optimale**,
autour d'un millier d'habitants, au-delà de laquelle la seule présence des gens
la tue. La communauté doit s'en apercevoir et décider : fermer les frontières,
ou voter des travaux ? C'est la matière politique principale du vote.

---

## 7. Le compte à rebours

Quand le taux est négatif, l'instant de l'effondrement est exactement
calculable :

```
t_effondrement = instant_ref + valeur_ref / (−taux)
```

Affiché en permanence — *« Effondrement dans 3 j 14 h »* — et recalculé à chaque
événement. Chaque Palais bâti le fait bondir en avant, sous les yeux de tous.

Une **seule tâche planifiée** dans tout le système.

---

## 8. Donner

Verser des éclats à la Réserve, à tout moment, au taux `1 → 2`. Un effort
coordonné doit pouvoir sauver une ville en danger.

Donner n'apporte **aucune visibilité**. Cela n'alimente que le compteur
permanent `rendu`. C'est le prestige lent, opposé au prestige éclatant du
bâtiment.

---

## 9. Le vote quotidien

**Le seul élément horodaté.** Une question par jour, trois options, majorité
simple, clôture à `21:00` (`Europe/Paris`), application immédiate à tous. Quorum
minimal ; en dessous, statu quo.

**Contrainte non négociable** : une option de vote est toujours **un
multiplicateur sur l'un des nombres existants, assorti d'une durée**. Jamais un
système nouveau.

Exemples : *Travaux* (`+5 %` de production, définitif, contre `20 %` de la
Réserve) · *Rationnement* (`−50 %` de revenu, `−30 %` d'entretien, 24 h) ·
*Frontières* (inscriptions fermées 3 jours) · *Taxe de faste* (entretien doublé
au-delà d'un seuil d'éclat, 48 h).

Les options désignent toujours des catégories chiffrées, jamais des joueurs. Le
vote est public et nominatif, et figure sur le profil.

---

## 10. Effondrement et renaissance

À l'instant exact où la Réserve atteint `0`. Pas de palier, pas d'avertissement
autre que le compte à rebours affiché depuis le début.

- bourses, parcelles et bâtiments détruits
- compteurs permanents et titres conservés
- la ville est archivée : durée, **éclat cumulé** (son score), courbes, plan
  final, plus grands donateurs, plus grands consommateurs, décisions votées
- une nouvelle ville naît immédiatement au Jour 1

**Le score d'une ville est son éclat cumulé** — l'intégrale de sa Renommée dans
le temps. C'est ce qui est affiché en permanence, et ce que chaque nouvelle
ville cherche à battre. Durer ne suffit pas ; il faut durer en étant belle.

---

## 11. Le joueur

**Revenu** `10 éclats / jour`, continu, sans condition. Exister n'est pas une
faute.

**Bourse** — s'accumule sans limite ni décote.

**Deux compteurs permanents**, publics, cumulés sur toutes les villes
traversées : `rendu` (éclats versés, bâtiments démolis) et `prélevé` (entretien
total causé). Ils survivent à tout et déterminent le titre affiché : **Pilier**,
**Habitant**, **Prodigue**.

---

## 12. Garde-fous

**Définition de `N`.** Seuls les habitants actifs comptent : connectés dans les
7 derniers jours, compte âgé de plus de 7 jours. Un compte inactif ne compte ni
en production ni en charge — sans quoi créer des comptes dormants enrichirait la
ville. *Son entretien, lui, continue de courir.*

**Résistance au multi-compte.** Risque vital. Maturation de 7 jours avant tout
revenu ; coût en temps croissant pour les créations répétées depuis une même
origine ; audit public des schémas suspects, publié plutôt que masqué.

**Transparence sans mise au pilori.** L'identité est publique, le jugement ne
l'est pas. Aucun bouton de réaction, aucun classement des « pires », aucun
qualificatif produit par le système.

**Modération.** Les pseudos sont publics : politique écrite avant le lancement,
renommage d'office possible, journal des décisions.

**Arrêt d'urgence.** Mécanisme documenté publiquement permettant de geler la
ville en cas de bug économique. Documenté = pas de soupçon d'arbitraire.

---

## 13. Direction artistique

**Référence** : Mini Metro — une esthétique de **diagramme**, pour un jeu qui
parle d'un plan, de jauges et de distributions.

Aucune image bitmap. Tout est SVG et CSS. Un bâtiment est une forme, une
hauteur, une couleur, un halo — six primitives suffisent à une ville entière.

> L'IA sert à générer le **système** — palette, primitives, code du générateur —
> pas des images. Des rendus bitmap seraient incohérents, lourds et impossibles
> à garder homogènes sur des milliers de parcelles.

**Principes** — primitives géométriques seulement · aplats, aucun dégradé,
aucune ombre, aucune texture · traits fins et constants, beaucoup de blanc ·
typographie géométrique, chiffres tabulaires partout · **la retenue partout, le
drame dans deux canaux : la couleur et le mouvement** — la jauge change de teinte
en s'écoulant, le compte à rebours bondit à chaque construction, l'effondrement
désature tout l'écran · rien ne bouge sans raison.

| Rôle | Clair | Sombre |
|------|-------|--------|
| Fond | `#F5F3EE` | `#14171A` |
| Encre | `#16181B` | `#ECEAE4` |
| Réserve saine | `#2E7D62` | `#3FA37F` |
| Réserve tendue | `#D9A441` | `#E3B55C` |
| Réserve critique | `#C4452F` | `#D95C43` |
| Renommée | `#4A6FA5` | `#6B8FC4` |

**Format** — portrait, une colonne. Le plan en haut, les deux jauges et le
compte à rebours fixes, le flux en dessous.

---

## 14. Transparence et contenu

**Le flux en direct** — tout mouvement publié immédiatement, nominativement,
avec son effet sur le compte à rebours :

```
14:02  Marc a bâti un Palais     −43 / jour   Effondrement avancé de 9 h
14:09  Inès a versé 40 éclats    +80          Effondrement repoussé de 41 min
```

**Le Journal des 24 heures** — récapitulatif glissant : constructions,
démolitions, dons, variation nette des deux stats, plus gros donateur, plus gros
consommateur.

**Le bulletin quotidien**, publié à `09:00` — jour de la ville, les deux jauges,
le compte à rebours, la décision votée la veille, et **le plan de la ville**,
qui est le visuel principal. Rendu par le même générateur SVG que l'interface,
exporté en PNG.

Gabarits d'événement : vote décisif, et surtout **Effondrement** — le contenu
majeur et récurrent, qui raconte la mort d'une ville avec son plan final et son
score.
