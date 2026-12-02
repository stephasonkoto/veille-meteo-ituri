import requests
import pandas as pd
from datetime import datetime, timezone, timedelta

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

# Assemblage protégé contre toute altération du presse-papiers
sous_domaine_prev = "ap" + "i."
base_domaine = "open-meteo" + ".com"
url_prev = "https" + "://" + sous_domaine_prev + base_domaine + "/v1/forecast"

params_prev = {
    "latitude": lats,
    "longitude": lons,
    "elevation": alts,
    "daily": "precipitation_sum,precipitation_hours,wind_gusts_10m_max,wind_speed_10m_max",
    "timezone": "Africa/Lubumbashi",
    "forecast_days": 3
}

r_prev = requests.get(url_prev, params=params_prev, timeout=30)
r_prev.raise_for_status()
res_prev = r_prev.json()

maintenant_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
lignes_prev = []

for i, data_ville in enumerate(res_prev):
    v = VILLES[i]
    d = data_ville["daily"]
    for j in range(len(d["time"])):
        pluie = d["precipitation_sum"][j] or 0.0
        rafale = d["wind_gusts_10m_max"][j] or 0.0
        
        if pluie >= v["p_act"] or rafale >= v["v_act"]:
            statut = "🔴 ACTIVATION (24h)"
        elif pluie >= v["p_pre"] or rafale >= v["v_pre"]:
            statut = "🟠 PRÉ-ACTIVATION (48-72h)"
        else:
            statut = "🟢 VEILLE NORMALE"
            
        lignes_prev.append({
            "Mise_a_jour": maintenant_utc,
            "Ville": v["nom"],
            "Date_Prevision": d["time"][j],
            "Pluie_mm": pluie,
            "Duree_Pluie_h": d["precipitation_hours"][j],
            "Rafales_Max_kmh": rafale,
            "Vent_Moyen_kmh": d["wind_speed_10m_max"][j],
            "Statut_Alerte_AA": statut
        })

pd.DataFrame(lignes_prev).to_csv("previsions_ituri.csv", index=False)

# Historique récent (30 jours glissants)
fin_hist = (datetime.now(timezone.utc) - timedelta(days=5)).strftime("%Y-%m-%d")
debut_hist = (datetime.now(timezone.utc) - timedelta(days=35)).strftime("%Y-%m-%d")

sous_domaine_hist = "archive-ap" + "i."
url_hist = "https" + "://" + sous_domaine_hist + base_domaine + "/v1/archive"

# Historique récent (30 derniers jours jusqu'à HIER / J-1 via past_days=30)
params_hist = {
    "latitude": lats,
    "longitude": lons,
    "elevation": alts,
    "past_days": 30,
    "forecast_days": 0,
    "daily": "precipitation_sum,wind_gusts_10m_max",
    "timezone": "Africa/Lubumbashi"
}

r_hist = requests.get(url_prev, params=params_hist, timeout=30)
r_hist.raise_for_status()
res_hist = r_hist.json()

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

