import mysql.connector
import random
from faker import Faker
from datetime import date, datetime, timedelta
import json

# Initialisation
fake = Faker('fr_FR')
Faker.seed(42)
random.seed(42)

# Configuration de la base de données
config = {
    'host': 'localhost',
    'user': 'root',  # À adapter
    'password': 'meriem@@@2004',  # À adapter
    'database': 'gestion_examen'
}


def connect_db():
    """Établir la connexion à MySQL"""
    try:
        conn = mysql.connector.connect(**config)
        print("✅ Connexion à MySQL établie")
        return conn
    except mysql.connector.Error as err:
        print(f"❌ Erreur de connexion: {err}")
        return None


# ============================================
# 1. DONNÉES DE BASE (Départements, Formations)
# ============================================

departements_data = [
    {"id": 1, "nom": "Informatique"},
    {"id": 2, "nom": "Mathématiques"},
    {"id": 3, "nom": "Physique"},
    {"id": 4, "nom": "Chimie"},
    {"id": 5, "nom": "Biologie"},
    {"id": 6, "nom": "Sciences Économiques"},
    {"id": 7, "nom": "Droit"}
]

formations_data = [
    # Informatique (6 formations)
    {"id": 1, "nom": "Licence Informatique", "dept_id": 1, "nb_modules": 8},
    {"id": 2, "nom": "Master Data Science", "dept_id": 1, "nb_modules": 9},
    {"id": 3, "nom": "Master Cybersécurité", "dept_id": 1, "nb_modules": 8},
    {"id": 4, "nom": "Licence MIAGE", "dept_id": 1, "nb_modules": 7},
    {"id": 5, "nom": "Master Intelligence Artificielle", "dept_id": 1, "nb_modules": 9},
    {"id": 6, "nom": "Licence Web", "dept_id": 1, "nb_modules": 6},

    # Mathématiques (5 formations)
    {"id": 7, "nom": "Licence Mathématiques", "dept_id": 2, "nb_modules": 7},
    {"id": 8, "nom": "Master Mathématiques Appliquées", "dept_id": 2, "nb_modules": 8},
    {"id": 9, "nom": "Master Statistiques", "dept_id": 2, "nb_modules": 8},
    {"id": 10, "nom": "Licence Math-Info", "dept_id": 2, "nb_modules": 7},
    {"id": 11, "nom": "Master Recherche Opérationnelle", "dept_id": 2, "nb_modules": 9},

    # Physique (4 formations)
    {"id": 12, "nom": "Licence Physique", "dept_id": 3, "nb_modules": 7},
    {"id": 13, "nom": "Master Physique Quantique", "dept_id": 3, "nb_modules": 8},
    {"id": 14, "nom": "Master Physique des Matériaux", "dept_id": 3, "nb_modules": 8},
    {"id": 15, "nom": "Licence Physique-Chimie", "dept_id": 3, "nb_modules": 6},

    # Chimie (3 formations)
    {"id": 16, "nom": "Licence Chimie", "dept_id": 4, "nb_modules": 7},
    {"id": 17, "nom": "Master Chimie Organique", "dept_id": 4, "nb_modules": 8},
    {"id": 18, "nom": "Master Chimie Analytique", "dept_id": 4, "nb_modules": 8},

    # Biologie (4 formations)
    {"id": 19, "nom": "Licence Biologie", "dept_id": 5, "nb_modules": 7},
    {"id": 20, "nom": "Master Génétique", "dept_id": 5, "nb_modules": 8},
    {"id": 21, "nom": "Master Bio-informatique", "dept_id": 5, "nb_modules": 8},
    {"id": 22, "nom": "Licence Biochimie", "dept_id": 5, "nb_modules": 6},

    # Sciences Économiques (3 formations)
    {"id": 23, "nom": "Licence Économie", "dept_id": 6, "nb_modules": 6},
    {"id": 24, "nom": "Master Finance", "dept_id": 6, "nb_modules": 8},
    {"id": 25, "nom": "Master Économétrie", "dept_id": 6, "nb_modules": 8},

    # Droit (3 formations)
    {"id": 26, "nom": "Licence Droit", "dept_id": 7, "nb_modules": 6},
    {"id": 27, "nom": "Master Droit des Affaires", "dept_id": 7, "nb_modules": 8},
    {"id": 28, "nom": "Master Droit International", "dept_id": 7, "nb_modules": 8}
]

# Noms de modules par domaine
modules_informatique = [
    "Algorithmique", "Structures de Données", "Base de Données",
    "Réseaux", "Programmation Orientée Objet", "Systèmes d'Exploitation",
    "Intelligence Artificielle", "Développement Web", "Sécurité Informatique",
    "Big Data", "Cloud Computing", "DevOps"
]

modules_mathematiques = [
    "Algèbre Linéaire", "Analyse Réelle", "Probabilités",
    "Statistiques", "Equations Différentielles", "Topologie",
    "Recherche Opérationnelle", "Théorie des Graphes", "Cryptographie"
]

modules_physique = [
    "Mécanique Classique", "Électromagnétisme", "Physique Quantique",
    "Thermodynamique", "Optique", "Physique des Matériaux",
    "Astrophysique", "Physique Nucléaire"
]

modules_chimie = [
    "Chimie Organique", "Chimie Inorganique", "Chimie Analytique",
    "Thermodynamique Chimique", "Cinétique Chimique", "Chimie des Matériaux",
    "Spectroscopie", "Chimie Quantique"
]

modules_biologie = [
    "Biologie Cellulaire", "Génétique", "Biochimie",
    "Microbiologie", "Écologie", "Physiologie Animale",
    "Biologie Moléculaire", "Évolution"
]

modules_economie = [
    "Microéconomie", "Macroéconomie", "Économétrie",
    "Finance", "Économie Internationale", "Théorie des Jeux",
    "Économie du Développement", "Économie Publique"
]

modules_droit = [
    "Droit Civil", "Droit Pénal", "Droit Constitutionnel",
    "Droit des Affaires", "Droit International", "Droit du Travail",
    "Droit Administratif", "Droit Fiscal"
]


# ============================================
# FONCTIONS DE GÉNÉRATION
# ============================================

def generate_modules():
    """Génère les modules pour toutes les formations"""
    global module_id_counter
    modules = []
    module_id_counter = 1

    for formation in formations_data:
        dept_id = formation["dept_id"]
        nb_modules = formation["nb_modules"]

        # Sélectionner la liste de modules selon le département
        if dept_id == 1:
            module_list = modules_informatique
        elif dept_id == 2:
            module_list = modules_mathematiques
        elif dept_id == 3:
            module_list = modules_physique
        elif dept_id == 4:
            module_list = modules_chimie
        elif dept_id == 5:
            module_list = modules_biologie
        elif dept_id == 6:
            module_list = modules_economie
        elif dept_id == 7:
            module_list = modules_droit
        else:
            module_list = ["Module Générique"]

        # Créer les modules pour cette formation
        for i in range(nb_modules):
            module_name = f"{module_list[i % len(module_list)]} {formation['nom'].split()[0]}"
            code_module = f"{'INF' if dept_id == 1 else 'MAT' if dept_id == 2 else 'PHY' if dept_id == 3 else 'CHI' if dept_id == 4 else 'BIO' if dept_id == 5 else 'ECO' if dept_id == 6 else 'DRO'}{formation['id']:02d}M{i + 1:02d}"

            module = {
                "id": module_id_counter,
                "nom": module_name,
                "code_module": code_module,
                "credits": random.choice([3, 4, 5, 6]),
                "formation_id": formation["id"],
                "semestre": random.choice(["S1", "S2"]),
                "heures_cours": random.choice([24, 30, 36, 42]),
                "description": f"Module de {module_name} pour la formation {formation['nom']}"
            }
            modules.append(module)
            module_id_counter += 1

    return modules


def generate_professeurs(n=200):
    """Génère n professeurs"""
    professeurs = []
    for i in range(1, n + 1):
        dept_id = random.randint(1, 7)
        professeur = {
            "id": i,
            "matricule": f"PROF{dept_id:02d}{i:04d}",
            "nom": fake.last_name(),
            "prenom": fake.first_name(),
            "dept_id": dept_id,
            "email": f"prof.{fake.last_name().lower()}{i}@univ.fr",
            "telephone": fake.phone_number()[:20],
            "date_embauche": fake.date_between(start_date='-30y', end_date='-1y'),
            "statut": random.choice(["titulaire", "vacataire", "contractuel"])
        }
        professeurs.append(professeur)
    return professeurs


def generate_etudiants(n=13000):
    """Génère n étudiants"""
    etudiants = []
    for i in range(1, n + 1):
        formation_id = random.choice([f["id"] for f in formations_data])
        annee_entree = random.choice([2021, 2022, 2023, 2024, 2025])

        etudiant = {
            "id": i,
            "matricule": f"ETU{formation_id:02d}{annee_entree % 100:02d}{i:05d}",
            "nom": fake.last_name(),
            "prenom": fake.first_name(),
            "formation_id": formation_id,
            "annee_entree": annee_entree,
            "email": f"{fake.first_name().lower()}.{fake.last_name().lower()}{i}@etudiant.univ.fr",
            "date_inscription": fake.date_between(
                start_date=date(annee_entree, 9, 1),
                end_date=date(annee_entree, 10, 15)
            )
        }
        etudiants.append(etudiant)

        # Afficher la progression
        if i % 1000 == 0:
            print(f"  Généré {i}/{n} étudiants")

    return etudiants


def generate_lieux_examen():
    """Génère les salles et amphis"""
    lieux = []

    # Amphithéâtres (grande capacité)
    for i in range(1, 11):
        lieu = {
            "id": i,
            "code_salle": f"A{i:03d}",
            "nom": f"Amphithéâtre {i}",
            "capacite": random.choice([200, 250, 300, 350, 400]),
            "type": "amphi",
            "batiment": random.choice(["A", "B", "C"]),
            "etage": 0,
            "equipement": json.dumps({"video_projecteur": True, "micro": True, "tableau": "blanc"}),
            "is_available": random.choice([True, True, True, False])  # 75% disponibles
        }
        lieux.append(lieu)

    # Salles normales
    for i in range(11, 111):
        lieu = {
            "id": i,
            "code_salle": f"S{i - 10:03d}",
            "nom": f"Salle {i - 10}",
            "capacite": random.choice([20, 25, 30, 35, 40, 50, 60]),
            "type": "salle",
            "batiment": random.choice(["D", "E", "F", "G"]),
            "etage": random.randint(0, 3),
            "equipement": json.dumps(
                {"video_projecteur": random.choice([True, False]), "tableau": random.choice(["noir", "blanc"])}),
            "is_available": random.choice([True, True, False])  # 66% disponibles
        }
        lieux.append(lieu)

    # Laboratoires
    for i in range(111, 131):
        lieu = {
            "id": i,
            "code_salle": f"L{i - 110:03d}",
            "nom": f"Laboratoire {i - 110}",
            "capacite": random.choice([15, 20, 25]),
            "type": "labo",
            "batiment": "H",
            "etage": random.randint(0, 2),
            "equipement": json.dumps({"ordinateurs": 25, "logiciels": ["Python", "R", "Matlab"], "tableau": "blanc"}),
            "is_available": True
        }
        lieux.append(lieu)

    return lieux


def generate_inscriptions(etudiants_data, modules_data):
    """Génère les inscriptions étudiants-modules"""
    inscriptions = []
    inscription_id = 1

    print("⏳ Génération des inscriptions...")

    for etudiant in etudiants_data:
        formation_id = etudiant["formation_id"]

        # Trouver les modules de cette formation
        modules_formation = [m for m in modules_data if m["formation_id"] == formation_id]

        # Un étudiant s'inscrit à 70-100% des modules de sa formation
        nb_modules_inscrit = random.randint(
            int(len(modules_formation) * 0.7),
            len(modules_formation)
        )

        modules_selectionnes = random.sample(modules_formation, nb_modules_inscrit)

        for module in modules_selectionnes:
            # Déterminer l'année académique (basée sur l'année d'entrée)
            annee_entree = etudiant["annee_entree"]
            annee_academique = annee_entree + random.randint(0, 3)  # L1, L2, L3, M1

            # Générer une note (ou None si pas encore noté)
            if random.random() > 0.3:  # 70% ont une note
                note = round(random.uniform(8, 18), 2)
                statut = "validé" if note >= 10 else "échec"
            else:
                note = None
                statut = "inscrit"

            inscription = {
                "id": inscription_id,
                "etudiant_id": etudiant["id"],
                "module_id": module["id"],
                "annee_academique": annee_academique,
                "note": note,
                "statut": statut,
                "date_inscription": fake.date_between(
                    start_date=date(annee_academique, 9, 1),
                    end_date=date(annee_academique, 10, 31)
                ),
                "date_validation": fake.date_between(
                    start_date=date(annee_academique + 1, 1, 1),
                    end_date=date(annee_academique + 1, 2, 28)
                ) if note is not None else None
            }
            inscriptions.append(inscription)
            inscription_id += 1

        # Afficher la progression
        if etudiant["id"] % 1000 == 0:
            print(f"  Traité {etudiant['id']}/{len(etudiants_data)} étudiants")

    print(f"✅ {len(inscriptions)} inscriptions générées")
    return inscriptions


def generate_examens(modules_data, lieux_data):
    """Génère des examens planifiés"""
    examens = []

    # Période d'examen S1
    date_debut_s1 = datetime(2025, 12, 15)
    date_fin_s1 = datetime(2025, 12, 30)

    # Sélectionner 200 modules au hasard pour avoir des examens
    modules_avec_examen = random.sample(modules_data, min(200, len(modules_data)))

    print("⏳ Génération des examens...")

    for i, module in enumerate(modules_avec_examen):
        # Choisir une date aléatoire dans la période
        jours_diff = (date_fin_s1 - date_debut_s1).days
        date_examen = date_debut_s1 + timedelta(days=random.randint(0, jours_diff))

        # Choisir une salle disponible
        salle_dispo = [s for s in lieux_data if s["is_available"]]
        if not salle_dispo:
            continue

        salle = random.choice(salle_dispo)

        # Heures possibles : 8h, 10h30, 14h, 16h30
        heures_possibles = ["08:00:00", "10:30:00", "14:00:00", "16:30:00"]
        heure_debut = random.choice(heures_possibles)

        # Durées possibles : 90, 120, 180 minutes
        duree = random.choice([90, 120, 180])

        examen = {
            "id": i + 1,
            "module_id": module["id"],
            "salle_id": salle["id"],
            "date_examen": date_examen.date(),
            "heure_debut": heure_debut,
            "duree_minutes": duree,
            "periode_examen_id": 1,  # Référence à la période S1
            "statut": random.choice(["planifié", "confirmé"]),
            "date_creation": fake.date_time_between(
                start_date=datetime.now() - timedelta(days=60),
                end_date=datetime.now() - timedelta(days=7)
            )
        }
        examens.append(examen)

    print(f"✅ {len(examens)} examens générés")
    return examens


def generate_surveillants(examens_data, professeurs_data, modules_data, formations_data):
    """Génère les affectations de surveillants"""
    surveillants = []
    surveillant_id = 1

    print("⏳ Génération des surveillants...")

    for examen in examens_data:
        # Nombre de surveillants par examen (1-3)
        nb_surveillants = random.randint(1, 3)

        # Choisir des professeurs du même département que le module
        module = next((m for m in modules_data if m["id"] == examen["module_id"]), None)
        if not module:
            continue

        formation = next((f for f in formations_data if f["id"] == module["formation_id"]), None)
        if not formation:
            continue

        dept_id = formation["dept_id"]

        # Trouver les professeurs de ce département
        profs_dept = [p for p in professeurs_data if p["dept_id"] == dept_id]
        if len(profs_dept) < nb_surveillants:
            profs_dept = professeurs_data  # Fallback : tous les profs

        profs_selectionnes = random.sample(profs_dept, min(nb_surveillants, len(profs_dept)))

        for j, prof in enumerate(profs_selectionnes):
            surveillant = {
                "id": surveillant_id,
                "examen_id": examen["id"],
                "professeur_id": prof["id"],
                "role": "responsable" if j == 0 else "surveillant",
                "heures_creditees": round(random.uniform(1.5, 3.0), 1),
                "present": random.choice([True, True, False]),  # 66% présents
                "date_affectation": fake.date_time_between(
                    start_date=datetime.now() - timedelta(days=30),
                    end_date=datetime.now()
                )
            }
            surveillants.append(surveillant)
            surveillant_id += 1

    print(f"✅ {len(surveillants)} surveillants générés")
    return surveillants


# ============================================
# FONCTION D'INSERTION (CORRIGÉE)
# ============================================

def insert_data(conn, departements_data, formations_data, modules_data, professeurs_data,
                lieux_data, etudiants_data, inscriptions_data, examens_data, surveillants_data):
    """Insère toutes les données dans la base"""
    cursor = conn.cursor()

    try:
        print("\n" + "=" * 50)
        print("INSERTION DES DONNÉES DANS MySQL")
        print("=" * 50)

        # DÉSACTIVER LES CONTRAINTES TEMPORAIREMENT
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

        # 1. Insertion des départements (AVEC IGNORE POUR LES DOUBLONS)
        print("📂 Insertion des départements...")
        for dept in departements_data:
            cursor.execute(
                "INSERT IGNORE INTO departements (id, nom) VALUES (%s, %s)",
                (dept["id"], dept["nom"])
            )
        print(f"✅ {len(departements_data)} départements traités")

        # 2. Insertion des formations
        print("📂 Insertion des formations...")
        for formation in formations_data:
            cursor.execute(
                "INSERT IGNORE INTO formations (id, nom, dept_id, nb_modules) VALUES (%s, %s, %s, %s)",
                (formation["id"], formation["nom"], formation["dept_id"], formation["nb_modules"])
            )
        print(f"✅ {len(formations_data)} formations traitées")

        # 3. Insertion des modules
        print("📂 Insertion des modules...")
        for module in modules_data:
            cursor.execute(
                """INSERT IGNORE INTO modules (id, nom, code_module, credits, formation_id, semestre, heures_cours, description) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (module["id"], module["nom"], module["code_module"], module["credits"],
                 module["formation_id"], module["semestre"], module["heures_cours"], module.get("description", ""))
            )
        print(f"✅ {len(modules_data)} modules traités")

        # 4. Insertion des professeurs
        print("📂 Insertion des professeurs...")
        for prof in professeurs_data:
            cursor.execute(
                """INSERT IGNORE INTO professeurs (id, matricule, nom, prenom, dept_id, email, telephone, date_embauche, statut) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (prof["id"], prof["matricule"], prof["nom"], prof["prenom"], prof["dept_id"],
                 prof["email"], prof["telephone"], prof["date_embauche"], prof["statut"])
            )
        print(f"✅ {len(professeurs_data)} professeurs traités")

        # 5. Insertion des lieux d'examen
        print("📂 Insertion des lieux d'examen...")
        for lieu in lieux_data:
            cursor.execute(
                """INSERT IGNORE INTO lieu_examen (id, code_salle, nom, capacite, type, batiment, etage, equipement, is_available) 
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (lieu["id"], lieu["code_salle"], lieu["nom"], lieu["capacite"], lieu["type"],
                 lieu["batiment"], lieu.get("etage", 0), lieu["equipement"], lieu["is_available"])
            )
        print(f"✅ {len(lieux_data)} lieux d'examen traités")

        # 6. Insertion des étudiants (par lots de 1000)
        print("📂 Insertion des étudiants...")
        batch_size = 1000
        for i in range(0, len(etudiants_data), batch_size):
            batch = etudiants_data[i:i + batch_size]
            for etudiant in batch:
                try:
                    cursor.execute(
                        """INSERT IGNORE INTO etudiants (id, matricule, nom, prenom, formation_id, annee_entree, email, date_inscription) 
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                        (etudiant["id"], etudiant["matricule"], etudiant["nom"], etudiant["prenom"],
                         etudiant["formation_id"], etudiant["annee_entree"], etudiant["email"],
                         etudiant["date_inscription"])
                    )
                except mysql.connector.Error as err:
                    print(f"  Erreur étudiant {etudiant['id']}: {err}")
            conn.commit()
            print(f"  Lot {i // batch_size + 1}/{(len(etudiants_data) - 1) // batch_size + 1} traité")
        print(f"✅ {len(etudiants_data)} étudiants traités")

        # 7. Insertion des inscriptions (par lots)
        print("📂 Insertion des inscriptions...")
        batch_size = 2000
        for i in range(0, len(inscriptions_data), batch_size):
            batch = inscriptions_data[i:i + batch_size]
            for inscription in batch:
                try:
                    cursor.execute(
                        """INSERT IGNORE INTO inscriptions (id, etudiant_id, module_id, annee_academique, note, statut, date_inscription, date_validation) 
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                        (inscription["id"], inscription["etudiant_id"], inscription["module_id"],
                         inscription["annee_academique"], inscription["note"], inscription["statut"],
                         inscription["date_inscription"], inscription["date_validation"])
                    )
                except mysql.connector.Error as err:
                    print(f"  Erreur inscription {inscription['id']}: {err}")
            conn.commit()
            print(f"  Lot {i // batch_size + 1}/{(len(inscriptions_data) - 1) // batch_size + 1} traité")
        print(f"✅ {len(inscriptions_data)} inscriptions traitées")

        # 8. Insertion de la période d'examen (CORRECTION ICI !)
        print("📂 Insertion de la période d'examen...")
        try:
            # VÉRIFIER SI LA PÉRIODE EXISTE DÉJÀ
            cursor.execute("SELECT COUNT(*) FROM periodes_examen WHERE id = 1")
            if cursor.fetchone()[0] == 0:
                cursor.execute(
                    """INSERT INTO periodes_examen (id, nom, semestre, annee_academique, date_debut, date_fin, statut) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (1, "Session S1 2025", "S1", 2025, "2025-12-15", "2025-12-30", "planifié")
                )
                print("✅ Période d'examen insérée")
            else:
                print("⚠️ Période d'examen déjà existante (ignorée)")
        except mysql.connector.Error as err:
            print(f"⚠️ Erreur période d'examen: {err}")

        # 9. Insertion des examens
        print("📂 Insertion des examens...")
        examens_inserted = 0
        for examen in examens_data:
            try:
                cursor.execute(
                    """INSERT IGNORE INTO examens (id, module_id, salle_id, date_examen, heure_debut, duree_minutes, periode_examen_id, statut, date_creation) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                    (examen["id"], examen["module_id"], examen["salle_id"], examen["date_examen"],
                     examen["heure_debut"], examen["duree_minutes"], examen["periode_examen_id"],
                     examen["statut"], examen["date_creation"])
                )
                examens_inserted += 1
            except mysql.connector.Error as err:
                print(f"  Erreur examen {examen['id']}: {err}")
        print(f"✅ {examens_inserted}/{len(examens_data)} examens insérés")

        # 10. Insertion des surveillants
        print("📂 Insertion des surveillants...")
        surveillants_inserted = 0
        for surveillant in surveillants_data:
            try:
                cursor.execute(
                    """INSERT IGNORE INTO surveillants (id, examen_id, professeur_id, role, heures_creditees, present, date_affectation) 
                       VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                    (surveillant["id"], surveillant["examen_id"], surveillant["professeur_id"],
                     surveillant["role"], surveillant["heures_creditees"], surveillant["present"],
                     surveillant["date_affectation"])
                )
                surveillants_inserted += 1
            except mysql.connector.Error as err:
                print(f"  Erreur surveillant {surveillant['id']}: {err}")
        print(f"✅ {surveillants_inserted}/{len(surveillants_data)} surveillants insérés")

        # 11. Insertion des paramètres système
        print("📂 Insertion des paramètres système...")
        parametres = [
            ('etudiant_max_examens_par_jour', '1', 'integer', 'Max examens par jour pour un étudiant',
             'contraintes_etudiants'),
            ('professeur_max_examens_par_jour', '3', 'integer', 'Max examens par jour pour un professeur',
             'contraintes_professeurs'),
            ('heure_debut_min', '08:00:00', 'time', 'Heure de début minimale', 'horaires'),
            ('heure_fin_max', '20:00:00', 'time', 'Heure de fin maximale', 'horaires'),
            ('duree_examen_min', '90', 'integer', 'Durée minimale examen (minutes)', 'horaires'),
            ('duree_examen_max', '180', 'integer', 'Durée maximale examen (minutes)', 'horaires'),
            ('capacite_min_salle', '20', 'integer', 'Capacité minimale salle examen', 'salles'),
            ('timeout_generation', '45', 'integer', 'Timeout génération EDT (secondes)', 'algorithme')
        ]

        for i, (cle, valeur, type_val, desc, cat) in enumerate(parametres, 1):
            cursor.execute(
                """INSERT IGNORE INTO parametres_systeme (id, cle, valeur, type, description, categorie) 
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (i, cle, valeur, type_val, desc, cat)
            )
        print(f"✅ {len(parametres)} paramètres système traités")

        # RÉACTIVER LES CONTRAINTES
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")

        # Validation finale
        conn.commit()
        print("\n" + "=" * 50)
        print("✅ TOUTES LES DONNÉES ONT ÉTÉ TRAITÉES AVEC SUCCÈS !")
        print("=" * 50)

        # Vérifier les statistiques réelles
        print("\n📊 STATISTIQUES RÉELLES DE LA BASE :")
        cursor.execute("SELECT COUNT(*) FROM etudiants")
        print(f"   • Étudiants dans la base: {cursor.fetchone()[0]}")
        cursor.execute("SELECT COUNT(*) FROM examens")
        print(f"   • Examens dans la base: {cursor.fetchone()[0]}")
        cursor.execute("SELECT COUNT(*) FROM inscriptions")
        print(f"   • Inscriptions dans la base: {cursor.fetchone()[0]}")

    except mysql.connector.Error as err:
        print(f"❌ Erreur lors de l'insertion: {err}")
        conn.rollback()
        raise err
    finally:
        cursor.close()


# ============================================
# FONCTION POUR VIDER LA BASE AVANT INSERTION
# ============================================

def clear_database(conn):
    """Vide toutes les tables avant insertion (optionnel)"""
    cursor = conn.cursor()

    print("🧹 Nettoyage de la base de données...")

    # Désactiver les contraintes
    cursor.execute("SET FOREIGN_KEY_CHECKS = 0")

    # Liste des tables à vider (dans l'ordre inverse des dépendances)
    tables = [
        'surveillants', 'examens', 'inscriptions', 'etudiants',
        'professeurs', 'modules', 'lieu_examen', 'formations',
        'departements', 'periodes_examen', 'parametres_systeme'
    ]

    for table in tables:
        try:
            cursor.execute(f"TRUNCATE TABLE {table}")
            print(f"  ✓ Table {table} vidée")
        except:
            try:
                cursor.execute(f"DELETE FROM {table}")
                print(f"  ✓ Table {table} vidée")
            except:
                print(f"  ⚠️ Table {table} non trouvée")

    # Réactiver les contraintes
    cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
    conn.commit()
    cursor.close()
    print("✅ Base de données nettoyée")


# ============================================
# EXÉCUTION PRINCIPALE
# ============================================

if __name__ == "__main__":
    print("🚀 DÉMARRAGE DU GÉNÉRATEUR DE DONNÉES")
    print("=" * 50)

    # Vérifier l'installation de Faker
    try:
        from faker import Faker
    except ImportError:
        print("❌ Le module 'faker' n'est pas installé.")
        print("   Installez-le avec: pip install faker")
        exit(1)

    # Génération dans le bon ordre
    print("⏳ Génération des modules...")
    modules_data = generate_modules()
    print(f"✅ {len(modules_data)} modules générés")

    print("⏳ Génération des professeurs...")
    professeurs_data = generate_professeurs(200)
    print(f"✅ {len(professeurs_data)} professeurs générés")

    print("⏳ Génération des lieux d'examen...")
    lieux_data = generate_lieux_examen()
    print(f"✅ {len(lieux_data)} lieux d'examen générés")

    # D'ABORD les étudiants
    print("⏳ Génération des étudiants (13,000)...")
    etudiants_data = generate_etudiants(13000)
    print(f"✅ {len(etudiants_data)} étudiants générés")

    # ENSUITE les inscriptions
    inscriptions_data = generate_inscriptions(etudiants_data, modules_data)

    # Puis le reste
    examens_data = generate_examens(modules_data, lieux_data)
    surveillants_data = generate_surveillants(examens_data, professeurs_data, modules_data, formations_data)

    # Connexion à la base
    conn = connect_db()
    if conn:
        try:
            # Demander si on veut nettoyer la base
            reponse = input("\n🧹 Voulez-vous vider la base avant insertion ? (o/n): ")
            if reponse.lower() == 'o':
                clear_database(conn)

            # Insérer les données
            insert_data(conn, departements_data, formations_data, modules_data, professeurs_data,
                        lieux_data, etudiants_data, inscriptions_data, examens_data, surveillants_data)

            print("\n✅ Génération terminée avec succès !")


        except Exception as e:
            print(f"\n❌ Erreur durant l'exécution: {e}")

        finally:
            # Fermer la connexion
            conn.close()