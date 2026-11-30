# Potence photo : support de carte interchangeable

## Pourquoi

La potence devient un **banc de test**. Aujourd'hui, elle sert à vérifier les
briques logicielles par un contrôle visuel à la caméra : écran, LED, et
capteurs comparés à des repères posés dans le champ (boussole, niveau à
bulle, référence BLE Xiaomi). À terme, elle servira à la **calibration**, à
la **programmation d'usine** et au **test de fonctionnement** des cartes.

On veut y poser plusieurs cartes pour les comparer : V1a, V1b, V1c, la
future V2, et des micro:bit. Aujourd'hui, la cuvette de la V1c est creusée
dans le socle : changer de carte voudrait dire réimprimer le socle et
démonter le poteau.

## Objectifs

1. Un **socle commun** avec un logement où l'on pose un **support propre à
   chaque type de carte**. Le changement se fait sans outil, et le support
   revient toujours au même endroit, au dixième de millimètre.
2. Le **dessus du circuit** reste à la même hauteur et la carte centrée sous
   l'objectif, comme aujourd'hui (`objectif_carte`, z = 0). Pour un type de
   carte donné, la carte apparaît au même endroit de l'image, à la même
   échelle.
3. Les **repères du champ** (boussole, niveau) sont fixés au socle, communs
   à toutes les cartes.
4. Le **support V1c** reprend tout ce que fait la cuvette actuelle : creux
   sous la carte, rainures de la pince SWD sur J8, de Jacdac (J5, J6) et de
   l'USB-C.
5. **Préparation de la programmation d'usine** sur le support V1c :
   - la carte est calée précisément contre des butées ;
   - il y a un logement pour une plaquette de pointes pogo sous J8 ;
   - la place d'un presseur sur le dessus de la carte est réservée.

## Non-objectifs

- Les supports V1a, V1b, micro:bit et V2. Ils viendront ensuite, cartes en
  main pour en vérifier les cotes. Le logement du socle est dimensionné pour
  eux.
- Le câblage et le logiciel de programmation d'usine.
- Le lit à clous sur les points de test du dessous de la carte (voir
  « Suites »).

## Anti-objectifs

- **Aucun aimant, et aucune pièce en acier près de la carte.** Le banc sert à
  calibrer et à vérifier le magnétomètre, comparé à une boussole posée dans
  le champ. Un aimant néodyme ou de l'acier à quelques centimètres fausse les
  deux. Les vis M5 du pied restent au pied du poteau, à plus de 60 mm.
- Un support qui se pose « à peu près » : l'analyse d'image et les pointes
  pogo (pas de 1,27 mm) demandent une position répétable.

## Approches envisagées (décision de l'utilisateur, 2026-11-30)

- **Support plein champ** : une plaque de la taille du champ, qui sert de fond
  aux photos. Écartée : les repères fixes n'auraient plus de place dans le
  champ.
- **Logement fermé** de tous les côtés, support calé par ses bords. Écartée :
  les sorties (USB-C, pince SWD, Jacdac) changent de place d'une carte à
  l'autre, et il faudrait de larges ouvertures communes, qui affaiblissent le
  calage.
- **Retenue : logement ouvert sur deux côtés, support placé par deux pions.**
  - Le pion 1 entre dans un trou rond et fixe la position.
  - Le pion 2 entre dans une boutonnière (trou oblong) orientée vers le
    pion 1. Il bloque la rotation et absorbe le retrait du plastique.
  - Le support tient par son poids, sans aimant (anti-objectif).

## Conception

### Socle commun

- Socle de **16 mm** d'épaisseur au lieu de 14, pour garder 3 mm de fond sous
  un support de 13 mm. Le dessus du socle reste à z = 0.
- **Logement** dans le repère de la potence :
  - x de −60 (ouvert, bord du socle) à +44, y de −52 à +79 (ouvert, bord du
    socle) ;
  - profondeur 13 mm ;
  - parois sur les côtés +X (vers le poteau) et −Y.
  - Pourquoi ouvert de ces deux côtés : la pince SWD et le Jacdac J5 sortent
    côté −X, le câble USB-C côté +Y.
- **Deux pions** Ø 4 mm, 4 mm de haut, imprimés avec le socle, près de la
  paroi −Y : pion 1 vers (30 ; −44), pion 2 vers (−45 ; −44). Sur le
  support : trou rond Ø 4,2 et boutonnière de 4,2 de large, allongée selon X.
- **Repères fixes**, sur le dessus du socle, dans le champ, hors du logement :
  - niveau à bulle 32 × 7 mm sur la bande entre le logement (x = 44) et le
    bord du champ (x ≈ 55), côté +Y ;
  - boussole Ø 20 mm dans le coin (+X ; −Y) du champ.
  - Ce sont des logements en creux aux cotes nominales des objets, plus du
    jeu. Leur position et leurs cotes seront revues quand les objets seront
    mesurés.
- La poche et le tunnel de batterie restent dans le socle. Le tunnel débouche
  dans le logement, sous le support, et le support a une ouverture en face
  pour que le fil passe du creux sous la carte au tunnel.
- La semelle du poteau, ses vis, son empreinte et le champ ne changent pas.
  Le poteau s'allonge de 2 mm vers le bas, puisque le socle s'épaissit sous la
  semelle, et doit être réimprimé.

### Support V1c

- Une plaque de 13 mm qui remplit le logement, avec 0,2 mm de jeu sur les
  côtés à paroi. Elle reprend :
  - la cuvette (rebord, creux de 11 mm, encoches pour les doigts) ;
  - les rainures de la pince J8, de Jacdac J5 et J6, et de l'USB-C, qui
    débouchent sur les côtés ouverts ;
  - le trou rond, la boutonnière et l'ouverture du fil de batterie.
- **Butées de précision**, à la place du jeu de 0,3 mm de la cuvette à ces
  endroits :
  - une butée droite contre le tronçon de bord fraisé qui longe J8. Elle
    s'arrête avant les deux zones grignotées (restes des attaches de la
    vignette), dont les dents dépassent de quelques dixièmes et varient d'une
    carte à l'autre ;
  - deux appuis contre le bord du connecteur micro:bit, entre ses encoches.
- **Mise en butée** : une lame souple imprimée dans le support pousse la
  carte contre les butées. Elle appuie sur le bord opposé à J8 et vers le bout
  arrondi, en direction des deux butées. Elle s'efface quand on pose la carte.
- **Logement de la plaquette pogo** sous J8. On utilise la plaquette « 1.27 »
  d'une pince démontée, pointes vers le haut. Les pointes touchent par
  dessous les anneaux des trous de J8 :
  - broches 1, 3, 5, 7 et 9 seules câblées : GND, VREF, SWDIO, NRST, SWCLK ;
  - port SWD de la puce d'interface DAPLink ;
  - rangée au pas de 1,27 mm, centrée vers (−21,94 ; −34,40) dans le repère
    du Gerber, orientée à 84°, à environ 1 mm du bord fraisé.
  - **Les cotes de la plaquette seront mesurées par l'utilisateur.** Le
    logement est dessiné quand elles arrivent.
  - La nappe vers la ST-Link sort par le côté ouvert −X.
- **Presseur** : la place est réservée au-dessus du bord de la carte, près de
  J8, côté −X. Il doit retenir la carte contre la poussée des pointes (2 à
  5 N au total, pour 0,3 N de poids). Il sera dessiné quand la plaquette sera
  mesurée. Il ne doit pas masquer l'écran ni les LED dans l'image.

## Contrôles et tests

Les contrôles existants (champ, pince, Jacdac, USB, Grove, batterie) restent
vrais, appliqués au socle et au support assemblés. Nouveaux contrôles :

- le support posé sur ses pions ne touche pas le socle (jeu tenu) ;
- décalé de 0,3 mm, il touche une paroi ou un pion (le calage est réel) ;
- les pions entrent dans le trou rond et la boutonnière ;
- la carte contre ses butées ne touche ni la lame ni la cuvette ;
- le fil de batterie passe du creux sous la carte au tunnel ;
- les repères sont dans le champ et hors du logement ;
- aucune pièce métallique n'est modélisée à moins de 60 mm du magnétomètre.
  C'est vérifié sur les vis existantes.

Les plans cotés (PR #13) seront mis à jour pour le socle et le support, si
cette PR est fusionnée avant.

## Suites (hors de ce travail)

- Supports V1a, V1b, micro:bit et V2, cartes en main.
- Lit à clous pour programmer et tester le WB55 : points de test de 1 mm sous
  la V1c (UART2 TP73 et TP74, UART3 TP71 et TP72, TP75 et TP76 près du SWD de
  la cible) et J9 (UART de l'interface, 3 broches au pas de 1,27 mm).

## Ce qui reste au constructeur

- Le profil exact de la lame souple et des butées, tant qu'ils satisfont les
  contrôles.
- Les noms des modules et des paramètres.
- La découpe des tâches.
