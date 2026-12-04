import os
import smtplib
from email.mime.text import MIMEText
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

# Assemblage sécurisé des URLs
base_domaine = "open-meteo" + ".com"
url_prev = "https" + "://" + "ap" + "i." + base_domaine + "/v1/forecast"
url_ens  = "https" + "://" + "ensemble-ap" + "i." + base_domaine + "/v1/ensemble"

# -------------------------------------------------------------------------
# 1. PRÉVISIONS MULTI-MODÈLES (ECMWF + ICON + GFS) SUR J0, J+1, J+2
# -------------------------------------------------------------------------
params_multi = {
    "latitude": lats,
    "longitude": lons,
    "elevation": alts,
    "models": "ecmwf_ifs025,icon_seamless,gfs_seamless",
    "daily": "precipitation_sum,precipitation_hours,wind_gusts_10m_max,wind_speed_10m_max",
    "timezone": "Africa/Lubumbashi",
    "forecast_days": 3
}
r_multi = requests.get(url_prev, params=params_multi, timeout=30)
r_multi.raise_for_status()
res_multi = r_multi.json()

# -------------------------------------------------------------------------
# 2. PRÉVISION D'ENSEMBLE ECMWF (51 MEMBRES) POUR ÉVALUATION PROBABILISTE
# -------------------------------------------------------------------------
params_ens = {
    "latitude": lats,
    "longitude": lons,
    "models": "ecmwf_ifs025",
    "daily": "precipitation_sum,wind_gusts_10m_max",
    "timezone": "Africa/Lubumbashi",
    "forecast_days": 3
}
r_ens = requests.get(url_ens, params=params_ens, timeout=30)
r_ens.raise_for_status()
res_ens = r_ens.json()

maintenant_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
lignes_prev = []
lignes_eval = []
alertes_detectees = []

modeles_noms = ["ecmwf_ifs025", "icon_seamless", "gfs_seamless"]

for i, data_ville in enumerate(res_multi):
    v = VILLES[i]
    d = data_ville["daily"]
    d_ens = res_ens[i]["daily"]
    
    # Identifier les clés des 51 membres d'ensemble dans la réponse
    cles_pluie_ens = [k for k in d_ens.keys() if k.startswith("precipitation_sum_member")]
    cles_vent_ens  = [k for k in d_ens.keys() if k.startswith("wind_gusts_10m_max_member")]
    
    for j in range(len(d["time"])):
        date_p = d["time"][j]
        
        # Extraction des 3 modèles déterministes
        pluies_3m = [d.get(f"precipitation_sum_{m}", [0.0]*3)[j] or 0.0 for m in modeles_noms]
        vents_3m  = [d.get(f"wind_gusts_10m_max_{m}", [0.0]*3)[j] or 0.0 for m in modeles_noms]
        
        pluie_moy = round(sum(pluies_3m) / 3.0, 1)
        vent_moy  = round(sum(vents_3m) / 3.0, 1)
        duree_moy = round(sum([d.get(f"precipitation_hours_{m}", [0]*3)[j] or 0 for m in modeles_noms]) / 3.0, 1)
        v_moy_10m = round(sum([d.get(f"wind_speed_10m_max_{m}", [0.0]*3)[j] or 0.0 for m in modeles_noms]) / 3.0, 1)
        
        # Comptage du consensus (combien de modèles sur 3 franchissent le seuil)
        nb_act = sum(1 for p, w in zip(pluies_3m, vents_3m) if p >= v["p_act"] or w >= v["v_act"])
        nb_pre = sum(1 for p, w in zip(pluies_3m, vents_3m) if p >= v["p_pre"] or w >= v["v_pre"])
        
        # Calcul de la probabilité sur les 51 membres d'ensemble ECMWF
        nb_membres = max(len(cles_pluie_ens), 1)
        ens_act = sum(
            1 for kp, kw in zip(cles_pluie_ens, cles_vent_ens)
            if (d_ens[kp][j] or 0.0) >= v["p_act"] or (d_ens[kw][j] or 0.0) >= v["v_act"]
        )
        ens_pre = sum(
            1 for kp, kw in zip(cles_pluie_ens, cles_vent_ens)
            if (d_ens[kp][j] or 0.0) >= v["p_pre"] or (d_ens[kw][j] or 0.0) >= v["v_pre"]
        )
        prob_act_pct = round((ens_act / nb_membres) * 100, 1)
        prob_pre_pct = round((ens_pre / nb_membres) * 100, 1)
        
        # Règle de décision opérationnelle : Consensus majoritaire (>= 2 modèles sur 3)
        if nb_act >= 2:
            statut = "🔴 ACTIVATION (24h)"
            alertes_detectees.append(f"- {statut} | {v['nom']} ({date_p}) : Consensus {nb_act}/3 | Pluie moy={pluie_moy}mm, Rafales={vent_moy}km/h (Prob. Ensemble: {prob_act_pct}%)")
        elif nb_pre >= 2:
            statut = "🟠 PRÉ-ACTIVATION (48-72h)"
            alertes_detectees.append(f"- {statut} | {v['nom']} ({date_p}) : Consensus {nb_pre}/3 | Pluie moy={pluie_moy}mm, Rafales={vent_moy}km/h (Prob. Ensemble: {prob_pre_pct}%)")
        else:
            statut = "🟢 VEILLE NORMALE"
            
        # Tableau quotidien (conserve exactement les mêmes 8 colonnes pour Google Sheets / Looker Studio)
        lignes_prev.append({
            "Mise_a_jour": maintenant_utc,
            "Ville": v["nom"],
            "Date_Prevision": date_p,
            "Pluie_mm": pluie_moy,
            "Duree_Pluie_h": duree_moy,
            "Rafales_Max_kmh": vent_moy,
            "Vent_Moyen_kmh": v_moy_10m,
            "Statut_Alerte_AA": statut
        })
        
        # Archive comparative détaillée pour votre évaluation scientifique (POD / FAR / CSI)
        lignes_eval.append({
            "Run_Date": maintenant_utc[:10],
            "Ville": v["nom"],
            "Date_Cible": date_p,
            "Pluie_ECMWF": pluies_3m[0],
            "Pluie_ICON": pluies_3m[1],
            "Pluie_GFS": pluies_3m[2],
            "Vent_ECMWF": vents_3m[0],
            "Vent_ICON": vents_3m[1],
            "Vent_GFS": vents_3m[2],
            "Consensus_PreAct_sur_3": nb_pre,
            "Consensus_Act_sur_3": nb_act,
            "Prob_Ensemble_PreAct_pct": prob_pre_pct,
            "Prob_Ensemble_Act_pct": prob_act_pct,
            "Statut_Retenu": statut
        })

pd.DataFrame(lignes_prev).to_csv("previsions_ituri.csv", index=False)

# Sauvegarde cumulative dans archive_evaluation_aa.csv (ajoute chaque jour sans effacer les précédents)
df_eval_jour = pd.DataFrame(lignes_eval)
fichier_eval = "archive_evaluation_aa.csv"
if os.path.exists(fichier_eval):
    df_ancien = pd.read_csv(fichier_eval)
    df_eval_total = pd.concat([df_ancien, df_eval_jour], ignore_index=True).drop_duplicates(subset=["Run_Date", "Ville", "Date_Cible"], keep="last")
else:
    df_eval_total = df_eval_jour
df_eval_total.to_csv(fichier_eval, index=False)

# -------------------------------------------------------------------------
# 3. HISTORIQUE RÉCENT (30 DERNIERS JOURS JUSQU'À HIER / J-1)
# -------------------------------------------------------------------------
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

# -------------------------------------------------------------------------
# 4. ENVOI D'EMAIL AUTOMATIQUE SI CONSENSUS >= 2/3
# -------------------------------------------------------------------------
expediteur = os.environ.get("EMAIL_EXPEDITEUR")
mot_de_passe = os.environ.get("EMAIL_MOT_DE_PASSE")
destinataires = os.environ.get("EMAIL_DESTINATAIRES")

if alertes_detectees and expediteur and mot_de_passe and destinataires:
    corps = (
        "ALERTE ACTION ANTICIPATOIRE – PROVINCE DE L'ITURI (CONSENSUS MULTI-MODÈLES)\n\n"
        "Au moins 2 modèles météo sur 3 (ECMWF, ICON, GFS) confirment le franchissement des seuils :\n\n"
        + "\n".join(alertes_detectees) +
        "\n\nVeuillez consulter le tableau de bord et préparer l'émission du Bulletin Spécial d'Alerte."
    )
    msg = MIMEText(corps, "plain", "utf-8")
    msg["Subject"] = "⚠️ ALERTE MÉTÉO AA ITURI : Consensus Multi-Modèles confirmé"
    msg["From"] = expediteur
    msg["To"] = destinataires

    with smtplib.SMTP_SSL("smtp." + "gmail.com", 465) as serveur:
        serveur.login(expediteur, mot_de_passe)
        serveur.sendmail(expediteur, destinataires.split(","), msg.as_string())
