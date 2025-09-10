from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import pandas as pd
from datetime import datetime
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import io
import base64
import mysql.connector
from mysql.connector import Error

app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
CORS(app)

# Configuration de la base de données
DB_CONFIG = {
    'host': 'localhost',
    'database': 'stage2',
    'user': 'root',
    'password': ''
}

def get_db_connection():
    """Établit une connexion à la base de données MySQL"""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        print("Connexion à la base de données réussie!")
        return connection
    except Error as e:
        print(f"Erreur de connexion à la base de données: {e}")
        return None

def fetch_patients_data(date_debut=None, date_fin=None):
    """Récupère les données des patients avec filtrage par date"""
    connection = get_db_connection()
    if connection is None:
        return None
    
    try:
        query = """
        SELECT 
            nom, prenoms, date_consultation, age, motif, diagnostic, 
            important, Sexe, created_at
        FROM patients
        WHERE 1=1
        """
        params = []
        
        # Ajouter les filtres de date si spécifiés
        if date_debut:
            query += " AND date_consultation >= %s"
            params.append(date_debut)
        if date_fin:
            query += " AND date_consultation <= %s"
            params.append(date_fin)
            
        query += " ORDER BY date_consultation DESC"
        
        df = pd.read_sql(query, connection, params=params if params else None)
        print(f"{len(df)} enregistrements récupérés pour la période {date_debut} à {date_fin}")
        return df
    except Error as e:
        print(f"Erreur lors de la récupération des données: {e}")
        return None
    finally:
        if connection.is_connected():
            connection.close()

def basic_statistics(df):
    """Calcule les statistiques de base du DataFrame avec normalisation."""
    if df is None or df.empty:
        return {}

    # Normaliser Sexe
    df['Sexe'] = (
        df['Sexe']
        .astype(str)
        .str.strip()
        .str.upper()
        .replace({
            'MASCULIN': 'M',
            'FEMININ': 'F',
            'H': 'M',
            'F': 'F'
        })
    )

    # Normaliser important
    df['important'] = (
        df['important']
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({
            '1': 'oui',
            '0': 'non',
            'true': 'oui',
            'false': 'non',
            'vrai': 'oui',
            'faux': 'non'
        })
    )

    # Normaliser âge (forcer en numérique)
    df['age'] = pd.to_numeric(df['age'], errors='coerce')

    stats = {
        "Nombre total de consultations": len(df),
        "Période analysée": f"{df['date_consultation'].min()} au {df['date_consultation'].max()}",
        "Âge moyen": f"{df['age'].mean():.1f} ans" if df['age'].notna().any() else "Non disponible",
        "Âge minimum": f"{df['age'].min()} ans" if df['age'].notna().any() else "Non disponible",
        "Âge maximum": f"{df['age'].max()} ans" if df['age'].notna().any() else "Non disponible",
        "Nombre d'hommes": len(df[df['Sexe'] == 'M']),
        "Nombre de femmes": len(df[df['Sexe'] == 'F']),
        "Sexe non spécifié": len(df[~df['Sexe'].isin(['M', 'F'])]),
        "Cas importants": len(df[df['important'] == "oui"]),
        "Cas non importants": len(df[df['important'] == "non"])
    }
    return stats


def top_diagnostics(df, top_n=10):
    """Retourne les diagnostics les plus fréquents."""
    if df is None or df.empty:
        return {}
    
    df['diagnostic'] = df['diagnostic'].fillna('Non spécifié')
    diagnostics = df['diagnostic'].str.split(r'[,+]').explode().str.strip()
    return diagnostics.value_counts().head(top_n).to_dict()

def top_symptoms(df, top_n=10):
    """Retourne les symptômes les plus fréquents."""
    if df is None or df.empty:
        return {}
    
    df['motif'] = df['motif'].fillna('Non spécifié')
    symptoms = (df['motif']
               .str.split(',')
               .explode()
               .str.strip()
               .replace('', pd.NA)
               .dropna()
               .str.lower()
               .str.replace(r'[^\w\s-]', '', regex=True))
    return symptoms.value_counts().head(top_n).to_dict()

def monthly_consultations_plot(df):
    """Génère un graphique d'évolution mensuelle des consultations avec dates normalisées."""
    if df is None or df.empty:
        return ""

    try:
        # Normaliser les dates
        df['date_dt'] = pd.to_datetime(df['date_consultation'], errors='coerce')
        df = df.dropna(subset=['date_dt'])

        if df.empty:
            return ""

        # Regrouper par mois
        df = df.set_index('date_dt').sort_index()
        monthly = df.resample('M').size()

        # Plot
        fig, ax = plt.subplots(figsize=(12, 6))
        monthly.plot(kind='line', marker='o', ax=ax, color='#4a6fa5', linewidth=2)
        plt.title("Évolution Mensuelle des Consultations", fontsize=16, pad=20)
        plt.xlabel("Mois")
        plt.ylabel("Nombre de consultations")
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        buffer = io.BytesIO()
        plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close(fig)
        return img_base64
    except Exception as e:
        print(f"Erreur lors de la génération du graphique: {e}")
        return ""

@app.route('/')
def home():
    """Affiche l'interface HTML principale."""
    return render_template('visualisation.ejs')

@app.route('/analyser', methods=['GET'])
def analyser():
    """Endpoint pour analyser les données avec filtrage par date."""
    try:
        # Récupérer les paramètres de date
        date_debut = request.args.get('date_debut')
        date_fin = request.args.get('date_fin')
        
        print(f"Analyse demandée pour la période: {date_debut} à {date_fin}")
        
        df = fetch_patients_data(date_debut, date_fin)
        
        if df is None:
            return jsonify({'error': 'Erreur de connexion à la base de données'}), 500
        
        if df.empty:
            return jsonify({'error': 'Aucune donnée trouvée pour cette période'}), 404

        result = {
            'statistiques': basic_statistics(df),
            'top_diagnostics': top_diagnostics(df),
            'top_symptomes': top_symptoms(df),
            'courbe_consultations': monthly_consultations_plot(df),
            'periode': {
                'date_debut': date_debut,
                'date_fin': date_fin
            }
        }

        print("Analyse terminée avec succès!")
        return jsonify(result)

    except Exception as e:
        print(f"Erreur générale: {e}")
        return jsonify({'error': f"Erreur lors du traitement: {str(e)}"}), 500

if __name__ == "__main__":
    from waitress import serve
    print("Démarrage de l'API Flask avec Waitress (Production)...")
    serve(app, host="127.0.0.1", port=8000)