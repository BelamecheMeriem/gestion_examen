import mysql.connector
from datetime import datetime, timedelta, time
from collections import defaultdict
import random
import time as time_module


class OptimisateurEDT:
    """
    Algorithme d'optimisation pour la génération automatique d'emplois du temps d'examens
    """

    def __init__(self, config):
        self.config = config
        self.conn = mysql.connector.connect(**config)
        self.cursor = self.conn.cursor(dictionary=True)

        # Contraintes
        self.max_examens_etudiant_par_jour = 1
        self.max_examens_prof_par_jour = 3
        self.heures_disponibles = [
            time(8, 0),
            time(10, 30),
            time(14, 0),
            time(16, 30)
        ]

        # Résultats
        self.examens_planifies = []
        self.conflits = []

    def charger_donnees(self):
        """Charge toutes les données nécessaires depuis la BD"""
        print("📊 Chargement des données...")

        # Modules à planifier
        self.cursor.execute("""
            SELECT m.*, f.dept_id, 
                   COUNT(DISTINCT i.etudiant_id) as nb_inscrits
            FROM modules m
            JOIN formations f ON m.formation_id = f.id
            LEFT JOIN inscriptions i ON m.id = i.module_id
            WHERE NOT EXISTS (
                SELECT 1 FROM examens e WHERE e.module_id = m.id
            )
            GROUP BY m.id
            ORDER BY nb_inscrits DESC
        """)
        self.modules = self.cursor.fetchall()

        # Salles disponibles
        self.cursor.execute("""
            SELECT * FROM lieu_examen 
            WHERE is_available = TRUE
            ORDER BY capacite DESC
        """)
        self.salles = self.cursor.fetchall()

        # Professeurs par département
        self.cursor.execute("""
            SELECT * FROM professeurs
            ORDER BY dept_id
        """)
        self.professeurs = self.cursor.fetchall()

        # Période d'examen
        self.cursor.execute("""
            SELECT * FROM periodes_examen 
            WHERE statut = 'planifié'
            ORDER BY date_debut DESC
            LIMIT 1
        """)
        self.periode = self.cursor.fetchone()

        print(f"✓ {len(self.modules)} modules à planifier")
        print(f"✓ {len(self.salles)} salles disponibles")
        print(f"✓ {len(self.professeurs)} professeurs")
        print(f"✓ Période: {self.periode['date_debut']} → {self.periode['date_fin']}")

    def generer_dates_disponibles(self):
        """Génère la liste des dates disponibles dans la période"""
        debut = self.periode['date_debut']
        fin = self.periode['date_fin']

        dates = []
        current = debut
        while current <= fin:
            # Exclure les weekends
            if current.weekday() < 5:  # Lundi=0, Vendredi=4
                dates.append(current)
            current += timedelta(days=1)

        return dates

    def verifier_conflit_etudiant(self, module_id, date, heure):
        """Vérifie si des étudiants ont déjà un examen à cette date/heure"""
        self.cursor.execute("""
            SELECT COUNT(DISTINCT i.etudiant_id) as nb_conflits
            FROM inscriptions i
            WHERE i.module_id = %s
            AND EXISTS (
                SELECT 1 FROM inscriptions i2
                JOIN modules m2 ON i2.module_id = m2.id
                JOIN examens e ON m2.id = e.module_id
                WHERE i2.etudiant_id = i.etudiant_id
                AND e.date_examen = %s
                AND i2.module_id != %s
            )
        """, (module_id, date, module_id))

        result = self.cursor.fetchone()
        return result['nb_conflits'] > 0

    def verifier_disponibilite_salle(self, salle_id, date, heure):
        """Vérifie si une salle est disponible"""
        self.cursor.execute("""
            SELECT COUNT(*) as nb_examens
            FROM examens
            WHERE salle_id = %s
            AND date_examen = %s
            AND heure_debut = %s
        """, (salle_id, date, heure))

        result = self.cursor.fetchone()
        return result['nb_examens'] == 0

    def choisir_salle(self, nb_inscrits):
        """Choisit la salle la plus adaptée selon le nombre d'inscrits"""
        salles_adequates = [
            s for s in self.salles
            if s['capacite'] >= nb_inscrits
        ]

        if not salles_adequates:
            return None

        # Choisir la salle avec la capacité la plus proche
        return min(salles_adequates, key=lambda s: s['capacite'] - nb_inscrits)

    def affecter_surveillants(self, examen_id, dept_id, date):
        """Affecte 2-3 surveillants à un examen"""
        # Priorité aux profs du département
        self.cursor.execute("""
            SELECT p.id, COUNT(s.id) as nb_surveillances
            FROM professeurs p
            LEFT JOIN surveillants s ON p.id = s.professeur_id
            LEFT JOIN examens e ON s.examen_id = e.id AND e.date_examen = %s
            WHERE p.dept_id = %s
            GROUP BY p.id
            HAVING COUNT(s.id) < %s
            ORDER BY nb_surveillances ASC
            LIMIT 3
        """, (date, dept_id, self.max_examens_prof_par_jour))

        profs_dept = self.cursor.fetchall()

        # Si pas assez de profs du département, prendre d'autres
        if len(profs_dept) < 2:
            self.cursor.execute("""
                SELECT p.id, COUNT(s.id) as nb_surveillances
                FROM professeurs p
                LEFT JOIN surveillants s ON p.id = s.professeur_id
                LEFT JOIN examens e ON s.examen_id = e.id AND e.date_examen = %s
                GROUP BY p.id
                HAVING COUNT(s.id) < %s
                ORDER BY nb_surveillances ASC
                LIMIT %s
            """, (date, self.max_examens_prof_par_jour, 3 - len(profs_dept)))

            profs_dept.extend(self.cursor.fetchall())

        # Insérer les surveillants
        for i, prof in enumerate(profs_dept[:3]):
            role = 'responsable' if i == 0 else 'surveillant'
            heures = 3.0 if role == 'responsable' else 2.5

            self.cursor.execute("""
                INSERT INTO surveillants (examen_id, professeur_id, role, heures_creditees)
                VALUES (%s, %s, %s, %s)
            """, (examen_id, prof['id'], role, heures))

    def optimiser(self, timeout=45):
        """Algorithme principal d'optimisation"""
        print("\n🚀 DÉBUT DE L'OPTIMISATION")
        print("=" * 50)

        start_time = time_module.time()

        self.charger_donnees()
        dates_disponibles = self.generer_dates_disponibles()

        examens_crees = 0
        modules_non_planifies = []

        for module in self.modules:
            # Vérifier timeout
            if time_module.time() - start_time > timeout:
                print(f"⏱️  Timeout atteint ({timeout}s)")
                break

            module_id = module['id']
            nb_inscrits = module['nb_inscrits']
            dept_id = module['dept_id']

            planifie = False

            # Essayer chaque date
            for date in dates_disponibles:
                if planifie:
                    break

                # Essayer chaque créneau horaire
                for heure in self.heures_disponibles:
                    # Vérifier contrainte étudiants
                    if self.verifier_conflit_etudiant(module_id, date, heure):
                        continue

                    # Choisir une salle adaptée
                    salle = self.choisir_salle(nb_inscrits)
                    if not salle:
                        continue

                    # Vérifier disponibilité salle
                    if not self.verifier_disponibilite_salle(salle['id'], date, heure):
                        continue

                    # Créer l'examen
                    duree = random.choice([90, 120, 180])

                    self.cursor.execute("""
                        INSERT INTO examens 
                        (module_id, salle_id, date_examen, heure_debut, duree_minutes, 
                         periode_examen_id, statut, date_creation)
                        VALUES (%s, %s, %s, %s, %s, %s, 'planifié', NOW())
                    """, (module_id, salle['id'], date, heure, duree, self.periode['id']))

                    examen_id = self.cursor.lastrowid

                    # Affecter surveillants
                    self.affecter_surveillants(examen_id, dept_id, date)

                    examens_crees += 1
                    planifie = True

                    if examens_crees % 10 == 0:
                        print(f"  ✓ {examens_crees} examens planifiés...")

                    break

            if not planifie:
                modules_non_planifies.append(module['nom'])

        # Commit
        self.conn.commit()

        # Résultats
        temps_execution = time_module.time() - start_time

        print("\n" + "=" * 50)
        print("📊 RÉSULTATS DE L'OPTIMISATION")
        print("=" * 50)
        print(f"✓ Examens créés: {examens_crees}/{len(self.modules)}")
        print(f"✓ Temps d'exécution: {temps_execution:.2f}s")
        print(f"✓ Taux de réussite: {examens_crees / len(self.modules) * 100:.1f}%")

        if modules_non_planifies:
            print(f"\n⚠️  {len(modules_non_planifies)} modules non planifiés:")
            for nom in modules_non_planifies[:5]:
                print(f"   • {nom}")

        # Détecter les conflits
        print("\n🔍 Détection des conflits...")
        self.cursor.callproc('sp_verifier_tous_conflits')

        return {
            'examens_crees': examens_crees,
            'temps_execution': temps_execution,
            'taux_reussite': examens_crees / len(self.modules) * 100,
            'modules_non_planifies': len(modules_non_planifies)
        }

    def fermer(self):
        """Ferme la connexion"""
        self.cursor.close()
        self.conn.close()


# ============================================
# UTILISATION
# ============================================

if __name__ == "__main__":
    config = {
        'host': 'localhost',
        'user': 'root',
        'password': 'meriem@@@2004',
        'database': 'gestion_examen'
    }

    optimiseur = OptimisateurEDT(config)

    try:
        resultats = optimiseur.optimiser(timeout=45)

        print("\n" + "=" * 50)
        print("✅ OPTIMISATION TERMINÉE")
        print("=" * 50)

    except Exception as e:
        print(f"\n❌ Erreur: {e}")

    finally:
        optimiseur.fermer()