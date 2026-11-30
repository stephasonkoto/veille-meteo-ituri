# 🌦️ Système de Veille Météorologique Automatisée – Action Anticipatoire (Ituri, RDC)

Ce dépôt héberge le pipeline automatisé de surveillance hydrométéorologique mis en place dans le cadre du mécanisme d'**Action Anticipatoire (AA) multirisque en Province de l'Ituri** (République Démocratique du Congo).

Il assure le suivi quotidien des **fortes précipitations** et des **vents violents (rafales)** sur 6 localités stratégiques de la province afin de déclencher les phases de **Pré-activation (48h–72h)** et d'**Activation (12h–24h)** avant l'impact sur les populations vulnérables.

---

## 📊 Flux de Données en Temps Réel (Liens Directs)

Les fichiers CSV ci-dessous sont mis à jour automatiquement chaque jour à **06h00 (heure de Bunia / UTC+2)** via GitHub Actions :

*   **Prévisions à 72 heures et Statuts d'Alerte :**  
    [`previsions_ituri.csv`](https://githubusercontent.com)
*   **Historique glissant des 30 derniers jours (saturation des sols) :**  
    [`historique_recent_ituri.csv`](https://githubusercontent.com)

### Intégration dans Google Sheets / Excel
Pour afficher les prévisions en direct dans Google Sheets, utilisez la formule suivante en cellule `A1` :
```excel
=IMPORTDATA("https://githubusercontent.com")
```

---

## 📍 Stations Virtuelles & Seuils Calibrés (2006–2026)

Les seuils de déclenchement ont été calibrés statistiquement sur **20 ans d'archives climatiques (ERA5 / Open-Meteo, 2006–2026)** en utilisant le **99,5e centile** (période de retour ~1–2 ans) pour la Pré-activation et le **99,9e centile** (période de retour ~3–5 ans) pour l'Activation :

| ID | Ville / Zone de référence | Coordonnées (Lat, Lon) | Altitude | 🟠 Pré-activation (48–72h)<br>Pluie 24h **OU** Rafales | 🔴 Activation (12–24h)<br>Pluie 24h **OU** Rafales |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **0** | **Bunia** *(Chef-lieu)* | `1.5621, 30.2479` | 1 275 m | **≥ 21,5 mm** *ou* **≥ 54,5 km/h** | **≥ 30,5 mm** *ou* **≥ 58,0 km/h** |
| **1** | **Djugu** *(Littoral Lac Albert & Plateaux)* | `1.9150, 30.5050` | 1 675 m | **≥ 115,5 mm** *ou* **≥ 49,5 km/h** | **≥ 161,0 mm** *ou* **≥ 54,0 km/h** |
| **2** | **Mahagi** *(Escarpement Nord-Est)* | `2.3022, 30.9942` | 1 650 m | **≥ 33,0 mm** *ou* **≥ 51,0 km/h** | **≥ 108,0 mm** *ou* **≥ 54,5 km/h** |
| **3** | **Ariwara** *(Territoire d'Aru)* | `3.1369, 30.7063` | 1 266 m | **≥ 26,5 mm** *ou* **≥ 55,0 km/h** | **≥ 35,0 mm** *ou* **≥ 60,0 km/h** |
| **4** | **Mongbwalu** *(Collines Nord-Ouest)* | `1.9447, 30.0386` | 1 191 m | **≥ 27,0 mm** *ou* **≥ 45,5 km/h** | **≥ 40,5 mm** *ou* **≥ 51,0 km/h** |
| **5** | **Komanda** *(Sud Irumu / Transition forêt)* | `1.3667, 29.7631` | 958 m | **≥ 36,5 mm** *ou* **≥ 46,5 km/h** | **≥ 46,0 mm** *ou* **≥ 51,0 km/h** |

---

## ⚙️ Architecture Technique

*   **`update_meteo.py` :** Script Python interrogeant les API météorologiques Open-Meteo (modèles numériques haute résolution ECMWF / GFS et réanalyse ERA5), calculant les niveaux d'alerte (`🟢 VEILLE NORMALE`, `🟠 PRÉ-ACTIVATION`, `🔴 ACTIVATION`) et déclenchant l'envoi d'emails d'alerte au Comité Technique en cas de dépassement.
*   **`.github/workflows/cron_meteo.yml` :** Planificateur automatisé (Cron Job) exécutant le script chaque matin à 04h00 UTC (06h00 heure locale) et archivant les résultats dans le dépôt.

---

## 🤝 Coordination & Utilisation

*   **Données météorologiques :** [Open-Meteo.com](https://open-meteo.com) (Licence CC BY 4.0) – Couplées aux observations de terrain de la **METTELSAT** et de la **Protection Civile Provinciale de l'Ituri**.
*   **Évolution prévue :** Ce système transitoire basé sur des stations virtuelles sera couplé aux **Stations Météorologiques Automatiques (AWS)** physiques dès leur déploiement sur le littoral du Lac Albert et les hauts plateaux.
# veille-meteo-ituri
