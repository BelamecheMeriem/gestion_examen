-- ============================================
-- PROCÉDURES STOCKÉES
-- ============================================
use gestion_examen;
-- Procédure 1: Détecter les conflits d'étudiants
DELIMITER //
CREATE PROCEDURE sp_detecter_conflits_etudiants()
BEGIN
    -- Supprimer les anciens conflits résolus de ce type
    DELETE FROM conflits 
    WHERE type_conflit = 'etudiant_chevauchment' AND resolu = TRUE;
    
    -- Détecter les nouveaux conflits
    INSERT INTO conflits (type_conflit, examen_id, entite_id, entite_type, description, severite)
    SELECT DISTINCT
        'etudiant_chevauchment',
        e1.id,
        et.id,
        'etudiant',
        CONCAT('Étudiant ', et.nom, ' ', et.prenom, ' a 2+ examens le ', e1.date_examen),
        'error'
    FROM etudiants et
    JOIN inscriptions i1 ON et.id = i1.etudiant_id
    JOIN modules m1 ON i1.module_id = m1.id
    JOIN examens e1 ON m1.id = e1.module_id
    JOIN inscriptions i2 ON et.id = i2.etudiant_id AND i2.id != i1.id
    JOIN modules m2 ON i2.module_id = m2.id
    JOIN examens e2 ON m2.id = e2.module_id
    WHERE e1.date_examen = e2.date_examen
    AND e1.id < e2.id
    AND NOT EXISTS (
        SELECT 1 FROM conflits c 
        WHERE c.examen_id = e1.id 
        AND c.entite_id = et.id 
        AND c.type_conflit = 'etudiant_chevauchment'
        AND c.resolu = FALSE
    );
    
    SELECT CONCAT('✓ ', ROW_COUNT(), ' conflits étudiants détectés') AS resultat;
END //
DELIMITER ;

-- Procédure 2: Détecter les conflits de professeurs
DELIMITER //
CREATE PROCEDURE sp_detecter_conflits_professeurs()
BEGIN
    DELETE FROM conflits 
    WHERE type_conflit = 'professeur_chevauchment' AND resolu = TRUE;
    
    INSERT INTO conflits (type_conflit, examen_id, entite_id, entite_type, description, severite)
    SELECT DISTINCT
        'professeur_chevauchment',
        e1.id,
        p.id,
        'professeur',
        CONCAT('Professeur ', p.nom, ' a 3+ surveillances le ', e1.date_examen),
        'warning'
    FROM professeurs p
    JOIN surveillants s1 ON p.id = s1.professeur_id
    JOIN examens e1 ON s1.examen_id = e1.id
    WHERE (
        SELECT COUNT(*) 
        FROM surveillants s2 
        JOIN examens e2 ON s2.examen_id = e2.id
        WHERE s2.professeur_id = p.id 
        AND e2.date_examen = e1.date_examen
    ) > 3
    AND NOT EXISTS (
        SELECT 1 FROM conflits c 
        WHERE c.examen_id = e1.id 
        AND c.entite_id = p.id 
        AND c.type_conflit = 'professeur_chevauchment'
        AND c.resolu = FALSE
    );
    
    SELECT CONCAT('✓ ', ROW_COUNT(), ' conflits professeurs détectés') AS resultat;
END //
DELIMITER ;

-- Procédure 3: Détecter les surcharges de salles
DELIMITER //
CREATE PROCEDURE sp_detecter_surcharge_salles()
BEGIN
    DELETE FROM conflits 
    WHERE type_conflit = 'capacite_depassee' AND resolu = TRUE;
    
    INSERT INTO conflits (type_conflit, examen_id, entite_id, entite_type, description, severite)
    SELECT 
        'capacite_depassee',
        e.id,
        l.id,
        'salle',
        CONCAT('Salle ', l.nom, ' : ', nb_inscrits, ' étudiants pour ', l.capacite, ' places'),
        CASE 
            WHEN nb_inscrits > l.capacite * 1.2 THEN 'error'
            WHEN nb_inscrits > l.capacite THEN 'warning'
            ELSE 'info'
        END
    FROM examens e
    JOIN lieu_examen l ON e.salle_id = l.id
    JOIN (
        SELECT m.id AS module_id, COUNT(DISTINCT i.etudiant_id) AS nb_inscrits
        FROM modules m
        JOIN inscriptions i ON m.id = i.module_id
        GROUP BY m.id
    ) AS inscrits ON e.module_id = inscrits.module_id
    WHERE inscrits.nb_inscrits > l.capacite
    AND NOT EXISTS (
        SELECT 1 FROM conflits c 
        WHERE c.examen_id = e.id 
        AND c.type_conflit = 'capacite_depassee'
        AND c.resolu = FALSE
    );
    
    SELECT CONCAT('✓ ', ROW_COUNT(), ' surcharges détectées') AS resultat;
END //
DELIMITER ;

-- Procédure 4: Vérifier tous les conflits
DELIMITER //
CREATE PROCEDURE sp_verifier_tous_conflits()
BEGIN
    CALL sp_detecter_conflits_etudiants();
    CALL sp_detecter_conflits_professeurs();
    CALL sp_detecter_surcharge_salles();
    
    SELECT 
        type_conflit,
        COUNT(*) AS nombre,
        severite
    FROM conflits
    WHERE resolu = FALSE
    GROUP BY type_conflit, severite;
END //
DELIMITER ;

-- Procédure 5: Obtenir les statistiques globales
DELIMITER //
CREATE PROCEDURE sp_stats_globales()
BEGIN
    SELECT 
        'Étudiants' AS categorie,
        COUNT(*) AS total
    FROM etudiants
    UNION ALL
    SELECT 'Professeurs', COUNT(*) FROM professeurs
    UNION ALL
    SELECT 'Formations', COUNT(*) FROM formations
    UNION ALL
    SELECT 'Modules', COUNT(*) FROM modules
    UNION ALL
    SELECT 'Examens planifiés', COUNT(*) FROM examens
    UNION ALL
    SELECT 'Salles disponibles', COUNT(*) FROM lieu_examen WHERE is_available = TRUE
    UNION ALL
    SELECT 'Conflits actifs', COUNT(*) FROM conflits WHERE resolu = FALSE;
END //
DELIMITER ;

-- ============================================
-- INDEX SUPPLÉMENTAIRES POUR PERFORMANCE
-- ============================================

CREATE INDEX idx_examens_date_heure ON examens(date_examen, heure_debut);
CREATE INDEX idx_inscriptions_composite ON inscriptions(etudiant_id, module_id, statut);
CREATE INDEX idx_surveillants_composite ON surveillants(professeur_id, examen_id);
CREATE INDEX idx_conflits_composite ON conflits(resolu, type_conflit, severite);

-- ============================================
-- EXEMPLES D'UTILISATION
-- ============================================

-- Vérifier tous les conflits
CALL sp_verifier_tous_conflits();

-- Stats globales
CALL sp_stats_globales();

-- Voir les examens d'un département
SELECT * FROM v_examens_complets WHERE departement_nom = 'Informatique';

-- Planning d'un étudiant
SELECT * FROM v_planning_etudiants WHERE matricule = 'ETU0120240001';

-- Conflits actifs
SELECT * FROM v_conflits_actifs;
SELECT * FROM v_examens_complets;