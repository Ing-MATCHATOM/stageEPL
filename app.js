const express = require('express');
const mysql = require('mysql');
const myConnection = require('express-myconnection');
const bcrypt = require('bcrypt');
const session = require('express-session');
const path = require("path");   // ✅ ajouté
const fs = require("fs");
const FormData = require("form-data");
const multer = require("multer");
const axios = require("axios");
const excelJS = require("exceljs");


const upload = multer({ dest: "uploads/" }); // stockage temporaire

const app = express();

// ---------------- CONFIG DB ----------------
const optionBd = {
    host: 'localhost',
    user: 'root',
    password: '',
    port: 3306,
    database: 'stage2'
};

// ---------------- MIDDLEWARES ----------------
app.use(express.urlencoded({ extended: false }));
app.use(express.json());
app.use(myConnection(mysql, optionBd, 'pool'));
app.use(session({
    secret: 'ma_clef_secrete',
    resave: false,
    saveUninitialized: true,
    cookie: { secure: false }
}));

app.use((req, res, next) => {
    res.locals.utilisateur = req.session.utilisateur || null;
    next();
});

// ---------------- EJS ----------------
app.set('view engine', 'ejs');
app.set('views', 'bd'); // Dossier de tes vues EJS

// ---------------- FONCTION MIDDLEWARE ----------------
function verifierAuthentification(req, res, next) {
    if (req.session.utilisateur) next();
    else res.redirect('/login');
}

// ---------------- ROUTES ----------------

// Page d’accueil
app.get('/', (req, res) => {
    res.render('index');
});

// ---------------- Inscriptions ----------------
app.get('/inscription', (req, res) => {
    res.render('inscription');
});

app.post('/inscription', (req, res) => {
    const { nom, prenom, date_naissance, diplome, email, telephone } = req.body;

    req.getConnection((err, conn) => {
        if (err) throw err;

        // Vérifier dans utilisateurs
        conn.query('SELECT * FROM utilisateurs WHERE email = ?', [email], (err1, users) => {
            if (err1) throw err1;

            if (users.length > 0) {
                return res.render("compteE"); // Email déjà validé = compte existe
            }

            // Vérifier dans inscriptions
            conn.query('SELECT * FROM inscriptions WHERE email = ?', [email], (err2, insc) => {
                if (err2) throw err2;

                if (insc.length > 0) {
                    return res.render("compteA"); // Email déjà utilisé pour une inscription en attente
                }

                // Si aucun doublon → on insère
                conn.query(
                    'INSERT INTO inscriptions SET ?',
                    { nom, prenom, date_naissance, diplome, email, telephone, statut: 'en_attente' },
                    (error) => {
                        if (error) throw error;
                        res.send("✅ Demande envoyée. Attendez la décision de l’admin.");
                    }
                );
            });
        });
    });
});

// ---------------- Login / Logout ----------------
app.get('/login', (req, res) => {
    res.render('login');
});

app.post('/login', (req, res) => {
    const { email, password } = req.body;

    req.getConnection((err, conn) => {
        if (err) throw err;

        // Vérifier si l'utilisateur a déjà un compte
        conn.query('SELECT * FROM utilisateurs WHERE email = ?', [email], async (error, results) => {
            if (error) throw error;

            if (results.length > 0) {
                // 👉 Ici on demande aussi le mot de passe, car compte déjà créé
                const user = results[0];
                console.log('User object from DB:', user);
                const match = await bcrypt.compare(password, user.mot_de_passe);
                if (!match) return res.send('Mot de passe incorrect');

                req.session.utilisateur = user;
                if (user.role === 'admin') return res.redirect('/admin');
                return res.redirect('/accueil');
            }

            // Sinon chercher dans la table inscriptions
            conn.query('SELECT * FROM inscriptions WHERE email = ?', [email], (err2, inscResults) => {
                if (err2) throw err2;
                if (inscResults.length === 0) return res.send('Aucun dossier trouvé avec cet email.');

                const insc = inscResults[0];
                if (insc.statut === 'en_attente') {
                    return res.send('Votre dossier est en cours de traitement.');
                }
                if (insc.statut === 'rejete') {
                    return res.send('Désolé, votre dossier a été rejeté.');
                }
                if (insc.statut === 'accepte') {
                    return res.send('Votre dossier est accepté ✅. <a href="/create-account">Créer mon compte</a>');
                }
            });
        });
    });
});

app.get('/logout', (req, res) => {
    req.session.destroy(() => res.redirect('/login'));
});

// ---------------- Admin ----------------
app.get('/admin', verifierAuthentification, (req, res) => {
    if (req.session.utilisateur.role !== 'admin') return res.send('⛔ Accès refusé');
    req.getConnection((err, conn) => {
        conn.query('SELECT * FROM inscriptions WHERE statut="en_attente"', (error, inscriptions) => {
            if (error) throw error;
            res.render('admin', { inscriptions });
        });
    });
});

// Accepter inscription
app.get('/admin/accepter/:id', (req, res) => {
    const id = req.params.id;
    req.getConnection((err, conn) => {
        conn.query('UPDATE inscriptions SET statut="accepte" WHERE id=?', [id], (error) => {
            if (error) throw error;
            res.render("confirmation", {
                message: "🎉 Votre inscription a été acceptée !",
                lien: "/create-account"
            });
        });
    });
});

// Rejeter inscription
app.get('/admin/rejeter/:id', (req, res) => {
    const id = req.params.id;
    req.getConnection((err, conn) => {
        conn.query('UPDATE inscriptions SET statut="rejete" WHERE id=?', [id], (error) => {
            if (error) throw error;
            res.render("confirmation", {
                message: "❌ Votre inscription a été rejetée.",
                lien: null
            });
        });
    });
});

// ---------------- Création de compte ----------------
app.get('/create-account', (req, res) => {
    res.render('create-account');
});

app.post('/create-account', async (req, res) => {
    const { email, password } = req.body;
    const hash = await bcrypt.hash(password, 10);
    req.getConnection((err, conn) => {
        conn.query(
            'INSERT INTO utilisateurs (email, mot_de_passe, role) VALUES (?, ?, "user")',
            [email, hash],
            (error) => {
                if (error) throw error;
                res.send('✅ Compte créé, vous pouvez vous connecter.');
            }
        );
    });
});

app.get('/accueil',verifierAuthentification, (req, res) => {
    req.getConnection((err, conn) => {
        if (err) throw err;
        conn.query('SELECT * FROM patients ORDER BY created_at DESC LIMIT 5', (error, patients) => {
            if (error) throw error;

            // Formater les dates en français
            patients = patients.map(p => {
                if (p.date_consultation) {
                    p.date_consultation = new Date(p.date_consultation).toLocaleDateString('fr-FR');
                    // Exemple : 02/09/2025
                }
                return p;
            });

            res.render('accueil', { patients });
        });
    });
});

app.post('/patients',(req, res) => {
    const { nom, prenoms, sexe, date_consultation, age, motif, diagnostic, important, prescription } = req.body;

    req.getConnection((err, conn) => {
        if (err) throw err;
        conn.query(
            'INSERT INTO patients SET ?',
            { nom, prenoms, sexe, date_consultation, age, motif, diagnostic, important, prescription },
            (error) => {
                if (error) throw error;
                res.redirect('/accueil');
            }
        );
    });
});

// Export des 5 derniers patients en XLSX
app.get('/export-last5', verifierAuthentification,(req, res) => {
    req.getConnection((err, conn) => {
        if (err) throw err;
        conn.query('SELECT * FROM patients ORDER BY created_at DESC LIMIT 5', async (error, patients) => {
            if (error) throw error;

            const workbook = new excelJS.Workbook();
            const worksheet = workbook.addWorksheet("Derniers Patients");

            worksheet.columns = [
                { header: "ID", key: "id", width: 10 },
                { header: "Nom", key: "nom", width: 20 },
                { header: "sexe",key: "sexe",width:10},
                { header: "Prénoms", key: "prenoms", width: 20 },
                { header: "Date Consultation", key: "date_consultation", width: 15 },
                { header: "Âge", key: "age", width: 5 },
                { header: "Motif", key: "motif", width: 25 },
                { header: "Diagnostic", key: "diagnostic", width: 25 },
                { header: "Important", key: "important", width: 10 },
                { header: "Prescription", key: "prescription", width: 25 }
            ];

            worksheet.addRows(patients);

            res.setHeader("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
            res.setHeader("Content-Disposition", "attachment; filename=patients_last5.xlsx");

            await workbook.xlsx.write(res);
            res.end();
        });
    });
});

// Page tous les patients avec filtres
app.get('/patients', verifierAuthentification,(req, res) => {
    const { nom, important, date } = req.query;
    let sql = "SELECT * FROM patients WHERE 1=1";
    let params = [];

    if (nom) {
        sql += " AND nom LIKE ?";
        params.push('%' + nom + '%');
    }
    if (important) {
        sql += " AND important = ?";
        params.push(important);
    }
    if (date) {
        sql += " AND date_consultation = ?";
        params.push(date);
    }

    req.getConnection((err, conn) => {
        if (err) throw err;
        conn.query(sql, params, (error, patients) => {
            if (error) throw error;
            res.render('patients', { patients });
        });
    });
});

app.get('/export-all',verifierAuthentification, (req, res) => {
    req.getConnection((err, conn) => {
        if (err) throw err;
        conn.query('SELECT * FROM patients', async (error, patients) => {
            if (error) throw error;

            const workbook = new excelJS.Workbook();
            const worksheet = workbook.addWorksheet("Tous les Patients");

            worksheet.columns = [
                { header: "ID", key: "id", width: 10 },
                { header: "Nom", key: "nom", width: 20 },
                { header: "Prénoms", key: "prenoms", width: 20 },
                { header: "sexe",key: "sexe",width:10},
                { header: "Date Consultation", key: "date_consultation", width: 15 },
                { header: "Âge", key: "age", width: 5 },
                { header: "Motif", key: "motif", width: 25 },
                { header: "Diagnostic", key: "diagnostic", width: 25 },
                { header: "Important", key: "important", width: 10 },
                { header: "Prescription", key: "prescription", width: 25 }
            ];

            worksheet.addRows(patients);

            res.setHeader("Content-Type", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet");
            res.setHeader("Content-Disposition", "attachment; filename=patients_all.xlsx");

            await workbook.xlsx.write(res);
            res.end();
        });
    });
});


app.get('/analyse',verifierAuthentification, (req, res) => {
    res.redirect('http://127.0.0.1:8000/');
});

app.get("/extraction",verifierAuthentification, (req, res) => {
  res.render("extraction", { message: null });
});

app.post("/upload", upload.single("fichier"), async (req, res) => {
  try {
    // Préparer le fichier à envoyer à FastAPI
    const filePath = path.join(__dirname, req.file.path);
    const formData = new FormData();
    formData.append("fichier", fs.createReadStream(filePath));

    // Appel à ton API FastAPI (qui tourne sur http://127.0.0.1:8000)
    const response = await axios.post(
      "http://127.0.0.1:8001/enregistrer-patient/",
      formData,
      { headers: formData.getHeaders() }
    );

    res.render("extraction", { message: "✅ " + response.data.message });
  } catch (error) {
    res.render("extraction", { message: "❌ Erreur: " + error.message });
  }
});

// ---------------- Lancer serveur ----------------
app.listen(3000, () => console.log('🚀 Serveur lancé sur http://localhost:3000'));
