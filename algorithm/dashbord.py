import streamlit as st
import mysql.connector
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys
import os

# Ajouter le chemin du module d'optimisation
sys.path.append(os.path.dirname(__file__))
from optimisation import OptimisateurEDT

# Configuration de la page
st.set_page_config(
    page_title="Plateforme Gestion Examens",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Style CSS personnalisé
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-box {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)


# Connexion à la base de données
@st.cache_resource
def init_connection():
    return mysql.connector.connect(
        host='localhost',
        user='root',
        password='meriem@@@2004',
        database='gestion_examen'
    )


conn = init_connection()


# Fonctions de requêtes
@st.cache_data(ttl=60)
def get_stats_globales():
    cursor = conn.cursor(dictionary=True)
    cursor.callproc('sp_stats_globales')

    results = []
    for result in cursor.stored_results():
        results.extend(result.fetchall())

    cursor.close()
    return pd.DataFrame(results)


@st.cache_data(ttl=60)
def get_examens_complets():
    query = "SELECT * FROM v_examens_complets ORDER BY date_examen, heure_debut"
    return pd.read_sql(query, conn)


@st.cache_data(ttl=60)
def get_stats_departement():
    query = "SELECT * FROM v_stats_departement ORDER BY nb_etudiants DESC"
    return pd.read_sql(query, conn)


@st.cache_data(ttl=60)
def get_conflits_actifs():
    query = "SELECT * FROM v_conflits_actifs ORDER BY severite DESC, date_detection DESC"
    return pd.read_sql(query, conn)


@st.cache_data(ttl=60)
def get_occupation_salles():
    query = "SELECT * FROM v_occupation_salles ORDER BY taux_occupation_moyen DESC"
    return pd.read_sql(query, conn)


def get_planning_etudiant(matricule):
    query = f"""
        SELECT * FROM v_planning_etudiants 
        WHERE matricule = '{matricule}'
        ORDER BY date_examen, heure_debut
    """
    return pd.read_sql(query, conn)


def get_planning_professeur(matricule):
    query = f"""
        SELECT * FROM v_planning_professeurs 
        WHERE matricule = '{matricule}'
        ORDER BY date_examen, heure_debut
    """
    return pd.read_sql(query, conn)


# Header
st.markdown('<div class="main-header">📚 Plateforme d\'Optimisation des Examens Universitaires</div>',
            unsafe_allow_html=True)

# Sidebar - Sélection du profil
st.sidebar.title("🔐 Profil Utilisateur")
profil = st.sidebar.selectbox(
    "Sélectionnez votre profil",
    ["Vice-Doyen / Doyen", "Administrateur Examens", "Chef de Département", "Étudiant", "Professeur"]
)

st.sidebar.markdown("---")

# ============================================
# VUE VICE-DOYEN / DOYEN
# ============================================
if profil == "Vice-Doyen / Doyen":
    st.header("📊 Vue Stratégique Globale")

    # Statistiques globales
    stats = get_stats_globales()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        etudiants = stats[stats['categorie'] == 'Étudiants']['total'].values[0]
        st.metric("👥 Étudiants", f"{etudiants:,}")

    with col2:
        professeurs = stats[stats['categorie'] == 'Professeurs']['total'].values[0]
        st.metric("👨‍🏫 Professeurs", f"{professeurs:,}")

    with col3:
        examens = stats[stats['categorie'] == 'Examens planifiés']['total'].values[0]
        st.metric("📝 Examens Planifiés", f"{examens:,}")

    with col4:
        conflits = stats[stats['categorie'] == 'Conflits actifs']['total'].values[0]
        st.metric("⚠️ Conflits Actifs", f"{conflits}", delta=f"-{conflits}" if conflits > 0 else "0")

    st.markdown("---")

    # Graphiques
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📈 Répartition par Département")
        stats_dept = get_stats_departement()

        fig = px.bar(
            stats_dept,
            x='departement',
            y='nb_etudiants',
            title='Nombre d\'étudiants par département',
            color='nb_examens_planifies',
            color_continuous_scale='Blues'
        )
        fig.update_layout(xaxis_tickangle=-45)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.subheader("🏢 Occupation des Salles")
        occupation = get_occupation_salles()

        fig = px.scatter(
            occupation,
            x='capacite',
            y='taux_occupation_moyen',
            size='nb_examens',
            color='type',
            hover_name='salle_nom',
            title='Taux d\'occupation vs Capacité',
            labels={'taux_occupation_moyen': 'Taux occupation (%)', 'capacite': 'Capacité'}
        )
        st.plotly_chart(fig, use_container_width=True)

    # Conflits par type
    st.subheader("⚠️ Analyse des Conflits")
    conflits_df = get_conflits_actifs()

    if len(conflits_df) > 0:
        col1, col2 = st.columns(2)

        with col1:
            conflits_type = conflits_df.groupby('type_conflit').size().reset_index(name='count')
            fig = px.pie(
                conflits_type,
                values='count',
                names='type_conflit',
                title='Conflits par Type'
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            conflits_sev = conflits_df.groupby('severite').size().reset_index(name='count')
            fig = px.bar(
                conflits_sev,
                x='severite',
                y='count',
                title='Conflits par Sévérité',
                color='severite',
                color_discrete_map={'error': '#dc3545', 'warning': '#ffc107', 'info': '#17a2b8'}
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.success("✅ Aucun conflit actif détecté")

# ============================================
# VUE ADMINISTRATEUR EXAMENS
# ============================================
elif profil == "Administrateur Examens":
    st.header("⚙️ Gestion et Optimisation")

    tab1, tab2, tab3 = st.tabs(["📅 Génération EDT", "🔍 Détection Conflits", "📊 Statistiques"])

    with tab1:
        st.subheader("🚀 Génération Automatique de l'EDT")

        col1, col2 = st.columns([2, 1])

        with col1:
            st.info(
                "⚠️ Cette opération va générer automatiquement un emploi du temps pour tous les modules non planifiés.")
            timeout = st.slider("Timeout (secondes)", 10, 120, 45)

        with col2:
            st.write("")
            st.write("")
            if st.button("🚀 Lancer l'Optimisation", type="primary", use_container_width=True):
                with st.spinner("Optimisation en cours..."):
                    config = {
                        'host': 'localhost',
                        'user': 'root',
                        'password': 'meriem@@@2004',
                        'database': 'gestion_examen'
                    }

                    try:
                        optimiseur = OptimisateurEDT(config)
                        resultats = optimiseur.optimiser(timeout=timeout)
                        optimiseur.fermer()

                        st.success("✅ Optimisation terminée avec succès!")

                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Examens créés", resultats['examens_crees'])
                        with col2:
                            st.metric("Temps", f"{resultats['temps_execution']:.2f}s")
                        with col3:
                            st.metric("Taux réussite", f"{resultats['taux_reussite']:.1f}%")

                        st.cache_data.clear()

                    except Exception as e:
                        st.error(f"❌ Erreur: {e}")

        st.markdown("---")

        # Liste des examens planifiés
        st.subheader("📋 Examens Planifiés")
        examens = get_examens_complets()

        if len(examens) > 0:
            # Filtres
            col1, col2, col3 = st.columns(3)
            with col1:
                dept_filter = st.multiselect(
                    "Département",
                    options=examens['departement_nom'].unique(),
                    default=None
                )
            with col2:
                date_filter = st.date_input("Date", value=None)
            with col3:
                statut_filter = st.multiselect(
                    "Statut",
                    options=examens['statut_examen'].unique(),
                    default=None
                )

            # Appliquer les filtres
            filtered_examens = examens.copy()
            if dept_filter:
                filtered_examens = filtered_examens[filtered_examens['departement_nom'].isin(dept_filter)]
            if date_filter:
                filtered_examens = filtered_examens[filtered_examens['date_examen'] == pd.Timestamp(date_filter)]
            if statut_filter:
                filtered_examens = filtered_examens[filtered_examens['statut_examen'].isin(statut_filter)]

            st.dataframe(
                filtered_examens[[
                    'date_examen', 'heure_debut', 'module_nom',
                    'formation_nom', 'salle_nom', 'nb_inscrits',
                    'capacite_salle', 'taux_occupation', 'nb_surveillants'
                ]],
                use_container_width=True,
                hide_index=True
            )
        else:
            st.warning("⚠️ Aucun examen planifié pour le moment")

    with tab2:
        st.subheader("🔍 Détection et Résolution des Conflits")

        if st.button("🔄 Rafraîchir la Détection", type="primary"):
            with st.spinner("Détection des conflits..."):
                cursor = conn.cursor()
                cursor.callproc('sp_verifier_tous_conflits')
                conn.commit()
                cursor.close()
                st.cache_data.clear()
                st.success("✅ Détection terminée")

        conflits = get_conflits_actifs()

        if len(conflits) > 0:
            # Filtres de sévérité
            severite = st.radio(
                "Filtrer par sévérité",
                ["Tous", "error", "warning", "info"],
                horizontal=True
            )

            if severite != "Tous":
                conflits = conflits[conflits['severite'] == severite]

            for _, conflit in conflits.iterrows():
                if conflit['severite'] == 'error':
                    st.markdown(f"""
                    <div class="error-box">
                        <strong>🔴 {conflit['type_conflit']}</strong><br>
                        {conflit['description']}<br>
                        <small>Détecté le: {conflit['date_detection']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                elif conflit['severite'] == 'warning':
                    st.markdown(f"""
                    <div class="warning-box">
                        <strong>🟡 {conflit['type_conflit']}</strong><br>
                        {conflit['description']}<br>
                        <small>Détecté le: {conflit['date_detection']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="success-box">
                        <strong>🔵 {conflit['type_conflit']}</strong><br>
                        {conflit['description']}<br>
                        <small>Détecté le: {conflit['date_detection']}</small>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.success("✅ Aucun conflit détecté!")

    with tab3:
        st.subheader("📊 Statistiques Détaillées")

        col1, col2 = st.columns(2)

        with col1:
            stats_dept = get_stats_departement()
            st.dataframe(stats_dept, use_container_width=True, hide_index=True)

        with col2:
            occupation = get_occupation_salles()
            st.dataframe(occupation, use_container_width=True, hide_index=True)

# ============================================
# VUE CHEF DE DÉPARTEMENT
# ============================================
elif profil == "Chef de Département":
    st.header("🏛️ Gestion Départementale")

    # Sélection du département
    stats_dept = get_stats_departement()
    departement = st.selectbox(
        "Sélectionnez votre département",
        options=stats_dept['departement'].tolist()
    )

    # Stats du département
    dept_info = stats_dept[stats_dept['departement'] == departement].iloc[0]

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("👥 Étudiants", f"{dept_info['nb_etudiants']:,}")
    with col2:
        st.metric("👨‍🏫 Professeurs", f"{dept_info['nb_professeurs']:,}")
    with col3:
        st.metric("📚 Formations", f"{dept_info['nb_formations']}")
    with col4:
        st.metric("📝 Examens", f"{dept_info['nb_examens_planifies']}")

    st.markdown("---")

    # Examens du département
    st.subheader(f"📅 Planning des Examens - {departement}")
    examens = get_examens_complets()
    examens_dept = examens[examens['departement_nom'] == departement]

    if len(examens_dept) > 0:
        # Calendrier
        fig = px.timeline(
            examens_dept,
            x_start='date_examen',
            x_end='date_examen',
            y='formation_nom',
            color='statut_examen',
            hover_data=['module_nom', 'salle_nom', 'nb_inscrits'],
            title=f'Calendrier des Examens - {departement}'
        )
        st.plotly_chart(fig, use_container_width=True)

        # Table détaillée
        st.dataframe(
            examens_dept[[
                'date_examen', 'heure_debut', 'module_nom',
                'formation_nom', 'salle_nom', 'nb_inscrits', 'taux_occupation'
            ]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("ℹ️ Aucun examen planifié pour ce département")

# ============================================
# VUE ÉTUDIANT
# ============================================
elif profil == "Étudiant":
    st.header("👨‍🎓 Mon Planning d'Examens")

    matricule = st.text_input("Entrez votre matricule", placeholder="Ex: ETU0120240001")

    if matricule:
        planning = get_planning_etudiant(matricule)

        if len(planning) > 0:
            etudiant_info = planning.iloc[0]

            st.info(
                f"**{etudiant_info['prenom']} {etudiant_info['nom']}** - {etudiant_info['formation']} ({etudiant_info['departement']})")

            st.markdown("---")

            # Affichage du planning
            for _, exam in planning.iterrows():
                col1, col2 = st.columns([1, 3])

                with col1:
                    st.markdown(f"""
                    ### 📅 {exam['date_examen'].strftime('%d/%m/%Y')}
                    **⏰ {exam['heure_debut']}**
                    """)

                with col2:
                    st.markdown(f"""
                    <div style="background: #f0f2f6; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                        <h4 style="margin: 0;">{exam['module_nom']}</h4>
                        <p style="margin: 0.5rem 0 0 0;">
                            📍 <strong>{exam['salle_nom']}</strong> ({exam['code_salle']})<br>
                            ⏱️ Durée: {exam['heure_debut']} - {exam['heure_fin']}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.warning("⚠️ Aucun examen planifié pour ce matricule")

# ============================================
# VUE PROFESSEUR
# ============================================
elif profil == "Professeur":
    st.header("👨‍🏫 Mes Surveillances")

    matricule = st.text_input("Entrez votre matricule", placeholder="Ex: PROF01001")

    if matricule:
        planning = get_planning_professeur(matricule)

        if len(planning) > 0:
            prof_info = planning.iloc[0]

            st.info(f"**{prof_info['prenom']} {prof_info['nom']}** - Département de {prof_info['departement']}")

            # Stats
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📅 Surveillances", len(planning))
            with col2:
                nb_responsable = len(planning[planning['role'] == 'responsable'])
                st.metric("👔 En tant que responsable", nb_responsable)
            with col3:
                total_heures = planning['heures_creditees'].sum()
                st.metric("⏰ Heures créditées", f"{total_heures:.1f}h")

            st.markdown("---")

            # Planning
            st.subheader("📋 Planning des Surveillances")

            for _, surv in planning.iterrows():
                role_icon = "👔" if surv['role'] == 'responsable' else "👁️"

                st.markdown(f"""
                <div style="background: {'#e7f3ff' if surv['role'] == 'responsable' else '#f0f2f6'}; 
                            padding: 1rem; border-radius: 8px; margin-bottom: 1rem;
                            border-left: 4px solid {'#1f77b4' if surv['role'] == 'responsable' else '#95a5a6'};">
                    <strong>{role_icon} {surv['role'].upper()}</strong> - {surv['date_examen'].strftime('%d/%m/%Y')}<br>
                    📚 <strong>{surv['module_nom']}</strong><br>
                    ⏰ {surv['heure_debut']} - {surv['heure_fin']}<br>
                    📍 {surv['salle_nom']}<br>
                    💰 {surv['heures_creditees']}h créditées
                </div>
                """, unsafe_allow_html=True)
        else:
            st.warning("⚠️ Aucune surveillance planifiée pour ce matricule")

# Footer
st.sidebar.markdown("---")
st.sidebar.markdown("### 📌 Informations")
st.sidebar.info("""
**Plateforme d'Optimisation des Examens**

Version 1.0  
Développé pour la gestion automatisée des emplois du temps d'examens universitaires.

[Documentation](#) | [Support](#)
""")