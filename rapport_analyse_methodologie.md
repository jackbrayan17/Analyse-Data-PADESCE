# Rapport d'Analyse — Méthodologie Mémoire PADESCE

> Source : `01_methodologie_memoire_PADESCE.txt` — Plan de rédaction ≈ 20 pages
> Date d'analyse : 16/07/2026

---

## 1. Structure Générale du Document

Le document définit la **colonne vertébrale méthodologique** d'un mémoire intitulé :

> *"Conception d'un outil prédictif d'aide à la décision pour le suivi des prestations de formation du PADESCE : prédiction précoce et évolutive de la satisfaction, du risque d'abandon et de la qualité de prestation"*

Il comporte **9 sections principales** + 4 annexes, couvrant :

| Section | Thème | Pages estimées |
|---|---|---|
| 1 | Introduction & problématique | ~2 |
| 2 | Cadre conceptuel (jalons, leakage, actionnabilité) | ~3 |
| 3 | Définition des 3 cibles | ~2 |
| 4 | Formalisation du problème supervisé | ~2 |
| 5 | Revue de littérature (early warning, time-aware ML, leakage, interprétabilité) | ~3 |
| 6 | Démarche quantitative (dataset, features, modèles, évolutivité) | ~3 |
| 7 | Évaluation et validation (split temporel, métriques, jalons) | ~2 |
| 8 | Restitution et appropriation (alertes, explication, limites) | ~2 |
| 9 | Plan de réalisation (P1-P5) | ~1 |
| Annexes | A1-A4 (correspondances, schéma, jalons, checklist) | ~2 |

---

## 2. Analyse Détaillée Section par Section

### 2.1 Problématique (Section 1)

**Point clé :** Passe d'un constat rétrospectif ("problème déjà arrivé") à une logique **prédictive précoce**.

| Concept | Définition dans le document |
|---|---|
| **Prédiction précoce** | Score/label produit avant l'issue finale observée |
| **Prédiction évolutive** | Score recalculé à chaque nouvel arrivage de données |
| **Actionnabilité** | Résultat traduisible en gestes métier concrets |

**→ Ce qu'on a fait dans les notebooks :** Partiellement. On a un modèle statique par cible, pas encore de prédiction multi-jalons ni de système d'alerte.

### 2.2 Cadre Conceptuel — Jalons (Section 2.2)

Le document définit une grille de jalons temporels :

| Jalon | Moment | Données disponibles |
|---|---|---|
| t0 | Inscription / démarrage | Profil apprenant |
| t1 | Après premières séances | + Présences |
| t2 | Après premier contrôle terrain | + Contrôles |
| t3 | Mi-parcours / avant enquête | + Enquêtes |

**→ Ce qu'on a fait :** Aucun découpage par jalon dans les notebooks actuels. Le split est temporel (cohorte médiane) mais pas multi-jalon. **Écart important à combler** pour coller au protocole.

### 2.3 Data Leakage (Section 2.3)

Définition claire : *"Toute utilisation d'événements postérieurs au jalon de prédiction doit être interdite."*

**→ Ce qu'on a fait : ✅ Correct**
- q1-q8 exclus des features satisfaction (remplis en même temps que q9)
- Split temporel par cohorte (pas aléatoire)
- Features construites uniquement à partir de données antérieures à la prédiction

### 2.4 Analyse des 3 Cibles (Section 3)

#### Cible 1 : Satisfaction des apprenants

| Aspect | Document | Notebook |
|---|---|---|
| Source | Enquêtes (q9) | ✅ `satisfaction_apprenants_satisfactionapprenant.q9` |
| Forme | Binaire (seuil) | ✅ `insatisfait = q9 < 3` |
| Anti-leakage | Items de satisfaction exclus des features | ✅ q1-q8 exclus, fallback 3 sources |
| **Manquant** | Score continu | Non implémenté |
| **Manquant** | Label ordinal (faible/moyen/élevé) | Non implémenté |

#### Cible 2 : Risque d'abandon → Assiduité

Le document parle d'abandon via présence + parcours.

**Notre pivot :** Abandon → Assiduité (section 3.3 du document)

| Aspect | Document | Notebook (révisé) |
|---|---|---|
| Source | Présence + parcours | ✅ `Classeur1.xlsx` — `Assister au moins une seule fois` |
| Forme | Label binaire | ✅ `ne participe pas` (0) / `participe` (1) |
| **Écart** | Document propose proxy via absences persistantes | Nous utilisons le fichier Excel comme source de vérité terrain |
| **Écart** | Document mentionne "taux d'abandon sur un groupe" | Non implémenté |

#### Cible 3 : Qualité de prestation

| Aspect | Document | Notebook |
|---|---|---|
| Source | Contrôles terrain | ✅ `presences_presencecontrol` |
| Forme | Score / label binaire / multi-dimensionnel | ❌ **Abandonnée** — 13 lignes, 53.8% conformité vide |
| **Verdict** | Document suppose la source exploitable | La réalité des données montre l'inverse |

### 2.5 Formalisation du Problème (Section 4)

Le document propose :
- **Modèle supervisé** : `Y ≈ f(X_t)` → ✅ suivi
- **Modèles séparés par cible** → ✅ 3 notebooks distincts
- **Comparaison multi-familles** → ✅ LR, RF, GBR comparés
- **Multi-jalons et évolutivité** → ❌ **Pas encore fait**

### 2.6 Revue de littérature (Section 5)

5 sous-sections listées mais **non rédigées dans le document** :
1. Early warning systems
2. Time-aware machine learning
3. Data leakage en contexte temps réel
4. Interprétabilité et décision
5. SHAP, permutation importance

**→ Ce qu'on a fait :**
- Leakage : démontré et documenté (section 5 du notebook 02)
- Interprétabilité : feature importance (notebook 03, section 4)
- **Manquant :** Revue de littérature rédigée, SHAP, time-aware formalisé

### 2.7 Démarche Quantitative (Section 6)

| Étape | Document | Notebooks |
|---|---|---|
| 6.1 Consolidation des sources | Jointures apprenant ↔ classe ↔ prestation | ✅ 01_EDA |
| 6.2 Qualité des données | Valeurs manquantes, incohérences | ✅ Audit qualité intégré (01) |
| 6.3 Sélection des variables | Statiques / dynamiques / contextuelles | ✅ Features profil + contexte |
| 6.4 Choix des modèles | LR, RF, GBR | ✅ 3 familles testées |
| 6.5 Mise à jour évolutive | Prédictions multi-jalons | ❌ Pas encore fait |

**Écart notable :** Le document prévoit 3 catégories de features :
- **Statiques** (profil) → ✅ fait
- **Dynamiques** (présence, absences avant t) → ❌ Pas implémenté (faute de données présence suffisantes)
- **Contextuelles** (classe/prestation) → ✅ fait

### 2.8 Évaluation et Validation (Section 7)

| Critère | Document | Notebooks |
|---|---|---|
| Split temporel | Ordre chronologique | ✅ Par cohorte (médiane) |
| AUC-ROC | Classification | ✅ Implémenté |
| AUC-PR | Classes rares | ✅ Implémenté |
| Calibration | Scores probabilistes | ❌ Pas fait |
| Analyse par jalon | t0, t1, t2... | ❌ Pas fait |
| Courbes de précocité | Gain au fil du temps | ❌ Pas fait |

### 2.9 Restitution et Appropriation (Section 8)

Le document prévoit un système d'alerte à 3 niveaux :

| Niveau | Probabilité | Action |
|---|---|---|
| A1 — Faible | p ∈ [0, τ1) | Aucune |
| A2 — Moyen | p ∈ [τ1, τ2) | Surveillance |
| A3 — Élevé | p ≥ τ2 | Intervention |

**→ Ce qu'on a fait : ❌ Rien.** Pas de seuils, pas de système d'alerte, pas d'interface de restitution.

### 2.10 Plan de Réalisation (Section 9)

| Phase | Document | Statut |
|---|---|---|
| P1 | Cadrage et revue de littérature | ⏳ Partiel (framework posé) |
| P2 | Collecte / exploration / préparation | ✅ Fait (01_EDA) |
| P3 | Modèles par cible | ✅ Fait (02, 03) |
| P4 | Restitution et retours équipes | ❌ Pas fait |
| P5 | Analyse critique, limites, recommandations | ⏳ Partiel (limites documentées dans 04) |

### 2.11 Annexes

Les 4 annexes sont **vides** dans le document :
- A1. Table de correspondance cibles ↔ labels
- A2. Schéma du dataset long format
- A3. Définition opérationnelle des jalons t
- A4. Procédure anti-leakage (checklist)

**→ Rien de fait.**

---

## 3. Images / Figures

Le fichier est un **document texte brut** — aucune image n'y est incluse. Les figures à produire pour le mémoire seraient notamment :

1. **Schéma d'architecture des données** (jointures entre sources)
2. **Diagramme temporel des jalons** (t0 → t3)
3. **Courbes ROC** des modèles (déjà produites dans notebooks 02, 03)
4. **Matrice de confusion** (déjà produite dans notebook 03)
5. **Feature importance** (déjà produite dans notebook 03)
6. **Schéma du système d'alerte** (A1/A2/A3) → à créer
7. **Courbes de précocité** (performance par jalon) → à créer

---

## 4. Synthèse des Écarts Entre le Document et les Notebooks

| Thème | Document | Notebooks | Écart |
|---|---|---|---|
| Prédiction multi-jalons | t0, t1, t2, t3 | Split cohorte unique | **Majeur** |
| Prédiction évolutive | Recalcul à chaque jalon | Modèle statique | **Majeur** |
| Système d'alerte A1/A2/A3 | Seuils τ1, τ2 | Pas implémenté | **Majeur** |
| Revue de littérature | 5 sections | Pas rédigée | **Majeur** |
| Annexes A1-A4 | 4 livrables | Vides | **Majeur** |
| Présence comme feature dynamique | Variable avant t | Données insuffisantes (155 app.) | **Mineur** (contourné) |
| Calibration des scores | Mentionnée | Pas faite | **Moyen** |
| Interprétabilité SHAP | Mentionnée | Feature importance seulement | **Moyen** |
| Qualité de prestation | Cible prévue | Abandonnée (13 lignes) | **Constat** |
| 3 cibles modélisables | Postulat de départ | 2/3 seulement viables | **Constat** |

---

## 5. Recommandations pour Aligner Notebooks et Mémoire

### Priorité Haute (cohérence académique)
1. **Ajouter un découpage par jalon** dans au moins un notebook (ex : notebook 02 satisfaction à t0 puis t3)
2. **Produire les annexes A1-A4** (correspondances, schéma dataset, jalons, checklist leakage)
3. **Ajouter la calibration des scores** (courbe de calibration dans chaque notebook)

### Priorité Moyenne
4. **Ajouter SHAP** ou permutation importance pour l'interprétation locale
5. **Rédiger la revue de littérature** (5 sections, peut être un document séparé)
6. **Définir les seuils d'alerte τ1, τ2** à partir des données

### Priorité Faible (hors périmètre actuel)
7. **Prédiction évolutive multi-jalons** (nécessite un redesign)
8. **Interface de restitution** (dashboard, reporting)

---

## 6. Conclusion

Le document méthodologique est **bien structuré et complet** pour un mémoire académique. Les notebooks couvrent correctement la **partie implémentation** (P2-P3 du plan) mais présentent des **écarts significatifs** sur :

- **La temporalité multi-jalons** (concept central du mémoire)
- **Le système d'alerte** (ce qui rend la prédiction "actionnable")
- **Les annexes et la revue de littérature** (attendus académiques)

Le pivot abandon → assiduité est cohérent avec la section 3.3 du document (proxy via assiduité). L'abandon de la cible qualité est justifié mais devra être expliqué dans le mémoire comme une **limite des données**, pas une lacune méthodologique.

> **Verdict :** 60% du protocole méthodologique couvert par les notebooks. Les 40% restants sont principalement académiques (rédaction, annexes) ou architecturaux (multi-jalons, alertes).
