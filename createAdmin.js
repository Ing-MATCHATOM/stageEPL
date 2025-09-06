const mysql = require('mysql');
const bcrypt = require('bcrypt');

// ⚙️ Config connexion MySQL
const db = mysql.createConnection({
  host: 'localhost',
  user: 'root',
  password: '',   // ton mot de passe MySQL si tu en as mis un
  database: 'stage2' // ta base
});

// Identifiants admin
const email = 'admin@example.com';
const plainPassword = 'admin123';
const role = 'admin';

(async () => {
  try {
    // Générer le hash
    const hash = await bcrypt.hash(plainPassword, 10);
    console.log("Hash généré :", hash);

    // Supprimer l'ancien admin si existe
    db.query('DELETE FROM utilisateurs WHERE email = ?', [email], (err) => {
      if (err) throw err;

      // Insérer le nouvel admin
      db.query(
        'INSERT INTO utilisateurs (email, mot_de_passe, role) VALUES (?, ?, ?)',
        [email, hash, role],
        (err, result) => {
          if (err) throw err;
          console.log("✅ Admin créé avec succès !");
          console.log(`   Email: ${email}`);
          console.log(`   Password: ${plainPassword}`);
          db.end();
        }
      );
    });
  } catch (err) {
    console.error("Erreur :", err);
    db.end();
  }
})();
