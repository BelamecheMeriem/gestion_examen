 DROP DATABASE gestion_examen;
 create database gestion_examen;
 use gestion_examen;
 CREATE TABLE departements ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nom VARCHAR(100) NOT NULL UNIQUE, 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    INDEX idx_departements_nom (nom) 
); 
-- 2. Table des formations 
CREATE TABLE formations ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nom VARCHAR(150) NOT NULL, 
    dept_id INT NOT NULL, 
    nb_modules INT DEFAULT 6, 
    annee_creation YEAR, 
    FOREIGN KEY (dept_id) REFERENCES departements(id) ON DELETE CASCADE, 
    INDEX idx_formations_dept (dept_id), 
    INDEX idx_formations_nom (nom) 
); 
 -- 3. Table des étudiants 
CREATE TABLE etudiants ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    matricule VARCHAR(20) UNIQUE NOT NULL, 
    nom VARCHAR(100) NOT NULL, 
    prenom VARCHAR(100) NOT NULL, 
    formation_id INT NOT NULL, 
    annee_entree YEAR NOT NULL, 
    email VARCHAR(150), 
    date_inscription DATE DEFAULT (CURRENT_DATE), 
    FOREIGN KEY (formation_id) REFERENCES formations(id), 
    INDEX idx_etudiants_formation (formation_id), 
    INDEX idx_etudiants_matricule (matricule), 
    INDEX idx_etudiants_nom (nom, prenom) 
); 
 -- 4. Table des professeurs 
CREATE TABLE professeurs ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    matricule VARCHAR(20) UNIQUE NOT NULL, 
    nom VARCHAR(100) NOT NULL, 
    prenom VARCHAR(100) NOT NULL, 
    dept_id INT NOT NULL, 
    email VARCHAR(150) UNIQUE, 
    telephone VARCHAR(20), 
    date_embauche DATE, 
    statut ENUM('titulaire', 'vacataire', 'contractuel') DEFAULT 'titulaire', 
    FOREIGN KEY (dept_id) REFERENCES departements(id), 
    INDEX idx_professeurs_dept (dept_id), 
    INDEX idx_professeurs_nom (nom, prenom) 
); 
-- 5. Table des modules 
CREATE TABLE modules ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nom VARCHAR(200) NOT NULL, 
    code_module VARCHAR(20) UNIQUE NOT NULL, 
    credits INT DEFAULT 5 CHECK (credits BETWEEN 1 AND 10), 
    formation_id INT NOT NULL, 
    semestre ENUM('S1', 'S2') NOT NULL, 
    heures_cours INT DEFAULT 30, 
    description TEXT, 
    FOREIGN KEY (formation_id) REFERENCES formations(id) ON DELETE CASCADE, 
    INDEX idx_modules_formation (formation_id), 
    INDEX idx_modules_semestre (semestre), 
    INDEX idx_modules_code (code_module) 
); 
 -- 6. Table des lieux d'examen 
CREATE TABLE lieu_examen ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    code_salle VARCHAR(20) UNIQUE NOT NULL, 
    nom VARCHAR(100) NOT NULL, 
    capacite INT NOT NULL CHECK (capacite > 0), 
    type ENUM('amphi', 'salle', 'labo') DEFAULT 'salle', 
    batiment VARCHAR(50), 
    etage INT, 
    equipement TEXT, 
    is_available BOOLEAN DEFAULT TRUE, 
    date_maj TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE 
CURRENT_TIMESTAMP, 
    INDEX idx_lieu_capacite (capacite), 
    INDEX idx_lieu_type (type), 
    INDEX idx_lieu_batiment (batiment) 
); 
-- 7
CREATE TABLE inscriptions ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    etudiant_id INT NOT NULL, 
    module_id INT NOT NULL, 
    annee_academique YEAR NOT NULL, 
    note DECIMAL(4,2) CHECK (note BETWEEN 0 AND 20), 
    statut ENUM('inscrit', 'validé', 'échec', 'abandon') DEFAULT 'inscrit', 
    date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    date_validation DATE, 
    FOREIGN KEY (etudiant_id) REFERENCES etudiants(id) ON DELETE CASCADE, 
    FOREIGN KEY (module_id) REFERENCES modules(id) ON DELETE CASCADE, 
    UNIQUE KEY unique_inscription (etudiant_id, module_id, annee_academique), 
    INDEX idx_inscriptions_etudiant (etudiant_id), 
    INDEX idx_inscriptions_module (module_id), 
    INDEX idx_inscriptions_annee (annee_academique), 
    INDEX idx_inscriptions_statut (statut) 
); 
 -- 8. Table des examens (MODIFIÉE) 
CREATE TABLE examens ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    module_id INT NOT NULL, 
    salle_id INT NOT NULL, 
    date_examen DATE NOT NULL, 
    heure_debut TIME NOT NULL, 
    heure_fin TIME AS (ADDTIME(heure_debut, SEC_TO_TIME(duree_minutes * 60))) 
VIRTUAL, 
    duree_minutes INT NOT NULL CHECK (duree_minutes BETWEEN 60 AND 240), 
    periode_examen_id INT, 
    statut ENUM('planifié', 'confirmé', 'annulé', 'terminé') DEFAULT 'planifié', 
    date_creation TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    date_modification TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE 
CURRENT_TIMESTAMP, 
     
    FOREIGN KEY (module_id) REFERENCES modules(id) ON DELETE CASCADE, 
    FOREIGN KEY (salle_id) REFERENCES lieu_examen(id), 
    FOREIGN KEY (periode_examen_id) REFERENCES periodes_examen(id), 
     
    UNIQUE KEY unique_salle_creneau (salle_id, date_examen, heure_debut), 
    UNIQUE KEY unique_module_date (module_id, date_examen), -- Un module n'a qu'un examen par jour 
     
    INDEX idx_examens_date (date_examen), 
    INDEX idx_examens_periode (periode_examen_id), 
    INDEX idx_examens_statut (statut), 
    INDEX idx_examens_module (module_id) 
); 
CREATE TABLE surveillants ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    examen_id INT NOT NULL, 
    professeur_id INT NOT NULL, 
    role ENUM('surveillant', 'responsable') DEFAULT 'surveillant', 
    heures_creditees DECIMAL(3,1) DEFAULT 2.0, 
    present BOOLEAN DEFAULT TRUE, 
    date_affectation TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
     
    FOREIGN KEY (examen_id) REFERENCES examens(id) ON DELETE CASCADE, 
    FOREIGN KEY (professeur_id) REFERENCES professeurs(id) ON DELETE CASCADE, 
     
    UNIQUE KEY unique_prof_examen (professeur_id, examen_id), 
     
    INDEX idx_surveillants_examen (examen_id), 
    INDEX idx_surveillants_prof (professeur_id), 
    INDEX idx_surveillants_role (role) 
); 
-- 10. Table des périodes d'examen (AMÉLIORÉE) 
CREATE TABLE periodes_examen ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nom VARCHAR(100) NOT NULL, 
    semestre ENUM('S1', 'S2', 'rattrapage') NOT NULL, 
    annee_academique YEAR NOT NULL, 
    date_debut DATE NOT NULL, 
    date_fin DATE NOT NULL, 
    statut ENUM('planifié', 'actif', 'terminé') DEFAULT 'planifié', 
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
     
    UNIQUE KEY unique_periode (semestre, annee_academique), 
    CHECK (date_fin >= date_debut), 
     
    INDEX idx_periodes_dates (date_debut, date_fin), 
    INDEX idx_periodes_statut (statut) 
); 
CREATE TABLE parametres_systeme ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    cle VARCHAR(100) UNIQUE NOT NULL, 
    valeur TEXT NOT NULL, 
    type ENUM('integer', 'string', 'boolean', 'time', 'json') DEFAULT 'string', 
    description TEXT, 
    categorie VARCHAR(50), 
    est_modifiable BOOLEAN DEFAULT TRUE, 
    date_maj TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE 
CURRENT_TIMESTAMP, 
     
    INDEX idx_parametres_categorie (categorie), 
    INDEX idx_parametres_cle (cle) 
); 
 -- 12. Table des conflits (ESSENTIELLE) 
CREATE TABLE conflits ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    type_conflit ENUM('salle_surcharge', 'professeur_chevauchment',  
                      'etudiant_chevauchment', 'salle_indisponible', 
                      'capacite_depassee', 'horaire_invalide') NOT NULL, 
    examen_id INT, 
    entite_id INT, -- ID de l'entité concernée (étudiant, prof, salle) 
    entite_type ENUM('etudiant', 'professeur', 'salle', 'module') DEFAULT NULL, 
    description TEXT NOT NULL, 
    severite ENUM('info', 'warning', 'error') DEFAULT 'warning', 
    resolu BOOLEAN DEFAULT FALSE, 
    date_detection TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
    date_resolution TIMESTAMP NULL, 
     
    FOREIGN KEY (examen_id) REFERENCES examens(id) ON DELETE CASCADE, 
     
    INDEX idx_conflits_resolu (resolu), 
    INDEX idx_conflits_type (type_conflit), 
    INDEX idx_conflits_severite (severite), 
    INDEX idx_conflits_date (date_detection) 
); 
-- Insertion des paramètres système par défaut
INSERT INTO parametres_systeme (cle, valeur, type, description, categorie) VALUES
-- Contraintes étudiantes
('etudiant_max_examens_par_jour', '1', 'integer', 'Max examens par jour pour un étudiant', 'contraintes_etudiants'),
('etudiant_interval_min_examens', '60', 'integer', 'Intervalle minimum entre 2 examens (minutes)', 'contraintes_etudiants'),

-- Contraintes professeurs
('professeur_max_examens_par_jour', '3', 'integer', 'Max examens par jour pour un professeur', 'contraintes_professeurs'),
('professeur_min_surveillances', '1', 'integer', 'Min surveillances par professeur', 'contraintes_professeurs'),
('professeur_max_surveillances', '10', 'integer', 'Max surveillances par professeur', 'contraintes_professeurs'),

-- Contraintes horaires
('heure_debut_min', '08:00:00', 'time', 'Heure de début minimale', 'horaires'),
('heure_fin_max', '20:00:00', 'time', 'Heure de fin maximale', 'horaires'),
('duree_examen_min', '90', 'integer', 'Durée minimale examen (minutes)', 'horaires'),
('duree_examen_max', '180', 'integer', 'Durée maximale examen (minutes)', 'horaires'),

-- Contraintes salles
('capacite_min_salle', '20', 'integer', 'Capacité minimale salle examen', 'salles'),
('taux_occupation_min', '60', 'integer', 'Taux d''occupation minimum des salles (%)', 'salles'),

-- Algorithme
('max_iterations', '1000', 'integer', 'Nombre max d''itérations pour l''algorithme', 'algorithme'),
('timeout_generation', '45', 'integer', 'Timeout génération EDT (secondes)', 'algorithme'),

-- Priorités
('priorite_departement', 'true', 'boolean', 'Prioriser examens du département', 'priorites'),
('equilibre_surveillances', 'true', 'boolean', 'Équilibrer les surveillances entre profs', 'priorites');

-- Insertion d'une période d'examen exemple
INSERT INTO periodes_examen (nom, semestre, annee_academique, date_debut, date_fin, statut) 
VALUES ('Session S1 2025', 'S1', 2025, '2025-12-15', '2025-12-30', 'planifié');

select count(*) from examens;
-- Vérifications finales
SELECT '1. Validation des données' as etape;
select matricule from etudiants;
select matricule from professeurs;
SELECT COUNT(*) as etudiants FROM etudiants;          -- Devrait être ~13,000
SELECT COUNT(*) as examens FROM examens;             -- Devrait être ~194
SELECT COUNT(*) as professeurs FROM professeurs;     -- Devrait être 200
SELECT COUNT(*) as inscriptions FROM inscriptions;   -- Devrait être ~150,000