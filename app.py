import streamlit as st
import pandas as pd
import os
import re
from datetime import datetime

st.set_page_config(page_title="Ultra-Coach 70K", layout="wide", page_icon="🏔️")

# --- CONFIGURATION DE L'OBJECTIF ---
OBJ_KM = 70
OBJ_DPLUS = 7000
OBJ_TEMPS = "14h30"

def appliquer_substitution(df, message):
    text = message.lower()
    indices_futurs = df[df['Statut'] == 'En attente'].index
    if indices_futurs.empty: return df, "Plan terminé !"
    
    idx = indices_futurs[0]
    # Remplacement de la séance
    df.at[idx, 'Statut'] = "✅ FAIT"
    df.at[idx, 'Séance'] = f"RÉALISÉ : {message}"
    
    # Adaptation du lendemain (Récupération)
    if len(indices_futurs) > 1:
        idx_suiv = indices_futurs[1]
        df.at[idx_suiv, 'Séance'] = "📉 ADAPTATION : " + df.at[idx_suiv, 'Séance']
        df.at[idx_suiv, 'Note'] = "Volume réduit suite à la séance précédente."
        
    return df, f"Séance du {df.at[idx, 'Jour']} enregistrée. Lendemain adapté."

# --- GÉNÉRATION DU PLAN INITIAL ---
if 'db' not in st.session_state:
    data = []
    for s in range(1, 28):
        v = 0.6 + (s * 0.02) # Progression
        for j in ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]:
            sport, seance, nutri = "Repos", "Repos complet", "Eau"
            if j == "Mardi": 
                sport, seance = "Trail", f"Qualité : 1h + {int(6+s/4)}x30'' côte"
                nutri = "Shake PRO"
            elif j == "Mercredi": 
                sport, seance = "Vélo/HT", "1h00 Zone 2"
                nutri = "Eau"
            elif j == "Jeudi": 
                sport, seance = "Power Hike", "5x5' Montée Z3 (Bâtons)"
                nutri = "500ml Nduranz"
            elif j == "Vendredi":
                sport, seance = "Marche D+", "1h00 Z1 (Pré-fatigue)"
                nutri = "Eau"
            elif j == "Samedi":
                sport, seance = "Trail Long", f"{round(2.5 + s*0.2, 1)}h / {int(800 + s*150)}m D+"
                nutri = "Nduranz 90 + SIS"
            elif j == "Dimanche":
                sport, seance = "Récup Active", "1h30 Vélo ou Ski Alpi"
                nutri = "Vichy Célestins"
                
            data.append({"Sem": f"S{s}", "Jour": j, "Sport": sport, "Séance": seance, "Nutri": nutri, "Statut": "En attente", "Note": ""})
    st.session_state.db = pd.DataFrame(data)

# --- INTERFACE APP ---
st.title(f"🏔️ Coach 70K - {OBJ_TEMPS}")
st.write(f"Cible : {OBJ_KM}km | {OBJ_DPLUS}m D+")

# Zone d'interaction
with st.expander("📝 Rapporter ma séance"):
    msg = st.text_input("Qu'as-tu fait aujourd'hui ?")
    if st.button("Valider & Adapter"):
        new_df, fb = appliquer_substitution(st.session_state.db, msg)
        st.session_state.db = new_df
        st.success(fb)

# Affichage du planning
sem = st.selectbox("Semaine", st.session_state.db['Sem'].unique(), index=0)
st.data_editor(
    st.session_state.db[st.session_state.db['Sem'] == sem],
    column_config={"Séance": st.column_config.TextColumn("Détail", width="large")},
    use_container_width=True, hide_index=True
)