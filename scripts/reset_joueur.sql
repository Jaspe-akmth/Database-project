-- Réinitialisation complète de la table Joueur

DROP TABLE IF EXISTS Joueur CASCADE;

CREATE TABLE Joueur (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    level INTEGER DEFAULT 1,
    xp INTEGER DEFAULT 0,
    money INTEGER DEFAULT 100,
    inventory_slots INTEGER DEFAULT 20
);

-- Recréer la séquence d'auto-incrément si besoin
CREATE SEQUENCE IF NOT EXISTS joueur_id_seq;
SELECT setval('joueur_id_seq', (SELECT MAX(id) FROM Joueur)+1, false);

ALTER TABLE Joueur ALTER COLUMN id SET DEFAULT nextval('joueur_id_seq');
