import mysql.connector
from config import DATABASE_CONFIG

def insert_medical_data(
    Nom_patient,
    Prenom_patient,
    Sexe_patient,
    Age_patient,
    Date_consultation,
    Motif_consultation,
    Diagnostic,
    Cas_important,
    Prescription
):
    """
    Insère un patient dans la base MySQL.
    """
    try:
        conn = mysql.connector.connect(**DATABASE_CONFIG)
        cursor = conn.cursor()
        
        query = """
        INSERT INTO patients (
            nom, prenoms, sexe, age, date_consultation,
            motif, diagnostic, important, prescription
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(query, (
            Nom_patient,
            Prenom_patient,
            Sexe_patient,
            Age_patient,
            Date_consultation,
            Motif_consultation,
            Diagnostic,
            Cas_important,
            Prescription
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        print("✅ Patient inséré avec succès")
    except Exception as e:
        print(f"❌ Erreur lors de l'insertion : {e}")
