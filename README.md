# AmbuLink — Extraction OCR des fiches d'identification

Prototype réalisé dans le cadre du test pratique **AmbuLink — ING-02 : « Onboarding intelligent par OCR »**.

Le projet a pour objectif d'extraire automatiquement des informations à partir de fiches fictives d'identification d'entreprise, en français et en arabe, puis de les produire sous forme de données JSON structurées.

> **Important :** toutes les données utilisées dans ce projet sont fictives et ont été créées uniquement pour le test pratique.

---

## 1. Objectif du projet

Le système doit prendre en entrée une fiche d'entreprise sous forme d'image et extraire automatiquement les trois informations suivantes :

- **Nom de l'entreprise**
- **Matricule fiscal**
- **Adresse**

Deux fiches sont utilisées pour tester le prototype :

- une fiche en **français** ;
- une fiche en **arabe**.

Le résultat est ensuite :

1. reconnu par OCR ;
2. nettoyé et structuré ;
3. exporté en JSON ;
4. comparé à une valeur de référence ;
5. évalué champ par champ.

---

## 2. Pipeline

Le fonctionnement général du prototype est le suivant :

```text
                Image de la fiche
                        │
                        ▼
                Prétraitement
                        │
                        ▼
                OCR principal
                 ┌──────┴──────┐
                 │             │
              Français       Arabe
                 │             │
                 │       ┌─────┴─────┐
                 │       │           │
                 │    Nom/Adresse   Matricule
                 │       │           │
                 │       │       OCR Latin
                 │       │           │
                 └───────┴───────┬───┘
                                 │
                                 ▼
                        Extraction des champs
                                 │
                                 ▼
                           Validation
                                 │
                                 ▼
                              JSON
                                 │
                                 ▼
                           Évaluation
```

L'idée principale est de ne pas utiliser exactement le même traitement pour tous les textes.

Le texte arabe et le matricule fiscal ont des caractéristiques différentes. Le pipeline utilise donc une reconnaissance adaptée à chaque type de contenu.

---

## 3. Technologies utilisées

| Technologie | Utilisation |
|---|---|
| **Python** | Implémentation du pipeline |
| **PaddleOCR** | Reconnaissance OCR |
| **OpenCV** | Prétraitement, recadrage et agrandissement |
| **RapidFuzz** | Mesure de similarité lors de l'évaluation |
| **JSON** | Format des résultats |

### Pourquoi Python ?

Python permet de construire rapidement un prototype OCR lisible et facilement testable, tout en disposant de bibliothèques adaptées au traitement d'image et à la reconnaissance de texte.

### Pourquoi PaddleOCR ?

PaddleOCR fournit des modèles OCR prêts à l'emploi et permet de traiter plusieurs langues, notamment le français et l'arabe.

### Pourquoi OpenCV ?

OpenCV est utilisé pour les traitements ciblés de l'image :

- recadrage d'une zone ;
- agrandissement d'une petite région ;
- conversion en niveaux de gris ;
- sauvegarde des images intermédiaires lorsque nécessaire.

### Pourquoi RapidFuzz ?

La comparaison exacte est importante pour mesurer la réussite réelle de l'extraction.

RapidFuzz est utilisé en complément pour mesurer la similarité d'un résultat partiel avec la valeur attendue.

Cette similarité reste un **indicateur de diagnostic** et ne transforme pas automatiquement un résultat incomplet en résultat correct.

---

## 4. OCR multilingue

### Fiche française

La fiche française utilise la configuration française de PaddleOCR.

Les trois champs sont extraits à partir de la reconnaissance du document :

```text
Nom de l'entreprise
Matricule fiscal
Adresse
```

### Fiche arabe

La fiche arabe utilise le modèle de reconnaissance :

```text
arabic_PP-OCRv5_mobile_rec
```

pour les informations textuelles arabes, notamment :

- le nom de l'entreprise ;
- l'adresse.

---

## 5. Pourquoi utiliser deux OCR pour la fiche arabe ?

Le matricule fiscal est différent du reste du contenu de la fiche.

Il contient principalement :

- des chiffres ;
- des lettres latines.

Exemple :

```text
2684517XYZ000
```

Un OCR spécialisé dans le texte arabe n'est donc pas forcément le meilleur choix pour cette zone.

Le pipeline utilise ainsi deux lectures :

```text
                 Fiche arabe
                      │
                      ▼
                OCR arabe
              /            \
             /              \
            ▼                ▼
     Nom / Adresse      Zone matricule
                              │
                              ▼
                         OCR Latin
                              │
                              ▼
                    Matricule fiscal
```

Pour le matricule fiscal, le modèle utilisé est :

```text
en_PP-OCRv5_mobile_rec
```

La zone du matricule est recadrée avant cette deuxième lecture afin de limiter les éléments parasites présents dans le reste du document.

---

## 6. Prétraitement

Le prétraitement est volontairement ciblé.

L'objectif n'est pas de transformer systématiquement toute l'image, mais d'utiliser un traitement uniquement lorsqu'il améliore réellement la reconnaissance.

### Matricule fiscal

Plusieurs variantes ont été testées :

- image originale ;
- niveaux de gris ;
- agrandissement ;
- seuillage Otsu ;
- seuillage adaptatif.

Le passage en **niveaux de gris** a donné le résultat le plus propre parmi les variantes testées.

Les traitements Otsu et adaptatif ont introduit des caractères parasites.

Par exemple, une variante pouvait produire :

```text
2684517XYZ00Q
```

au lieu de :

```text
2684517XYZ00
```

Ces variantes n'ont donc pas été retenues dans le pipeline final.

---

## 7. Extraction des champs

Après l'OCR, le texte reconnu est nettoyé puis analysé.

### Nom de l'entreprise

Le système recherche les labels correspondant au nom de l'entreprise, puis récupère la valeur associée.

Exemple français :

```text
Nom de l'entreprise :
NOVA SERVICES TUNISIE SARL
```

Exemple arabe :

```text
اسم الشركة شركة الأفق الرقمي
```

---

### Matricule fiscal

Le matricule fiscal est recherché avec une expression régulière adaptée au format alphanumérique attendu.

Le système ne complète pas artificiellement un matricule incomplet.

Si l'OCR retourne :

```text
2684517XYZ00
```

la sortie reste :

```text
2684517XYZ00
```

même si la valeur de référence est :

```text
2684517XYZ000
```

Cela permet de conserver une représentation honnête de ce que l'OCR a réellement reconnu.

---

### Adresse

L'adresse est reconstruite à partir des lignes reconnues par l'OCR.

Pour la fiche arabe, la lecture complète du document ne reconnaissait pas toujours le numéro :

```text
12
```

Une seconde lecture ciblée de la ligne d'adresse, avec agrandissement de la zone détectée, permet de récupérer ce numéro.

Le numéro n'est donc pas ajouté à partir de la valeur attendue : il est conservé uniquement lorsqu'il est réellement reconnu par cette lecture OCR.

---

## 8. Gestion de l'environnement OCR

Le projet utilise l'exécution CPU :

```text
device="cpu"
```

et :

```text
enable_mkldnn=False
```

Cette configuration a été retenue dans l'environnement de développement utilisé pour le test afin d'éviter une incompatibilité rencontrée avec oneDNN lors de l'exécution de PaddlePaddle.

Les fonctions de correction d'orientation et de déformation du document qui ne sont pas nécessaires pour ces fiches sont également désactivées afin de conserver un pipeline plus simple.

---

## 9. Résultats

### Fiche française

Résultat extrait :

```text
Nom de l'entreprise :
NOVA SERVICES TUNISIE SARL

Matricule fiscal :
1548723ABC000

Adresse :
18 Avenue de la République, 4000 Sousse, Tunisie
```

Évaluation :

```text
3/3 champs corrects
100 %
```

---

### Fiche arabe

Résultat extrait :

```text
Nom de l'entreprise :
شركة الأفق الرقمي

Matricule fiscal :
2684517XYZ00

Adresse :
12 شارع الحبيب بورقيبة، 5000 المنستير، تونس
```

Valeur attendue du matricule :

```text
2684517XYZ000
```

Évaluation :

```text
2/3 champs corrects
66,7 %
```

Le nom et l'adresse sont correctement extraits.

Le matricule fiscal reste partiel : le dernier `0` n'est pas reconnu.

---

## 10. Évaluation globale

L'évaluation est réalisée champ par champ.

### Français

```text
Nom              ✓ Exact
Matricule fiscal ✓ Exact
Adresse           ✓ Exact
```

Résultat :

```text
3/3 — 100 %
```

### Arabe

```text
Nom              ✓ Exact
Matricule fiscal ~ Partiel
Adresse           ✓ Exact
```

Résultat :

```text
2/3 — 66,7 %
```

### Global

```text
5/6 champs corrects
```

Soit :

```text
83,3 %
```

Le matricule arabe possède une similarité de **96 %** avec la valeur attendue.

Cette valeur est affichée uniquement comme information de diagnostic.

Elle n'est **pas comptée comme une réussite** dans le score global, car le champ n'est pas exactement reconnu.

---

## 11. Difficultés rencontrées

### 11.1 Matricule fiscal arabe

Le matricule fiscal combine chiffres et lettres latines au milieu d'un document arabe.

Le modèle arabe reconnaît correctement une grande partie du document, mais n'est pas optimal pour ce type de contenu alphanumérique.

Une seconde lecture avec un modèle OCR Latin permet d'obtenir :

```text
2684517XYZ00
```

mais le dernier caractère :

```text
0
```

reste manquant.

Plusieurs prétraitements ont été testés.

Le grayscale a donné le résultat le plus propre.

Les variantes Otsu et adaptative ont produit davantage de caractères parasites et ont donc été abandonnées.

---

### 11.2 Numéro de l'adresse arabe

L'OCR du document complet reconnaissait :

```text
شارع الحبيب بورقيبة،
5000 المنستير، تونس
```

mais pouvait manquer :

```text
12
```

Une lecture ciblée de la ligne d'adresse, agrandie à partir de la zone détectée, permet de récupérer :

```text
12 شارع الحبيب بورقيبة، 5000 المنستير، تونس
```

Cette étape améliore le résultat sans utiliser directement la valeur attendue.

---

### 11.3 Qualité des images

Comme pour tout système OCR, la qualité du document influence fortement le résultat.

Les principaux facteurs sont notamment :

- résolution ;
- contraste ;
- taille des caractères ;
- qualité de l'image ;
- disposition des informations ;
- langue et alphabet utilisés.

---

## 12. Limites

Ce projet est un **prototype réalisé sur deux documents fictifs**.

Les résultats obtenus ne permettent donc pas de conclure à une précision générale sur des documents réels et variés.

Les principales limites sont :

- sensibilité à la qualité des images ;
- difficulté sur certains petits caractères ;
- difficulté avec les champs alphanumériques dans un document arabe ;
- besoin possible de recadrages ciblés ;
- dépendance aux modèles OCR sélectionnés ;
- absence de validation humaine dans le prototype actuel ;
- présence de règles spécifiques liées aux fiches de test.

Le matricule arabe reste notamment incomplet :

```text
2684517XYZ00
```

au lieu de :

```text
2684517XYZ000
```

Le système conserve volontairement cette sortie.

Il ne fabrique pas le caractère manquant.

---

## 13. Pourquoi ne pas corriger automatiquement le dernier `0` ?

Une correction automatique basée uniquement sur la valeur attendue serait incorrecte dans un système OCR réel.

Par exemple, si le système recevait :

```text
2684517XYZ00
```

et savait que la valeur attendue est :

```text
2684517XYZ000
```

il serait tentant d'ajouter :

```text
0
```

Cependant, dans une vraie application, la valeur attendue n'existe pas au moment de l'extraction.

La bonne approche consiste plutôt à :

```text
OCR
 ↓
Contrôle du format
 ↓
Score de confiance
 ↓
Validation automatique
       ou
Validation humaine
```

Ainsi, un champ incertain peut être signalé au lieu d'être modifié silencieusement.

---

## 14. Améliorations possibles pour une version production

Le prototype pourrait être amélioré de plusieurs manières.

### 14.1 Détection automatique des zones

La version actuelle utilise une zone de secours pour la fiche contrôlée.

Une version production devrait détecter automatiquement :

- les labels ;
- les zones de valeur ;
- les blocs de texte ;

afin de fonctionner avec plusieurs mises en page.

---

### 14.2 Score de confiance

Chaque champ pourrait recevoir un niveau de confiance.

Par exemple :

```text
Nom             : 99 %
Adresse         : 96 %
Matricule fiscal: 72 %
```

Un seuil pourrait ensuite déterminer si le champ est accepté automatiquement ou envoyé en validation humaine.

---

### 14.3 Validation humaine

Pour un processus d'onboarding réel, un champ incertain devrait pouvoir être vérifié par un opérateur.

Exemple :

```text
OCR
 ↓
Champ fiable ?
 ├── Oui → validation automatique
 │
 └── Non → validation humaine
```

Cette approche est particulièrement pertinente pour les informations administratives importantes.

---

### 14.4 Validation métier

Le matricule fiscal pourrait également être soumis à des règles métier :

- longueur ;
- caractères autorisés ;
- format ;
- cohérence avec le pays ;
- éventuelles règles de contrôle.

L'OCR ne serait alors qu'une première étape de la validation.

---

### 14.5 Support de plusieurs modèles de documents

Une solution réelle devrait pouvoir traiter différentes fiches :

```text
Modèle A
Modèle B
Modèle C
...
```

sans dépendre de coordonnées fixes.

---

### 14.6 Jeu de données plus important

Deux documents sont suffisants pour démontrer le fonctionnement du prototype, mais pas pour mesurer une performance générale.

Une vraie évaluation devrait utiliser :

- plusieurs dizaines ou centaines de fiches ;
- différentes qualités d'image ;
- différentes tailles de caractères ;
- plusieurs mises en page ;
- plusieurs cas d'erreur.

---

## 15. Structure du projet

```text
AmbuLink-ING02/
│
├── README.md
├── requirements.txt
├── .gitignore
├── create_test_documents.py
│
├── data/
│   ├── input/
│   │   ├── fiche_francaise.png
│   │   ├── fiche_arabe.png
│   │   └── tax_variants/
│   │
│   └── expected/
│       ├── french.json
│       └── arabic.json
│
├── src/
│   ├── main.py
│   ├── ocr.py
│   ├── preprocessing.py
│   ├── extraction.py
│   └── evaluation.py
│
└── output/
    ├── french.json
    └── arabic.json
```

### À propos de `.venv/`

L'environnement Python local n'est pas inclus dans le dépôt Git.

Il contient notamment :

```text
.venv/
├── bin/
├── include/
├── lib/
└── lib64/
```

Le dossier complet est ignoré grâce à :

```gitignore
.venv/
```

Il n'est donc pas nécessaire de versionner ces fichiers.

---

## 16. Installation

### Prérequis

- Python 3.12
- Git
- environnement Linux recommandé pour l'environnement de test

Créer l'environnement virtuel :

```bash
python3.12 -m venv .venv
```

Activer l'environnement :

```bash
source .venv/bin/activate
```

Installer les dépendances :

```bash
pip install -r requirements.txt
```

---

## 17. Exécution

Depuis la racine du projet :

```bash
.venv/bin/python src/main.py
```

Le pipeline traite les deux fiches et génère les fichiers JSON.

Ensuite, lancer l'évaluation :

```bash
.venv/bin/python src/evaluation.py
```

Les résultats sont disponibles dans :

```text
output/french.json
output/arabic.json
```

---

## 18. Vérification du code

Une vérification de compilation peut être effectuée avec :

```bash
python -m compileall -q src
```

Le projet peut également être vérifié avec :

```bash
git status
```

avant la soumission.

---

## 19. Format des sorties

Les fichiers générés contiennent uniquement les trois champs demandés.

### `output/french.json`

```json
{
  "nom_entreprise": "NOVA SERVICES TUNISIE SARL",
  "matricule_fiscal": "1548723ABC000",
  "adresse": "18 Avenue de la République, 4000 Sousse, Tunisie"
}
```

### `output/arabic.json`

```json
{
  "nom_entreprise": "شركة الأفق الرقمي",
  "matricule_fiscal": "2684517XYZ00",
  "adresse": "12 شارع الحبيب بورقيبة، 5000 المنستير، تونس"
}
```

Les métadonnées internes de l'OCR, telles que les bounding boxes et les scores de reconnaissance, ne sont pas incluses dans les JSON finaux.

---

## 20. Évaluation

L'évaluation compare les résultats produits avec :

```text
data/expected/french.json
data/expected/arabic.json
```

Le principe est :

```text
Résultat OCR
     ↓
Normalisation
     ↓
Comparaison exacte
     ↓
Comparaison fuzzy pour diagnostic
     ↓
Rapport
```

Une similarité élevée ne signifie pas automatiquement que le champ est correct.

Par exemple :

```text
OCR      : 2684517XYZ00
Attendu  : 2684517XYZ000
Similarité : 96 %
```

Le résultat reste **partiel** et n'est donc pas compté comme correct.

---

## 21. Résumé final

| Document | Nom | Matricule fiscal | Adresse | Résultat |
|---|---|---|---|---|
| Français | ✓ | ✓ | ✓ | **3/3 — 100 %** |
| Arabe | ✓ | ~ | ✓ | **2/3 — 66,7 %** |
| **Global** | | | | **5/6 — 83,3 %** |

L'unique limitation observée dans l'exécution finale concerne le dernier caractère du matricule fiscal arabe.

---

## 22. Conclusion

Ce prototype montre comment une chaîne OCR peut être utilisée pour automatiser une première étape d'onboarding documentaire.

La solution permet de :

- traiter des documents en français et en arabe ;
- utiliser un OCR adapté à chaque langue ;
- appliquer un OCR spécialisé aux zones alphanumériques ;
- effectuer des prétraitements ciblés ;
- extraire les trois informations demandées ;
- produire des JSON structurés ;
- mesurer objectivement les résultats ;
- conserver les erreurs OCR au lieu de les masquer.

Le résultat final est :

```text
Français : 3/3 champs corrects
Arabe    : 2/3 champs corrects
Global   : 5/6 champs corrects — 83,3 %
```

La principale difficulté restante est le matricule fiscal arabe :

```text
Reconnu :  2684517XYZ00
Attendu :  2684517XYZ000
```

Cette limitation est volontairement conservée dans la sortie finale. Dans une solution de production, un tel cas devrait être détecté par une validation de confiance et, si nécessaire, soumis à une vérification humaine.

Le prototype constitue ainsi une base simple, explicable et extensible pour un système d'onboarding intelligent par OCR.