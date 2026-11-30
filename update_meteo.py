import requests
import pandas as pd
from datetime import datetime, timedelta

# 1. Configuration des 6 villes de l'Ituri et de leurs seuils calibrés
VILLES = [
    {"id": 0, "nom": "Bunia",     "lat": 1.5621, "lon": 30.2479, "alt": 1275, "p_pre": 21.5,  "p_act": 30.5,  "v_pre": 54.5, "v_act": 58.0},
    {"id": 1, "nom": "Djugu",     "lat": 1.9150, "lon": 30.5050, "alt": 1675, "p_pre": 115.5, "p_act": 161.0, "v_pre": 49.5, "v_act": 54.0},
    {"id": 2, "nom": "Mahagi",    "lat": 2.3022, "lon": 30.9942, "alt": 1650, "p_pre": 33.0,  "p_act": 108.0, "v_pre": 51.0, "v_act": 54.5},
    {"id": 3, "nom": "Ariwara",   "lat": 3.1369, "lon": 30.7063, "alt": 1266, "p_pre": 26.5,  "p_act": 35.0,  "v_pre": 55.0, "v_act": 60.0},
    {"id": 4, "nom": "Mongbwalu", "lat": 1.9447, "lon": 30.0386, "alt": 1191, "p_pre": 27.0,  "p_act": 40.5,  "v_pre": 45.5, "v_act": 51.0},
    {"id": 5, "nom": "Komanda",   "lat": 1.3667, "lon": 29.7631, "alt": 958,  "p_pre": 36.5,  "p_act": 46.0,  "v_pre": 46.5, "v_act": 51.0},
]

lats = ",".join(str(v["lat"]) for v in VILLES)
lons = ",".join(str(v["lon"]) for v in VILLES)
alts = ",".join(str(v["alt"]) for v in VILLES)

# 2. Téléchargement des PRÉVISIONS (72h)
url_prev = (
    f"https://open-meteo.com{lats}&longitude={lons}&elevation={alts}"
    "&daily=precipitation_sum,precipitation_hours,wind_gusts_10m_max,wind_speed_10m_max"
    "&timezone=Africa%2FLubumbashi&forecast_days=3"
)
res_prev = requests.get(url_prev).json()

lignes_prev = []
for i, data_ville in enumerate(res_prev):
    v = VILLES[i]
    d = data_ville["daily"]
    for j in range(len(d["time"])):
        pluie = d["precipitation_sum"][j]
        rafale = d["wind_gusts_10m_max"][j]
        
        if pluie >= v["p_act"] or rafale >= v["v_act"]:
            statut = "🔴 ACTIVATION (24h)"
        elif pluie >= v["p_pre"] or rafale >= v["v_pre"]:
            statut = "🟠 PRÉ-ACTIVATION (48-72h)"
        else:
            statut = "🟢 VEILLE NORMALE"
            
        lignes_prev.append({
            "Mise_a_jour": datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"),
            "Ville": v["nom"],
            "Date_Prevision": d["time"][j],
            "Pluie_mm": pluie,
            "Duree_Pluie_h": d["precipitation_hours"][j],
            "Rafales_Max_kmh": rafale,
            "Vent_Moyen_kmh": d["wind_speed_10m_max"][j],
            "Statut_Alerte_AA": statut
        })

pd.DataFrame(lignes_prev).to_csv("previsions_ituri.csv", index=False)

# 3. Mise à jour incrémentale de l'HISTORIQUE (les 30 derniers jours glissants)
fin_hist = (datetime.utcnow() - timedelta(days=5)).strftime("%Y-%m-%d")
debut_hist = (datetime.utcnow() - timedelta(days=35)).strftime("%Y-%m-%d")

url_hist = (
    f"https://open-meteo.com{lats}&longitude={lons}"
    f"&start_date={debut_hist}&end_date={fin_hist}"
    "&daily=precipitation_sum,wind_gusts_10m_max&timezone=Africa%2FLubumbashi"
)
res_hist = requests.get(url_hist).json()

lignes_hist = []
for i, data_ville in enumerate(res_hist):
    v = VILLES[i]
    d = data_ville["daily"]
    for j in range(len(d["time"])):
        lignes_hist.append({
            "Ville": v["nom"],
            "Date": d["time"][j],
            "Pluie_Observee_mm": d["precipitation_sum"][j],
            "Rafales_Observees_kmh": d["wind_gusts_10m_max"][j]
        })

pd.DataFrame(lignes_hist).to_csv("historique_recent_ituri.csv", index=False)
