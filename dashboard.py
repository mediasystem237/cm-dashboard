"""
DASHBOARD COMMUNITY MANAGER - Les Épices du Mboa
Version avec emojis compatibles encodage
"""

import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import datetime, timedelta
import io

st.set_page_config(page_title="Dashboard CM - Épices du Mboa", layout="wide")

# ----------------------- CONFIGURATION RÉSEAUX SOCIAUX -----------------------
PLATEFORMES_SOCIALES = {
    "Instagram Feed": "📱",
    "Instagram Stories": "🌟", 
    "Facebook": "👍",
    "LinkedIn": "💼",
    "TikTok": "🎵",
    "Twitter": "🐦"
}

TEMPLATES_POSTS = {
    "pre_event": {
        "J-14": "🔥 Ça approche! Dans 14 jours: {event_name}!\n📅 {date}\n📍 {location}\nPréparez-vous à découvrir nos épices authentiques 🌶️\n\n{hashtags}",
        "J-7": "📣 Plus que 7 jours! {event_name}\n📅 {date}\n📍 {location}\nOn a hâte de vous y retrouver! ✨\n\n{hashtags}",
        "J-3": "⏰ DANS 3 JOURS! {event_name}\n📅 {date}\n📍 {location}\nPréparez vos papilles! 👌\n\n{hashtags}",
        "J-1": "🚀 C'EST DEMAIN! {event_name}\n📅 {date}\n📍 {location}\nDernière ligne droite! 🎯\n\n{hashtags}"
    },
    "day_of": {
        "Matin": "🎉 C'EST AUJOURD'HUI! {event_name}\n📅 {date}\n📍 {location}\nVenez nous voir dès maintenant! 👋\n\n{hashtags}",
        "Midi": "👋 On est là! {event_name}\n📍 {location}\nVenez dire bonjour et déguster! 🌶️\n\n{hashtags}",
        "Soir": "✨ Dernières heures! {event_name}\n📍 {location}\nIl est encore temps de passer! ⏳\n\n{hashtags}"
    },
    "post_event": {
        "J+1": "🙏 MERCI! {event_name} était incroyable!\nMerci à tous ceux qui sont passés 💫\nRevivez l'événement en stories! 📸\n\n{hashtags}",
        "J+3": "📸 Retour en images sur {event_name}!\nQuels beaux moments partagés! ❤️\n\n{hashtags}",
        "J+7": "💫 Les meilleurs moments de {event_name}!\nMerci encore pour votre énergie! ✨\n\n{hashtags}"
    }
}

HASHTAGS = "#EpicesDuMboa #SaveursAfrique #EpicerieFine #Montreal #Quebec"

# ----------------------- DONNÉES EXEMPLE -----------------------
EVENEMENTS_EXEMPLE = [
    {"Evenement": "Salon BENEFIQ", "Date Debut": "2025-11-05", "Date Fin": "2025-11-06", 
     "Lieu": "Palais des Congres", "Type": "Salon", "Statut": "Confirme", "Description": "Salon des bien-etre et alimentation healthy"},
    {"Evenement": "Degustation IGA Deschenes", "Date Debut": "2025-11-08", "Date Fin": "2025-11-08", 
     "Lieu": "IGA Deschenes", "Type": "Degustation", "Statut": "Confirme", "Description": "Degustation produits en magasin"},
    {"Evenement": "Salon Restaurateurs Quebec", "Date Debut": "2025-11-11", "Date Fin": "2025-11-11", 
     "Lieu": "Quai 30 Quebec", "Type": "B2B", "Statut": "Confirme", "Description": "Rencontre professionnels restauration"},
    {"Evenement": "Salon Femme Montreal", "Date Debut": "2025-11-15", "Date Fin": "2025-11-16", 
     "Lieu": "Place Bonaventure", "Type": "Salon", "Statut": "En attente", "Description": "Salon dedie aux femmes entrepreneures"},
    {"Evenement": "Marche Noel Levis", "Date Debut": "2025-11-22", "Date Fin": "2025-11-23", 
     "Lieu": "Centre ville Levis", "Type": "Marche", "Statut": "Confirme", "Description": "Marche de Noel artisanal"},
]

# ----------------------- FONCTIONS COMMUNITY MANAGER -----------------------
def generer_posts_evenement(evenement):
    """Genere le planning de posts pour un evenement"""
    posts = []
    date_debut = evenement["Date Debut"]
    
    # Strategie de communication
    strategie = [
        (-14, "pre_event", "J-14", "Teaser 2 semaines avant"),
        (-7, "pre_event", "J-7", "Teaser 1 semaine avant"),
        (-3, "pre_event", "J-3", "Rappel 3 jours avant"), 
        (-1, "pre_event", "J-1", "Dernier rappel"),
        (0, "day_of", "Matin", "Announce jour J matin"),
        (0, "day_of", "Midi", "Live sur place"),
        (0, "day_of", "Soir", "Derniere chance"),
        (1, "post_event", "J+1", "Remerciements"),
        (3, "post_event", "J+3", "Retour en images"),
        (7, "post_event", "J+7", "Best of")
    ]
    
    for decalage, phase, timing, description in strategie:
        date_post = date_debut + timedelta(days=decalage)
        
        for plateforme, emoji in PLATEFORMES_SOCIALES.items():
            # Contenu selon le template
            if phase in TEMPLATES_POSTS and timing in TEMPLATES_POSTS[phase]:
                contenu = TEMPLATES_POSTS[phase][timing].format(
                    event_name=evenement["Evenement"],
                    date=date_debut.strftime("%d/%m/%Y"),
                    location=evenement["Lieu"],
                    hashtags=HASHTAGS
                )
            else:
                contenu = f"{emoji} {evenement['Evenement']} - {description}\n📅 {date_debut.strftime('%d/%m/%Y')}\n📍 {evenement['Lieu']}\n\n{HASHTAGS}"
            
            posts.append({
                "Evenement": evenement["Evenement"],
                "Plateforme": plateforme,
                "Date Publication": date_post,
                "Phase": phase,
                "Timing": timing,
                "Description": description,
                "Contenu": contenu,
                "Statut": "Planifie",
                "Emoji": emoji
            })
    
    return posts

# ----------------------- INITIALISATION -----------------------
if "df_evenements" not in st.session_state:
    df = pd.DataFrame(EVENEMENTS_EXEMPLE)
    df['Date Debut'] = pd.to_datetime(df['Date Debut'])
    df['Date Fin'] = pd.to_datetime(df['Date Fin'])
    st.session_state.df_evenements = df

if "df_posts" not in st.session_state:
    posts = []
    for _, event in st.session_state.df_evenements.iterrows():
        posts.extend(generer_posts_evenement(event))
    st.session_state.df_posts = pd.DataFrame(posts)

# ----------------------- INTERFACE -----------------------
st.title("📱 DASHBOARD COMMUNITY MANAGER")
st.markdown("**Les Epices du Mboa** - Gestion des evenements et planning reseaux sociaux")

# Metriques rapides
col_met1, col_met2, col_met3, col_met4 = st.columns(4)
with col_met1:
    st.metric("Evenements", len(st.session_state.df_evenements))
with col_met2:
    st.metric("Posts Planifies", len(st.session_state.df_posts))
with col_met3:
    st.metric("Plateformes", len(PLATEFORMES_SOCIALES))
with col_met4:
    prochain_event = st.session_state.df_evenements[st.session_state.df_evenements['Date Debut'] >= datetime.now()]
    if not prochain_event.empty:
        st.metric("Prochain Evenement", prochain_event.iloc[0]['Evenement'])

# ----------------------- ONGLETS PRINCIPAUX -----------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🗓️ CALENDRIER EVENEMENTS", 
    "📱 PLANNING POSTS", 
    "✍️ CREATION CONTENU", 
    "📤 EXPORT"
])

# ----------------------- TAB 1 : CALENDRIER EVENEMENTS -----------------------
with tab1:
    st.header("🗓️ CALENDRIER DES EVENEMENTS")
    
    col_cal1, col_cal2 = st.columns([2, 1])
    
    with col_cal1:
        # Timeline graphique
        df_timeline = st.session_state.df_evenements.copy()
        df_timeline['Date Debut'] = pd.to_datetime(df_timeline['Date Debut'])
        df_timeline['Date Fin'] = pd.to_datetime(df_timeline['Date Fin']) + pd.Timedelta(days=1)
        
        if not df_timeline.empty:
            fig = px.timeline(
                df_timeline, 
                x_start="Date Debut", 
                x_end="Date Fin", 
                y="Evenement",
                color="Type",
                hover_data=["Lieu", "Statut", "Description"],
                title="Timeline des Evenements"
            )
            fig.update_yaxes(autorange="reversed")
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    with col_cal2:
        # Prochains evenements
        st.subheader("📅 Prochains Evenements")
        evenements_futurs = st.session_state.df_evenements[
            st.session_state.df_evenements['Date Debut'] >= datetime.now()
        ].sort_values('Date Debut')
        
        for _, event in evenements_futurs.head(5).iterrows():
            with st.container():
                st.write(f"**{event['Evenement']}**")
                st.write(f"📅 {event['Date Debut'].strftime('%d/%m/%Y')}")
                st.write(f"📍 {event['Lieu']}")
                st.write(f"🏷️ {event['Type']} • {event['Statut']}")
                st.divider()
    
    # Editeur des evenements
    st.subheader("✏️ GESTION DES EVENEMENTS")
    
    edited_events = st.data_editor(
        st.session_state.df_evenements,
        column_config={
            "Evenement": st.column_config.TextColumn("Evenement", required=True),
            "Date Debut": st.column_config.DateColumn("Date Debut"),
            "Date Fin": st.column_config.DateColumn("Date Fin"),
            "Lieu": st.column_config.TextColumn("Lieu"),
            "Type": st.column_config.SelectboxColumn("Type", options=["Salon", "Degustation", "B2B", "Marche", "Autre"]),
            "Statut": st.column_config.SelectboxColumn("Statut", options=["Confirme", "En attente", "Annule"]),
            "Description": st.column_config.TextColumn("Description", width="large")
        },
        use_container_width=True,
        num_rows="dynamic",
        key="events_editor"
    )
    
    if st.button("💾 Sauvegarder Evenements", key="save_events"):
        st.session_state.df_evenements = edited_events
        # Regenerer les posts
        posts = []
        for _, event in st.session_state.df_evenements.iterrows():
            posts.extend(generer_posts_evenement(event))
        st.session_state.df_posts = pd.DataFrame(posts)
        st.success("Evenements sauvegardes et posts regeneres!")

# ----------------------- TAB 2 : PLANNING POSTS -----------------------
with tab2:
    st.header("📱 PLANNING DES POSTS RESEAUX SOCIAUX")
    
    # Filtres
    col_filt1, col_filt2, col_filt3 = st.columns(3)
    with col_filt1:
        plateforme_filter = st.multiselect("Plateforme", options=st.session_state.df_posts['Plateforme'].unique())
    with col_filt2:
        evenement_filter = st.multiselect("Evenement", options=st.session_state.df_posts['Evenement'].unique())
    with col_filt3:
        phase_filter = st.multiselect("Phase", options=st.session_state.df_posts['Phase'].unique())
    
    # Application filtres
    df_posts_filtre = st.session_state.df_posts.copy()
    if plateforme_filter:
        df_posts_filtre = df_posts_filtre[df_posts_filtre['Plateforme'].isin(plateforme_filter)]
    if evenement_filter:
        df_posts_filtre = df_posts_filtre[df_posts_filtre['Evenement'].isin(evenement_filter)]
    if phase_filter:
        df_posts_filtre = df_posts_filtre[df_posts_filtre['Phase'].isin(phase_filter)]
    
    # Vue calendrier des posts
    st.subheader("📅 Calendrier de Publication")
    
    posts_calendar = st.data_editor(
        df_posts_filtre[['Date Publication', 'Plateforme', 'Evenement', 'Phase', 'Timing', 'Contenu', 'Statut']],
        column_config={
            "Date Publication": st.column_config.DateColumn("Date", width="small"),
            "Plateforme": st.column_config.SelectboxColumn("Plateforme", options=list(PLATEFORMES_SOCIALES.keys())),
            "Phase": st.column_config.SelectboxColumn("Phase", options=["pre_event", "day_of", "post_event"]),
            "Timing": st.column_config.TextColumn("Timing"),
            "Contenu": st.column_config.TextColumn("Contenu", width="large"),
            "Statut": st.column_config.SelectboxColumn("Statut", options=["Planifie", "Publie", "Annule", "En attente"])
        },
        use_container_width=True,
        height=500
    )
    
    # Graphique de planning
    st.subheader("📊 Vue d'ensemble du Planning")
    
    planning_summary = df_posts_filtre.groupby(['Date Publication', 'Plateforme']).size().reset_index(name='Nombre de Posts')
    if not planning_summary.empty:
        fig_planning = px.line(
            planning_summary, 
            x='Date Publication', 
            y='Nombre de Posts',
            color='Plateforme',
            title="Volume de Posts par Jour et Plateforme"
        )
        st.plotly_chart(fig_planning, use_container_width=True)

# ----------------------- TAB 3 : CREATION CONTENU -----------------------
with tab3:
    st.header("✍️ CREATION DE CONTENU")
    
    col_crea1, col_crea2 = st.columns(2)
    
    with col_crea1:
        st.subheader("🪄 Generateur de Posts")
        
        evenement_sel = st.selectbox("Evenement", options=st.session_state.df_evenements['Evenement'].unique())
        plateforme_sel = st.selectbox("Plateforme", options=list(PLATEFORMES_SOCIALES.keys()))
        type_contenu = st.selectbox("Type de contenu", ["pre_event", "day_of", "post_event"])
        timing_sel = st.selectbox("Timing", options=["J-14", "J-7", "J-3", "J-1", "Matin", "Midi", "Soir", "J+1", "J+3", "J+7"])
        
        if st.button("✨ Generer Post"):
            event_data = st.session_state.df_evenements[
                st.session_state.df_evenements['Evenement'] == evenement_sel
            ].iloc[0]
            
            if type_contenu in TEMPLATES_POSTS and timing_sel in TEMPLATES_POSTS[type_contenu]:
                contenu_genere = TEMPLATES_POSTS[type_contenu][timing_sel].format(
                    event_name=event_data["Evenement"],
                    date=event_data["Date Debut"].strftime("%d/%m/%Y"),
                    location=event_data["Lieu"],
                    hashtags=HASHTAGS
                )
            else:
                contenu_genere = f"{PLATEFORMES_SOCIALES[plateforme_sel]} {event_data['Evenement']}\n📅 {event_data['Date Debut'].strftime('%d/%m/%Y')}\n📍 {event_data['Lieu']}\n\n{HASHTAGS}"
            
            st.text_area("Contenu genere", contenu_genere, height=200)
    
    with col_crea2:
        st.subheader("📋 Bibliotheque de Contenu")
        
        st.markdown("**Templates disponibles:**")
        for phase, templates in TEMPLATES_POSTS.items():
            with st.expander(f"📁 {phase.upper()}"):
                for timing, template in templates.items():
                    st.write(f"**{timing}:**")
                    st.code(template, language=None)
        
        st.markdown("**Hashtags recommandes:**")
        st.code(HASHTAGS, language=None)

# ----------------------- TAB 4 : EXPORT -----------------------
with tab4:
    st.header("📤 EXPORT DU PLANNING")
    
    col_exp1, col_exp2 = st.columns(2)
    
    with col_exp1:
        st.subheader("📄 Export Posts")
        
        # Export CSV
        csv_posts = st.session_state.df_posts.to_csv(index=False).encode('utf-8')
        st.download_button(
            "💾 Telecharger Posts (CSV)",
            data=csv_posts,
            file_name="planning_posts_epices_mboa.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        # Export Excel avec onglets
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            st.session_state.df_evenements.to_excel(writer, sheet_name='Evenements', index=False)
            st.session_state.df_posts.to_excel(writer, sheet_name='Posts', index=False)
        
        st.download_button(
            "📊 Telecharger Planning Complet (Excel)",
            data=excel_buffer.getvalue(),
            file_name="planning_complet_epices_mboa.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
    
    with col_exp2:
        st.subheader("📅 Export Calendrier")
        
        st.info("""
        **Formats d'export disponibles:**
        - CSV : Pour analyse donnees
        - Excel : Planning complet
        """)

# ----------------------- PIED DE PAGE -----------------------
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666;'>
    <strong>Dashboard Community Manager</strong> - Les Epices du Mboa • 
    Gestion Evenements • Planning Reseaux Sociaux • Creation Contenu
</div>
""", unsafe_allow_html=True)