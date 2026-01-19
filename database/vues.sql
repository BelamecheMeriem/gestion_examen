-- ============================================
-- VUES POUR FACILITER LES REQUÊTES
-- ============================================
use gestion_examen;
-- Vue 1: Vue complète des examens avec toutes les infos
CREATE OR REPLACE VIEW v_examens_complets AS
SELECT 
    e.id AS examen_id,
    e.date_examen,
    e.heure_debut,
    e.heure_fin,
    e.duree_minutes,
    e.statut AS statut_examen,
    m.nom AS module_nom,
    m.code_module,
    f.nom AS formation_nom,
    d.nom AS departement_nom,
    l.nom AS salle_nom,
    l.code_salle,
    l.capacite AS capacite_salle,
    l.type AS type_salle,
    l.batiment,
    COUNT(DISTINCT i.etudiant_id) AS nb_inscrits,
    COUNT(DISTINCT s.professeur_id) AS nb_surveillants,
    ROUND(COUNT(DISTINCT i.etudiant_id) / l.capacite * 100, 2) AS taux_occupation
FROM examens e
JOIN modules m ON e.module_id = m.id
JOIN formations f ON m.formation_id = f.id
JOIN departements d ON f.dept_id = d.id
JOIN lieu_examen l ON e.salle_id = l.id
LEFT JOIN inscriptions i ON m.id = i.module_id
LEFT JOIN surveillants s ON e.id = s.examen_id
GROUP BY e.id, m.id, f.id, d.id, l.id;

-- Vue 2: Planning par étudiant
CREATE OR REPLACE VIEW v_planning_etudiants AS
SELECT 
    et.id AS etudiant_id,
    et.matricule,
    et.nom,
    et.prenom,
    f.nom AS formation,
    d.nom AS departement,
    e.date_examen,
    e.heure_debut,
    e.heure_fin,
    m.nom AS module_nom,
    l.nom AS salle_nom,
    l.code_salle
FROM etudiants et
JOIN formations f ON et.formation_id = f.id
JOIN departements d ON f.dept_id = d.id
JOIN inscriptions i ON et.id = i.etudiant_id
JOIN modules m ON i.module_id = m.id
JOIN examens e ON m.id = e.module_id
JOIN lieu_examen l ON e.salle_id = l.id
WHERE i.statut IN ('inscrit', 'validé')
ORDER BY et.id, e.date_examen, e.heure_debut;

-- Vue 3: Planning par professeur
CREATE OR REPLACE VIEW v_planning_professeurs AS
SELECT 
    p.id AS professeur_id,
    p.matricule,
    p.nom,
    p.prenom,
    d.nom AS departement,
    e.date_examen,
    e.heure_debut,
    e.heure_fin,
    m.nom AS module_nom,
    l.nom AS salle_nom,
    s.role,
    s.heures_creditees
FROM professeurs p
JOIN departements d ON p.dept_id = d.id
JOIN surveillants s ON p.id = s.professeur_id
JOIN examens e ON s.examen_id = e.id
JOIN modules m ON e.module_id = m.id
JOIN lieu_examen l ON e.salle_id = l.id
ORDER BY p.id, e.date_examen, e.heure_debut;

-- Vue 4: Statistiques par département
CREATE OR REPLACE VIEW v_stats_departement AS
SELECT 
    d.id AS dept_id,
    d.nom AS departement,
    COUNT(DISTINCT f.id) AS nb_formations,
    COUNT(DISTINCT et.id) AS nb_etudiants,
    COUNT(DISTINCT p.id) AS nb_professeurs,
    COUNT(DISTINCT m.id) AS nb_modules,
    COUNT(DISTINCT e.id) AS nb_examens_planifies
FROM departements d
LEFT JOIN formations f ON d.id = f.dept_id
LEFT JOIN etudiants et ON f.id = et.formation_id
LEFT JOIN professeurs p ON d.id = p.dept_id
LEFT JOIN modules m ON f.id = m.formation_id
LEFT JOIN examens e ON m.id = e.module_id
GROUP BY d.id, d.nom;

-- Vue 5: Conflits actifs
CREATE OR REPLACE VIEW v_conflits_actifs AS
SELECT 
    c.id,
    c.type_conflit,
    c.description,
    c.severite,
    c.date_detection,
    e.date_examen,
    e.heure_debut,
    m.nom AS module_nom,
    d.nom AS departement
FROM conflits c
LEFT JOIN examens e ON c.examen_id = e.id
LEFT JOIN modules m ON e.module_id = m.id
LEFT JOIN formations f ON m.formation_id = f.id
LEFT JOIN departements d ON f.dept_id = d.id
WHERE c.resolu = FALSE
ORDER BY c.severite DESC, c.date_detection DESC;

-- Vue 6: Occupation des salles
CREATE OR REPLACE VIEW v_occupation_salles AS
SELECT 
    l.id AS salle_id,
    l.code_salle,
    l.nom AS salle_nom,
    l.capacite,
    l.type,
    COUNT(e.id) AS nb_examens,
    AVG(
        (SELECT COUNT(*) 
         FROM inscriptions i 
         JOIN modules m ON i.module_id = m.id 
         WHERE m.id = e.module_id)
    ) AS moyenne_etudiants,
    ROUND(AVG(
        (SELECT COUNT(*) 
         FROM inscriptions i 
         JOIN modules m ON i.module_id = m.id 
         WHERE m.id = e.module_id) / l.capacite * 100
    ), 2) AS taux_occupation_moyen
FROM lieu_examen l
LEFT JOIN examens e ON l.id = e.salle_id
GROUP BY l.id, l.code_salle, l.nom, l.capacite, l.type;