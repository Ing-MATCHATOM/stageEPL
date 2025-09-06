# Configuration de l'extracteur de données médicales

MOTIFS_REGEX = {
    "nom": r"(?i)(nom|patient|m\.|mr\.|mme|madame|monsieur)[\s:]*([A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-\s]{3,})",
    "prenom": r"(?i)(prénom|prenom)[\s:]*([A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-\s]{3,})",
    "date_naissance": r"(?i)(date de naissance|naissance|né le|née le)[\s:]*([0-9]{1,2}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{4})",
    "age": r"(?i)(âge|age)[\s:]*([0-9]{1,3})",
    "sexe": r"(?i)(sexe)[\s:]*([mfMF])",
}

MOTS_CLES_MEDICAUX = [
    "patient", "nom", "prénom", "âge", "date de naissance", "sexe",
    "diagnostic", "traitement", "médicament", "posologie", "allergie"
]

PARAMETRES_API = {
    "hote": "0.0.0.0",
    "port": 8000,
    "titre": "API d'Extraction de Données Médicales",
    "description": "API pour extraire et structurer les données médicales depuis divers formats de fichiers"
}