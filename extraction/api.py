from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, FileResponse
from extraction import ExtracteurTexte
from structuration import ExtracteurDonneesMedicales
import tempfile
import os
import mysql.connector
from datetime import datetime

app = FastAPI(
    title="API d'Extraction de Données Médicales",
    description="API pour extraire et structurer les données médicales depuis divers formats de fichiers"
)

# Configuration BD
DB_CONFIG = {
    'host': 'localhost',
    'database': 'stage2',
    'user': 'root',
    'password': ''
}

# Instances d'extracteurs
extracteur_texte = ExtracteurTexte()
extracteur_donnees = ExtracteurDonneesMedicales()


#          EXTRACTION SIMPLE

@app.post("/extraire-donnees/")
async def extraire_donnees(fichier: UploadFile = File(...)):
    _, extension = os.path.splitext(fichier.filename)
    if not extension:
        raise HTTPException(status_code=400, detail="Le fichier doit avoir une extension valide")

    with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as fichier_temporaire:
        contenu = await fichier.read()
        fichier_temporaire.write(contenu)
        chemin_fichier = fichier_temporaire.name
    
    try:
        texte = extracteur_texte.extraire_texte(chemin_fichier)
        texte = extracteur_texte.pretraiter_texte(texte)

        if not texte.strip():
            raise HTTPException(status_code=400, detail="Impossible d'extraire le texte du fichier")

        donnees = extracteur_donnees.extraire_donnees_medicales(texte)
        donnees["texte_original"] = texte[:1000] + "..." if len(texte) > 1000 else texte

        dataframe = extracteur_donnees.creer_dataframe(donnees)

        return JSONResponse(content={
            "message": "Données extraites avec succès",
            "donnees": donnees,
            "apercu_dataframe": dataframe.head().to_dict()
        })
    finally:
        if os.path.exists(chemin_fichier):
            os.remove(chemin_fichier)


#          EXPORT CSV

@app.post("/exporter-csv/")
async def exporter_csv(fichier: UploadFile = File(...)):
    _, extension = os.path.splitext(fichier.filename)
    if not extension:
        raise HTTPException(status_code=400, detail="Le fichier doit avoir une extension valide")

    with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as fichier_temporaire_entree:
        contenu = await fichier.read()
        fichier_temporaire_entree.write(contenu)
        chemin_fichier_entree = fichier_temporaire_entree.name
    
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as fichier_temporaire_sortie:
        chemin_fichier_sortie = fichier_temporaire_sortie.name
    
    try:
        texte = extracteur_texte.extraire_texte(chemin_fichier_entree)
        texte = extracteur_texte.pretraiter_texte(texte)
        donnees = extracteur_donnees.extraire_donnees_medicales(texte)

        extracteur_donnees.sauvegarder_en_csv(donnees, chemin_fichier_sortie)

        return FileResponse(
            chemin_fichier_sortie, 
            media_type="text/csv", 
            filename="donnees_medicales_extraites.csv"
        )
    finally:
        if os.path.exists(chemin_fichier_entree):
            os.remove(chemin_fichier_entree)

@app.post("/enregistrer-patient/")
async def enregistrer_patient(fichier: UploadFile = File(...)):
    _, extension = os.path.splitext(fichier.filename)
    if not extension:
        extension = ".pdf"  # fallback par défaut

    with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as fichier_temporaire:
        contenu = await fichier.read()
        fichier_temporaire.write(contenu)
        chemin_temp = fichier_temporaire.name
    
    try:
        # Extraction et structuration
        texte = extracteur_texte.extraire_texte(chemin_temp)
        texte = extracteur_texte.pretraiter_texte(texte)
        donnees = extracteur_donnees.extraire_donnees_medicales(texte)

        # Mapping avec table patients
        patient = {
            "nom": donnees.get("nom", "Inconnu"),
            "prenoms": donnees.get("prenom", "Inconnu"),
            "sexe": donnees.get("sexe", "M").upper() if donnees.get("sexe") else "M",
            "date_consultation": donnees.get("date_consultation") or datetime.today().strftime("%Y-%m-%d"),
            "age": int(donnees.get("age", 0)),
            "motif": donnees.get("motif", ""),
            "diagnostic": donnees.get("diagnostic", ""),
            "important": donnees.get("important", "non"),
            "prescription": donnees.get("traitement", "")
        }

        # Insertion BD
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor()
        sql = """
            INSERT INTO patients 
            (nom, prenoms, Sexe, date_consultation, age, motif, diagnostic, important, prescription)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        cursor.execute(sql, tuple(patient.values()))
        conn.commit()
        cursor.close()
        conn.close()

        return {"message": "Patient enregistré avec succès", "donnees": patient}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur: {str(e)}")

    finally:
        if os.path.exists(chemin_temp):
            os.remove(chemin_temp)


@app.get("/")
async def accueil():
    return {
        "message": "Bienvenue dans l'API d'extraction de données médicales",
        "endpoints": {
            "extraire-donnees": "POST /extraire-donnees/",
            "exporter-csv": "POST /exporter-csv/",
            "enregistrer-patient": "POST /enregistrer-patient/"
        }
    }
