# MOFEA (CC-NSGA-II / F-NSGA-II) expliqué

## Correspondance voiture ↔ sac à dos

| Voiture | Sac à dos | Dans le code |
|---|---|---|
| une **pièce** de la voiture (montée ou non) | un **objet** = un bit | colonne `i` |
| une **voiture complète** | un **sac complet** (D bits) | ligne de D bits |
| **essai sur circuit** → (vitesse, consommation) | **évaluation** → vecteur objectif | `pb.evaluate_pop` |
| une **partie** de la voiture (moteur = pièces 0–99) | un **groupe** d'objets | `groups[j]` |
| une **équipe** | une **sous-population** | `subpops[j]` |
| une **variante** de la partie (un moteur seul) | un **individu** de la sous-pop (choix partiel : bits du groupe seulement) | ligne de `subpops[j]["bits"]` |
| le **prototype de test** de l'équipe | le **contexte** | `subpops[j]["context"]` |
| **monter** une variante sur le prototype | **compléter** un individu avec le contexte | `insert` |
| la **salle d'exposition** | le **global set** | `global_pop` |
| le **palmarès** | l'**archive** | `archive_pop` |

« Meilleur » au sens multi-objectif = **non dominé** : aucun autre n'est meilleur sur tous les objectifs à la fois.

---

## 1. Explication avec la métaphore (voiture)

### Avant de commencer
On découpe la voiture en **parties** : moteur = pièces 0–99, carrosserie = pièces 100–199, etc. Chaque partie est confiée à **une équipe**. *[`contiguous_groups`]*

On construit **un prototype au hasard**. C'est la base de test de toutes les équipes, et la première voiture de la **salle d'exposition**. Le **palmarès** est vide.

Chaque équipe dessine $n$ variantes de sa partie au hasard, les monte sur le prototype et les essaie sur circuit.

### Un tour de travail (répété 20 fois)

**Étape 1 : chaque équipe applique NSGA-II sur le prototype, en ne touchant qu'à sa partie** *[`run_sub_nsga2`]*

Prenons l'équipe moteur. Elle a devant elle son prototype de test : une voiture complète dont elle n'a **pas le droit** de toucher la carrosserie, les roues, etc. Elle ne peut changer que le moteur.

Elle fait tourner **NSGA-II normalement**, mais **uniquement sur les pièces du moteur** :
- ses individus sont des moteurs (pas des voitures) ;
- croisement et mutation mélangent et modifient des **moteurs** ;
- pour juger un moteur, on le **monte sur le prototype** et on fait un essai sur circuit de la voiture entière *[`insert` puis `evaluate_pop`]* ;
- la sélection garde les moteurs qui donnent les meilleures voitures (rang, puis crowding).

Au bout de `it` générations, l'équipe a une collection de bons moteurs **pour ce prototype-là**. Ses moteurs de rang 1, montés sur le prototype, sont ses meilleures voitures. Elle en choisit une comme **voiture vedette**, la plus « extrême » (plus grand crowding) *[`select_best`]*.

Toutes les équipes font ça chacune de leur côté. Chacune a amélioré **sa partie**, mais seulement par rapport à **son** prototype. Personne n'a encore construit de voiture qui combine les progrès de plusieurs équipes.

**Étape 2 : assembler de nouvelles voitures** *[`compete`]*

On passe en revue **chaque pièce** de la voiture, une par une. Pour la pièce $i$ :
- on prend une voiture de la salle d'exposition au hasard et on en fait une copie ;
- on regarde quelle équipe est responsable de la pièce $i$ ;
- on met de côté **la voiture vedette** de cette équipe ;
- on met aussi de côté **la copie, avec seulement la pièce $i$ remplacée** par celle de la vedette.

Il y a donc deux types de candidates : les vedettes des équipes, et des voitures exposées **retouchées d'une seule pièce**.

On fait un essai sur circuit de toutes les candidates. Les non dominées deviennent la **nouvelle salle d'exposition** *[`nondominated_solutions`]*. Le palmarès est mis à jour : il garde les meilleures voitures jamais vues.

**Étape 3 : donner de nouveaux prototypes aux équipes** *[`share`]*

Chaque équipe reçoit une voiture de la nouvelle salle d'exposition comme **nouveau prototype de test** (une voiture différente par équipe si possible).

Le prototype a changé, donc l'équipe **remonte tous ses moteurs** dessus et refait les essais : un moteur bon sur l'ancienne voiture peut être moins bon sur la nouvelle.

Elle remplace ensuite son **pire** moteur par **le moteur qui est sur le nouveau prototype** *[`select_worst`]* : celui-là a fait ses preuves dans une bonne voiture.

Puis on recommence l'étape 1 avec les **nouveaux** prototypes.

### À la fin
On rend le **palmarès** : toutes les voitures non dominées trouvées pendant les 20 tours *[`run_mofea` renvoie l'archive]*.

### En F (Step 7)
Certaines pièces (par exemple la boîte de vitesses) sont partagées par deux équipes. Chacune la travaille avec NSGA-II sur son propre prototype, et elles peuvent arriver à des versions différentes. À l'étape 2, pour cette pièce, on fait les deux propositions (une par équipe) ; l'essai sur circuit tranche.

---

## 2. Explication sans métaphore (sac à dos)

### Avant de commencer
On découpe les **objets** en **groupes** : groupe 0 = objets 0–99, groupe 1 = objets 100–199, etc. Chaque groupe est confié à **une sous-population**. *[`contiguous_groups`]*

On tire **un sac complet au hasard** (un bit par objet : 1 = pris, 0 = pas pris). Il sert de **contexte** à toutes les sous-pops, et c'est le premier sac du **global set**. L'**archive** est vide.

Chaque sous-pop tire $n$ individus au hasard. Un individu est un **choix partiel** : un bit pour chaque objet **de son groupe** seulement. On complète chaque individu avec le contexte, puis on l'évalue.

### Une itération (répétée 20 fois)

**Étape 1 (OPTIMISE) : chaque sous-pop applique NSGA-II sur le contexte, en ne modifiant que les objets de son groupe** *[`run_sub_nsga2`]*

Prenons la sous-pop 0. Elle a son contexte, un sac complet. Elle n'a **pas le droit** de changer les objets 100–999 : pour eux, on garde ce que dit le contexte. Elle ne décide que pour les objets 0–99.

Elle fait tourner **NSGA-II normalement**, mais **uniquement sur les bits de ses objets** :
- ses individus sont des choix partiels de 100 bits, pas des sacs complets ;
- croisement et mutation agissent sur ces 100 bits ;
- pour évaluer un individu, on **remplace** les bits des objets 0–99 du contexte par ceux de l'individu, ce qui donne un sac complet, puis on calcule ses objectifs (décodeur, valeurs, poids…) *[`insert` puis `evaluate_pop`]* ;
- la sélection garde les individus qui donnent les meilleurs sacs (rang, puis crowding).

Au bout de `it` générations, la sous-pop a de bons choix pour les objets 0–99, **étant donné ce contexte**. Ses individus de rang 1, complétés par le contexte, sont ses meilleurs sacs. Elle en choisit un comme **meilleur sac** (plus grand crowding) *[`select_best`]*.

Toutes les sous-pops font ça chacune de leur côté. Chacune a amélioré les bits de **son groupe**, mais seulement par rapport à **son** contexte. Aucun sac ne combine encore les progrès de plusieurs sous-pops.

**Étape 2 (COMPETE) : construire de nouveaux sacs complets** *[`compete`]*

On passe en revue **chaque objet**, un par un. Pour l'objet $i$ :
- on prend un sac du global set au hasard et on en fait une copie ;
- on regarde quelle sous-pop est responsable de l'objet $i$ ;
- on garde comme candidat **le meilleur sac** de cette sous-pop ;
- on garde aussi comme candidat **la copie, avec seulement le bit $i$ remplacé** par celui de ce meilleur sac.

Il y a donc deux types de candidats : les meilleurs sacs des sous-pops, et des sacs du global set **modifiés sur un seul objet**.

On évalue tous les candidats. Les non dominés forment le **nouveau global set** *[`nondominated_solutions`]*. L'archive est mise à jour : elle garde tous les sacs non dominés trouvés depuis le début.

**Étape 3 (SHARE) : donner de nouveaux contextes aux sous-pops** *[`share`]*

Chaque sous-pop reçoit un sac du nouveau global set comme **nouveau contexte** (un sac différent par sous-pop si possible).

Le contexte a changé, donc la sous-pop **recomplète tous ses individus** avec le nouveau contexte et les **réévalue** : ses bits n'ont pas bougé, mais les sacs complets si. Un choix bon avec l'ancien contexte peut l'être moins maintenant (par exemple si les autres objets prennent plus de capacité).

Elle remplace ensuite son **pire** individu par **les bits du nouveau contexte sur son groupe** *[`select_worst`]* : ce choix partiel fait déjà partie d'un bon sac.

Puis on recommence l'étape 1 avec les **nouveaux** contextes.

### À la fin
On renvoie l'**archive** : tous les sacs non dominés trouvés pendant les 20 itérations *[`run_mofea`]*.

### En F (Step 7)
Les groupes se chevauchent : par exemple groupe 0 = objets 0–99, groupe 1 = objets 80–179. Les objets 80–99 sont dans **deux** groupes : deux sous-pops décident pour eux, chacune avec son propre contexte, et peuvent proposer des bits différents. À l'étape 2, pour ces objets, on fait les deux propositions (une par sous-pop) ; la non-dominance tranche.

---

## 3. Pseudo-code avec la métaphore (voiture)

```
# ---------- AVANT DE COMMENCER ----------
découper les pièces de la voiture en parties                  # contiguous_groups
    (moteur = pièces 0–99, carrosserie = pièces 100–199, …)
une équipe par partie

# ---------- INITIALISATION ----------
construire UN prototype au hasard (toutes les pièces)          # X = rng.integers(0, 2, D)
salle d'exposition ← {ce prototype}
palmarès ← vide
pour chaque équipe :
    dessiner n variantes de sa partie au hasard                # n individus de len(group) bits
    son prototype de test ← le prototype
    monter chaque variante sur le prototype, essai sur circuit # insert + evaluate_pop

répéter 20 fois :

    # ---------- 1. OPTIMISE : chaque équipe améliore sa partie ----------
    pour chaque équipe :                                       # run_sub_nsga2
        pendant `it` générations :
            choisir de bonnes variantes (tournoi)
            les croiser et les modifier un peu → nouvelles variantes
            monter chaque nouvelle variante sur le prototype de test, essai sur circuit
            garder les n meilleures variantes (anciennes + nouvelles)
        ses voitures de rang 1 = ses meilleures variantes montées sur son prototype
        sa voiture vedette ← la plus « extrême » d'entre elles # select_best

    # ---------- 2. COMPETE : assembler de nouvelles voitures ----------
    candidates ← vide                                          # compete
    pour chaque pièce i de la voiture :
        prendre une voiture au hasard dans la salle d'exposition (une copie)
        pour chaque équipe responsable de la pièce i :         # CC : une seule ; F : une ou deux
            ajouter sa voiture vedette aux candidates
            remplacer la pièce i de la copie par celle de la voiture vedette
            ajouter la copie aux candidates
    essai sur circuit de toutes les candidates
    salle d'exposition ← les candidates non dominées           # nondominated_solutions
    palmarès ← les non dominées de (palmarès ∪ salle d'exposition)

    # ---------- 3. SHARE : envoyer les nouveaux prototypes aux équipes ----------
    pour chaque équipe :                                       # share
        son prototype de test ← une voiture de la salle d'exposition
            (chaque équipe en reçoit une différente si possible)
        remonter toutes ses variantes sur le nouveau prototype, nouvel essai sur circuit
        remplacer sa pire variante par la partie montée sur le nouveau prototype   # select_worst

rendre le palmarès                                             # run_mofea renvoie l'archive
```

---

## 4. Pseudo-code sans métaphore (sac à dos)

```
# ---------- AVANT DE COMMENCER ----------
découper les D objets en groupes                               # contiguous_groups
    (groupe 0 = objets 0–99, groupe 1 = objets 100–199, …)
une sous-population par groupe

# ---------- INITIALISATION ----------
X ← un sac complet au hasard (D bits)                          # rng.integers(0, 2, D)
global set ← {X}
archive ← vide
pour chaque sous-pop j :
    n individus au hasard (len(groupe j) bits chacun)
    contexte de j ← X
    compléter chaque individu avec X, évaluer                  # insert + evaluate_pop

répéter 20 fois :

    # ---------- 1. OPTIMISE ----------
    pour chaque sous-pop j :                                   # run_sub_nsga2
        pendant `it` générations (NSGA-II sur les bits du groupe j) :
            sélection des parents (tournoi : rang, puis crowding)
            croisement + mutation → enfants (len(groupe j) bits)
            compléter chaque enfant avec le contexte de j, évaluer
            parents + enfants → rangs, crowding → garder les n meilleurs
        N''_j ← ses individus de rang 1, complétés avec son contexte (sacs complets)
        meilleur_j ← le sac de N''_j au plus grand crowding    # select_best

    # ---------- 2. COMPETE ----------
    candidats ← vide                                           # compete
    pour chaque objet i = 0 … D-1 :
        Y ← copie d'un sac du global set tiré au hasard
        pour chaque sous-pop j dont le groupe contient i :     # CC : une seule ; F : une ou deux
            ajouter meilleur_j aux candidats
            Y[i] ← meilleur_j[i]
            ajouter une copie de Y aux candidats
    évaluer les candidats
    global set ← les candidats non dominés (distincts)         # nondominated_solutions
    archive ← non dominés de (archive ∪ global set)

    # ---------- 3. SHARE ----------
    pour chaque sous-pop j :                                   # share
        contexte de j ← un sac du global set (sans remise si possible)
        recompléter ses individus avec le nouveau contexte, réévaluer
        son pire individu ← les bits du nouveau contexte sur le groupe j   # select_worst

renvoyer l'archive                                             # run_mofea
```
