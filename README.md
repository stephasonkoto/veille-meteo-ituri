# 🌦️ Système de Veille Météorologique Automatisée – Action Anticipatoire (Ituri, RDC)

Ce dépôt héberge le pipeline automatisé de surveillance hydrométéorologique mis en place dans le cadre du mécanisme d'**Action Anticipatoire (AA) multirisque en Province de l'Ituri** (République Démocratique du Congo).

Il assure le suivi quotidien des **fortes précipitations** et des **vents violents (rafales)** sur 6 localités stratégiques de la province afin de déclencher les phases de **Pré-activation (48h–72h)** et d'**Activation (12h–24h)** avant l'impact sur les populations vulnérables.

---

## 📊 Flux de Données en Temps Réel (Liens Directs)

Les fichiers CSV ci-dessous sont mis à jour automatiquement chaque jour à **06h00 (heure de Bunia / UTC+2)** via GitHub Actions :

*   **Prévisions à 72 heures et Statuts d'Alerte :**  
    [`previsions_ituri.csv`](https://githubusercontent.com)
*   **Historique glissant des 30 derniers jours (saturation des sols jusqu'à J-1) :**  
    [`historique_recent_ituri.csv`](https://githubusercontent.com)

### Intégration dans Google Sheets / Looker Studio
Pour afficher les prévisions en direct dans Google Sheets, utilisez la formule suivante en cellule `A1` :
```excel
=IMPORTDATA("https://" & "ra" & "w" & CHAR(46) & "githubusercontent" & CHAR(46) & "com/stephasonkoto/veille-meteo-ituri/main/previsions_ituri" & CHAR(46) & "csv")
```

---

## 🔬 Méthodologie Scientifique de Détermination des Seuils

### 1. Pourquoi des seuils différenciés par localité ?
La province de l'Ituri présente des contrastes topographiques et climatiques marqués entre le plateau urbain central (**Bunia**), les hauts plateaux escarpés surplombant le Lac Albert (**Djugu**, **Mahagi**), les savanes ouvertes du nord (**Ariwara**) et la transition forestière du sud-ouest (**Komanda**). Une pluie de 35 mm n'a pas le même effet orographique ni le même impact hydrologique selon la zone. Chaque ville dispose donc de **ses propres seuils calibrés sur son climat local**.

### 2. Approche statistique : Archives de 20 ans et Centiles (Percentiles)
Pour fixer des déclencheurs objectifs et reconnus par les bailleurs de fonds internationaux, nous avons analysé **20 années d'archives météorologiques quotidiennes (2006–2026)** issues de la réanalyse climatique haute résolution **ERA5** (soit plus de **7 300 jours d'observations** par localité).

En classant ces 7 300 jours du plus calme au plus extrême, deux seuils critiques sont extraits :
*   **🟠 Seuil de Pré-activation (99,5e centile — Période de retour ~1 à 2 ans) :** Correspond aux **0,5 % des jours les plus extrêmes** (environ 1 à 2 événements par an). Ce signal inhabituel justifie la mobilisation des équipes et le pré-positionnement logistique **48h à 72h avant l'impact**.
*   **🔴 Seuil d'Activation (99,9e centile — Période de retour ~3 à 5 ans) :** Correspond aux **0,1 % des jours les plus extrêmes** (environ 1 événement majeur tous les 3 à 5 ans). Cette période de retour garantit que les fonds prépositionnés sont réservés aux chocs climatiques sévères et déclenche l'action communautaire immédiate **12h à 24h avant l'impact**.

### 3. Note d'interprétation sur le lissage des modèles
Les seuils ci-dessous sont calibrés sur la grille du modèle numérique (~9 km × 9 km), qui lisse légèrement les pics convectifs très localisés :
*   Une rafale prévue à **58–60 km/h** dans le modèle correspond généralement sur le terrain (sous un grain orageux ou sur le Lac Albert) à des rafales réelles de **75 à 90 km/h** (arrachement de toitures, chavirement d'embarcations).
*   Dès l'installation physique des **Stations Météorologiques Automatiques (AWS)** au sol, leurs relevés permettront d'ajuster la correction de biais entre le modèle et les mesures locales.

---

## 📍 Stations Virtuelles, Seuils Calibrés & Signification Physique

Un niveau d'alerte est déclenché dès que **la pluie prévue sur 24h OU les rafales de vent maximales** atteignent le seuil de la zone concernée :

| ID | Ville *(Altitude)* | Coordonnées | 🟠 Pré-activation (48–72h)<br>*(Centile 99,5)* | 🔴 Activation (12–24h)<br>*(Centile 99,9)* | Signification climatique & physique locale |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **0** | **Bunia** *(1 275 m)* | `1.5621, 30.2479` | **Pluie ≥ 21,5 mm**<br>*ou* **Vent ≥ 54,5 km/h** | **Pluie ≥ 30,5 mm**<br>*ou* **Vent ≥ 58,0 km/h** | Plateau central urbain : ruissellement rapide dans les quartiers bas et rafales d'orage sur les toitures. |
| **1** | **Djugu** *(1 675 m)* | `1.9150, 30.5050` | **Pluie ≥ 115,5 mm**<br>*ou* **Vent ≥ 49,5 km/h** | **Pluie ≥ 161,0 mm**<br>*ou* **Vent ≥ 54,0 km/h** | Hauts plateaux surplombant le Lac Albert : fort effet orographique (pluies intenses) et exposition des sites d'abris. |
| **2** | **Mahagi** *(1 650 m)* | `2.3022, 30.9942` | **Pluie ≥ 33,0 mm**<br>*ou* **Vent ≥ 51,0 km/h** | **Pluie ≥ 108,0 mm**<br>*ou* **Vent ≥ 54,5 km/h** | Escarpement nord-est : pluies convectives fortes remontant du lac et risques d'érosion/glissements de terrain. |
| **3** | **Ariwara** *(1 266 m)* | `3.1369, 30.7063` | **Pluie ≥ 26,5 mm**<br>*ou* **Vent ≥ 55,0 km/h** | **Pluie ≥ 35,0 mm**<br>*ou* **Vent ≥ 60,0 km/h** | Savane ouverte au nord (Aru) : zone la plus exposée aux rafales de vent violentes (grains sans obstacle naturel). |
| **4** | **Mongbwalu** *(1 191 m)* | `1.9447, 30.0386` | **Pluie ≥ 27,0 mm**<br>*ou* **Vent ≥ 45,5 km/h** | **Pluie ≥ 40,5 mm**<br>*ou* **Vent ≥ 51,0 km/h** | Zone de collines et secteur minier : sensibilité élevée aux éboulements et inondations des bas-fonds. |
| **5** | **Komanda** *(958 m)* | `1.3667, 29.7631` | **Pluie ≥ 36,5 mm**<br>*ou* **Vent ≥ 46,5 km/h** | **Pluie ≥ 46,0 mm**<br>*ou* **Vent ≥ 51,0 km/h** | Carrefour sud-ouest (transition forestière) : fortes pluies tropicales régulières et coupure d'axes routiers. |

---

## ⚙️ Architecture Technique

*   **`update_meteo.py` :** Script Python interrogeant les API météorologiques Open-Meteo (modèles numériques haute résolution ECMWF / GFS), calculant les statuts d'alerte (`🟢 VEILLE NORMALE`, `🟠 PRÉ-ACTIVATION`, `🔴 ACTIVATION`) et déclenchant l'envoi automatique d'emails d'alerte au Comité Technique en cas de dépassement.
*   **`.github/workflows/cron_meteo.yml` :** Planificateur automatisé exécutant le script chaque matin à 04h00 UTC (06h00 heure de Bunia) et archivant les fichiers CSV dans le dépôt.

---

## 🤝 Coordination & Partenaires

*   **Sources de données :** [Open-Meteo.com](https://open-meteo.com) (Licence CC BY 4.0) – En appui aux observations de terrain de la **METTELSAT** et de la **Protection Civile Provinciale de l'Ituri**.
*   **Prochaine phase :** Intégration directe des flux télémétriques des **Stations Météorologiques Automatiques (AWS)** physiques dès leur installation sur le littoral du Lac Albert et les hauts plateaux.

