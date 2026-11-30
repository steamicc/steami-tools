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
4. Le **support V1c « banc »** reprend tout ce que fait la cuvette actuelle :
   creux sous la carte, rainures de la pince SWD sur J8, de Jacdac (J5, J6) et
   de l'USB-C.

Décision de l'utilisateur (2026-11-30) : la programmation d'usine aura son
propre **support V1c « usine »**, posé sur les mêmes pions. Il aura des
butées sur le bord fraisé de J8, une plaquette pogo et un presseur, et sera
dessiné quand la plaquette aura été mesurée. Le bord de la carte le long de
J8 ne peut pas servir à la fois à la rainure de la pince et à une butée.

## Non-objectifs

- Les supports V1a, V1b, micro:bit, V2 et V1c « usine ». Ils viendront
  ensuite : cartes en main pour en vérifier les cotes, et plaquette pogo
  mesurée pour le support d'usine. Le logement du socle est dimensionné pour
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
  - x de −60 (ouvert, bord du socle) à +44 ;
  - y de −48,5 à +79 (ouvert, bord du socle). Le bas du logement est à 2,3 mm
    de la cuvette de la V1c, qui est à −46,2, pour laisser à la boussole une
    bande de 20 mm (décision de l'utilisateur, 2026-11-30). Les futurs
    supports devront tenir dans 104 × 127,5 mm ;
  - profondeur 13 mm ;
  - parois sur les côtés +X (vers le poteau) et −Y.
  - Pourquoi ouvert de ces deux côtés : la pince SWD et le Jacdac J5 sortent
    côté −X, le câble USB-C côté +Y.
- **Deux pions** Ø 4 mm, 3 mm de haut, imprimés avec le socle, près de la
  paroi −Y, à y ≈ −46,5 :
  - pion 1 vers x = +5 ;
  - pion 2 vers x = −50.
  - Ils restent hors du tunnel de batterie, qui longe y −45 à −37 de x = 10
    à 58.
  - Sur le support : trou rond Ø 4,2 et boutonnière de 4,2 de large,
    allongée selon X. Les pions dépassent dans le creux sous la carte au plus
    de 1 mm, loin du dessous de la carte.
- **Repères fixes**, sur le dessus du socle, dans la bande du bas, entre le
  logement (y = −48,5) et le bas de l'image réelle :
  - image réelle avec la cale nominale de 3 mm : ±51,4 × ±68,5 mm ;
  - `champ_xy` est plus large (±55,3 × ±72,7), car il compte la cale de 5 mm
    et une marge ;
  - boussole Ø 20 mm centrée vers (41 ; −58,8) ;
  - niveau à bulle 32 × 7 mm couché selon X, centré vers (−25 ; −58,8).
  - Ce sont des creux de 2 mm aux cotes nominales des objets, plus 0,3 mm de
    jeu. Le contrôle vérifie qu'ils sont dans l'image réelle (cale 3 mm) et
    hors du logement. Leur position et leurs cotes seront revues quand les
    objets seront mesurés.
- La poche et le tunnel de batterie restent dans le socle. Le tunnel débouche
  dans le logement, sous le support, et le support a une ouverture en face
  pour que le fil passe du creux sous la carte au tunnel.
- La semelle du poteau, ses vis, son empreinte et le champ ne changent pas.
  **Le poteau imprimé reste bon** : son empreinte de 5 mm est prise depuis le
  dessus du socle. Seules les têtes des vis du pied descendent de 2 mm, et la
  M5 × 25 reste assez longue.

### Support V1c

- Une plaque de 13 mm qui remplit le logement, avec 0,2 mm de jeu sur les
  côtés à paroi. Elle reprend :
  - la cuvette, identique à l'actuelle (rebord, creux de 11 mm, encoches pour
    les doigts). Le fond sous le creux fait 2 mm, ce qui suffit pour une
    plaque posée à plat sur le socle ;
  - les rainures de la pince J8, de Jacdac J5 et de l'USB-C, qui débouchent
    sur les côtés ouverts ;
  - la rainure de Jacdac J6, côté paroi : elle s'arrête au bord du support
    (x ≈ 43,8), à 3 mm du bout du connecteur, et le câble plat remonte par le
    dessus ;
  - le trou rond, la boutonnière, et le tunnel du fil de batterie entre le
    creux et le bord +X, en face du tunnel du socle.
- Pas de butées ni de pointes pogo sur ce support « banc » : la carte est
  placée par la cuvette, à 0,3 mm près, comme aujourd'hui.

## Contrôles et tests

Les contrôles existants (champ, pince, Jacdac, USB, Grove, batterie) restent
vrais, appliqués au socle et au support assemblés. Nouveaux contrôles :

- le support posé sur ses pions ne touche pas le socle (jeu tenu) ;
- décalé de 0,3 mm, il touche une paroi ou un pion (le calage est réel) ;
- les pions entrent dans le trou rond et la boutonnière ;
- le fil de batterie passe du creux sous la carte au tunnel ;
- les repères sont dans le champ et hors du logement ;
- aucune vis métallique à moins de 60 mm du magnétomètre (vis du pied à
  ≈ 103 mm).

Les plans cotés (PR #13) seront mis à jour pour le socle et le support, si
cette PR est fusionnée avant.

## Suites (hors de ce travail)

- Support V1c « usine » :
  - calage isostatique : deux points sur le bord fraisé de J8 (concave, pente
    de 5,8 à 9°), un point sur le bord du connecteur micro:bit, et une lame
    qui pousse vers les trois ;
  - plaquette pogo sous J8, presseur.
  - Les ressorts des pointes, souvent en acier, sont à environ 42 mm du
    magnétomètre. Il faudra calibrer après avoir retiré la carte du support
    d'usine, ou vérifier l'effet des ressorts.

- Supports V1a, V1b, micro:bit et V2, cartes en main.
- Lit à clous pour programmer et tester le WB55 : points de test de 1 mm sous
  la V1c (UART2 TP73 et TP74, UART3 TP71 et TP72, TP75 et TP76 près du SWD de
  la cible) et J9 (UART de l'interface, 3 broches au pas de 1,27 mm).

## Ce qui reste au constructeur

- Le profil exact de la lame souple et des butées, tant qu'ils satisfont les
  contrôles.
- Les noms des modules et des paramètres.
- La découpe des tâches.
