MEMOIRE – PADESCE

Titre (à adapter)
Conception d’un outil prédictif d’aide à la décision pour le suivi des prestations de formation du PADESCE : prédiction précoce et évolutive de la satisfaction, du risque d’abandon et de la qualité de prestation


=== PLAN DE RÉDACTION (≈ 20 pages) : MÉTHODOLOGIE ===
Objectif : fournir une “colonne vertébrale” rédigée que tu peux copier-coller dans Word, en gardant une structure académique.

---

1. INTRODUCTION AU CADRE MÉTHODOLOGIQUE

1.1 Rappel de la problématique
Dans la majorité des dispositifs de suivi-évaluation, les difficultés (insatisfaction des apprenants, abandons, défauts de qualité d’exécution) sont identifiées de manière rétrospective : elles sont constatées lorsque la formation est déjà achevée ou largement avancée. Cette temporalité limite l’efficacité des actions correctives, car l’intervention tardive réduit la probabilité d’améliorer les résultats.

Le PADESCE dispose pourtant, tout au long du cycle de prestation, de plusieurs sources de données : inscription, présence, contrôles terrain, enquêtes de satisfaction. L’hypothèse de travail est qu’un signal annonciateur des difficultés est déjà présent avant que le problème ne se manifeste pleinement.

1.2 Contribution attendue
La méthodologie vise à concevoir un système d’early warning (alerte précoce) et d’aide à la décision, capable de produire des prédictions :
- précoces (à différents jalons du cycle),
- évolutives (mises à jour au fur et à mesure de l’accumulation des données),
- actionnables (restitution compréhensible pour les équipes).

1.3 Questions de recherche (alignement méthodologique)
- Faisabilité prédictive : dans quelle mesure les données disponibles permettent-elles de prédire satisfaction, risque d’abandon et qualité ?
- Précocité : à partir de quand une prédiction devient-elle utile ?
- Évolutivité : comment la performance évolue avec l’arrivée de nouvelles informations ?
- Appropriation : comment restituer les résultats pour un usage opérationnel ?


2. CADRE CONCEPTUEL ET DÉFINITIONS

2.1 Notions de prédiction précoce et évolutive
Une prédiction précoce consiste à produire un score/label à une date antérieure à l’issue finale observée. Une prédiction évolutive signifie que ce score est recalculé à mesure que de nouvelles données (ex : présence, contrôle terrain, enquête) deviennent disponibles.

2.2 Notion de “jalon” (time-jalon)
Un jalon est un moment discret du cycle de prestation. Exemple de grille (à figer dans ton mémoire) :
- t0 : à l’inscription / démarrage
- t1 : après les premières séances / premiers relevés de présence
- t2 : après un premier contrôle terrain
- t3 : à mi-parcours (si défini) ou juste avant l’enquête

IMPORTANT MÉMOIRE : tu dois figer la liste exacte de tes jalons (t0..tn) et appliquer la règle “événements ≤ t” pour toutes les variables dynamiques.


2.3 Notion de fuite de données (data leakage)
Une fuite de données survient lorsqu’une information “du futur” ou directement liée au label final est utilisée lors de l’apprentissage ou dans la construction des variables explicatives. Dans le contexte time-aware, toute utilisation d’événements postérieurs au jalon de prédiction doit être interdite.

2.4 Notion de décision et d’“actionnabilité”
Une prédiction est actionnable si elle peut être traduite en gestes métier : orientation des contrôles, accompagnement renforcé, suivi ciblé, ajustement de la prestation, etc. Cela implique une restitution hiérarchisée (ex : niveaux de risque) et une compréhension opérationnelle.


3. VARIABLES CIBLES (TARGETS) ET LECTURE OPÉRATIONNELLE

3.1 Vue d’ensemble des cibles
Le protocole considère trois cibles principales :
- Satisfaction des apprenants
- Risque d’abandon
- Qualité de prestation

3.2 Satisfaction des apprenants
Définition conceptuelle : la satisfaction reflète l’évaluation des apprenants sur la prestation (contenu, organisation, interaction, utilité, etc.).

Source (dans le protocole) : variable issue des enquêtes.

Formes de cible possibles :
- score continu : moyenne des items de satisfaction
- label binaire : satisfaction insuffisante vs suffisante (seuil)
- label ordinal : faible / moyen / élevé (si les données s’y prêtent)

Anti-leakage : les items de satisfaction utilisés pour construire le label ne doivent pas être inclus dans les features calculées après le jalon de prédiction.

3.3 Risque d’abandon
Définition conceptuelle : le risque d’abandon traduit la probabilité qu’un apprenant cesse de suivre la formation avant son terme.

Source (dans le protocole) : présence + parcours.

Formes de cible possibles :
- label binaire : abandon (oui/non)
- taux d’abandon : proportion d’abandons sur un groupe

Critères de construction (à détailler selon données) :
- abandon si non-atteinte de la fin de la prestation
- ou abandon proxy via absences persistantes et décrochage

Anti-leakage : tout événement de présence postérieur au jalon de prédiction est exclu des features utilisées.

3.4 Qualité de prestation
Définition conceptuelle : la qualité reflète la conformité et la qualité d’exécution observées lors des contrôles terrain.

Source (dans le protocole) : contrôles terrain.

Formes de cible possibles :
- score continu : moyenne/agrégation des notes
- label binaire : qualité insuffisante vs qualité acceptable
- label multi-dimensionnel : qualité organisationnelle / matériel / pédagogique (si dispo)

Anti-leakage : la qualité évaluée à travers un contrôle ne peut être utilisée que si ce contrôle est antérieur ou à la date du jalon.


4. FORMALISATION DU PROBLÈME DE MODÉLISATION

4.1 Modèle “supervisé”
On pose un problème supervisé :
- Entrées : variables explicatives X_t calculées à un jalon t
- Sorties : cibles Y (satisfaction, abandon, qualité)

Le but est d’apprendre une fonction :
- Y ≈ f(X_t)

4.2 Multi-cibles
Deux approches possibles :
- entraîner un modèle séparé pour chaque cible (recommandé pour interprétation)
- entraîner un modèle multi-sorties (plus complexe)

Le protocole propose de comparer plusieurs familles de modèles pour chaque cible.

4.3 Stratégie de précocité
La performance est évaluée pour plusieurs jalons :
- à mesure que t avance, la fiabilité doit augmenter.

4.4 Stratégie d’évolutivité
Deux options :
- modèle “par jalon” : un modèle par fenêtre temporelle
- modèle unique “avec t” : un modèle qui agrège des features dépendantes de t


5. REVUE DE LITTÉRATURE (CHAPEAU)

5.1 Early warning systems
La littérature sur l’early warning utilise souvent des signaux comportementaux (présence, assiduité, activité) et des données d’enquête. Les défis récurrents sont : biais de mesure, changement de calendrier, et gestion de l’incertitude.

5.2 Time-aware machine learning
Les approches time-aware se distinguent des modèles i.i.d. classiques par :
- dépendances temporelles
- contrainte “événements ≤ t”
- nécessité de splits temporels pour l’évaluation

5.3 Data leakage en contexte temps réel
Les travaux sur le data leakage montrent que la performance évaluée avec split aléatoire est souvent surestimée. Le protocole impose un split rigoureux temporel et une construction de features contrainte.

5.4 Interprétabilité et décision
En aide à la décision, l’interprétation des variables (ou du moins l’explication locale) est nécessaire pour l’appropriation. Les méthodes d’explication (ex : SHAP, permutation importance) peuvent éclairer quelles variables conduisent au risque.


6. DÉMARCHE MÉTHODOLOGIQUE QUANTITATIVE

6.1 Construction du dataset final
Étape 1 : consolider les sources (inscription, présence, contrôles, enquêtes).
Étape 2 : relier les entités entre elles (apprenant ↔ classe ↔ prestation).
Étape 3 : construire un format long (panel) :
- une ligne par cas à un jalon t
- y compris X_t et l’étiquette Y finale

6.2 Qualité des données
- valeurs manquantes
- incohérences (formats dates, identifiants)
- bruit et outliers

Stratégies :
- nettoyage et normalisation
- traitements manquants (imputation prudente)
- suppression de cas trop incomplets (si nécessaire)

6.3 Sélection des variables explicatives
Les variables explicatives doivent être classées en :
- statiques (profil apprenant, caractéristiques sociodémographiques)
- dynamiques (présence, absences, contrôles avant t)
- contextuelles (classe/prestation)

Règle anti-leakage : une variable dynamique doit être calculée uniquement à partir d’événements antérieurs ou à t.

6.4 Choix des modèles
Comparaison multi-familles avec compromis :
- performance
- interprétabilité raisonnable

Exemples (à adapter) :
- logistique / modèles linéaires pour baseline
- arbres de décision / Random Forest
- Gradient Boosting (XGBoost/LightGBM/CatBoost)

6.5 Mise à jour évolutive
Production de prédictions à plusieurs jalons :
- un même apprenant génère plusieurs prédictions à mesure que les données arrivent.


7. ÉVALUATION ET VALIDATION

7.1 Split rigoureux temporel
On sépare apprentissage et test en respectant l’ordre chronologique :
- entraînement sur des périodes passées
- test sur des périodes futures

Ce point est central pour éviter une surestimation.

7.2 Indicateurs de performance
Pour classification :
- AUC-ROC
- AUC-PR (plus pertinent en cas de classes rares)
- calibration (si scores probabilistes)

Pour compréhension opérationnelle :
- faux positifs vs faux négatifs
- courbes de précocité

7.3 Analyse par jalon
On mesure la performance pour t ∈ {t0, t1, t2, ...}.
Le protocole exige :
- objectiver le gain de précocité
- analyser les erreurs au regard des conséquences métier


8. RESTITUTION ET APPROPRIATION (RACCORDEMENT MÉTHODOLOGIQUE)

8.1 Passage score → alerte (spécification testable)
Pour chaque cible, le modèle produit une probabilité :
- p_sat(t) : probabilité de satisfaction insuffisante (ou satisfaction basse)
- p_ab(t) : probabilité d’abandon
- p_qual(t) : probabilité de qualité insuffisante

Ces probabilités sont transformées en alertes hiérarchisées par seuils :
- A1 (faible risque) : p ∈ [0, τ1)
- A2 (risque moyen) : p ∈ [τ1, τ2)
- A3 (risque élevé) : p ≥ τ2

Exigence mémoire : τ1 et τ2 doivent être déterminés à partir :
- calibration (si dispo)
- arbitrage faux positifs / faux négatifs
- capacité opérationnelle réelle (nombre max de cas traitables par période)

8.2 Explication des facteurs

Pour l’appropriation, on fournit :
- top facteurs contributifs (interprétation globale)
- explication locale par cas (si possible)

8.3 Limites et prudence
- ne pas substituer le modèle au jugement
- signaler l’incertitude
- documenter les limites liées aux données


9. PLAN DE RÉALISATION (SYNTHÈSE)

- P1 : cadrage et revue de littérature
- P2 : collecte/exploration/préparation données
- P3 : construction et comparaison modèles par cible et par jalon
- P4 : conception de la restitution et retours équipes
- P5 : analyse critique, limites, recommandations

---

ANNEXES (à remplir)
A1. Table de correspondance cibles ↔ labels
A2. Schéma du dataset long format (colonnes X_t)
A3. Définition opérationnelle des jalons t
A4. Procédure anti-leakage (checklist)

