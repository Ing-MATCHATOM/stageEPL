# Ce module utilise des expressions régulières (regex) pour structurer les données médicales.

import re
from datetime import datetime

def normalize_text(text: str) -> str:
    """
    Normalise le texte brut pour le rendre compatible avec les regex.
    :param text: Texte brut.
    :return: Texte normalisé.
    """
    # Remplacer les caractères spéciaux ou séparateurs par des espaces ou des deux-points
    text = text.replace("=", ":").replace("-", ":").replace("\t", " ")
    # Supprimer les espaces multiples
    text = " ".join(text.split())
    return text

def structure_data(text: str) -> dict:
    """
    Applique des expressions régulières pour extraire des champs de données spécifiques
    et les renvoie sous forme de dictionnaire.
    :param text: Texte brut extrait.
    :return: Dictionnaire structuré des données.
    """
    # Initialisation des données structurées
    data = {
        "Nom": None,
        "Prénom": None,
        "Sexe": None,
        "Age": None,
        "Date de consultation": None,
        "Motif de consultation": None,
        "Diagnostic": None,
        "Cas important": "non",
        "Prescription": None
    }

    # Expressions régulières pour extraire les champs
    regex_patterns = {
        "Nom": r"(?:Nom|Patient|Nom du patient)\s*[:=\-]?\s*([A-Za-zÀ-ÿ-]+)",
        "Prénom": r"(?:Prénom|Nom complet)\s*[:=\-]?\s*([A-Za-zÀ-ÿ-]+)",
        "Sexe": r"(?:Sexe|Genre)\s*[:=\-]?\s*(Homme|Femme|H|F)",
        "Age": r"(?:Age|Âge)\s*[:=\-]?\s*(\d+)\s*ans?",
        "Date de consultation": r"(?:Date de consultation|Date)\s*[:=\-]?\s*(\d{2}/\d{2}/\d{4})",
        "Motif de consultation": r"(?:Motif de consultation|Motif)\s*[:=\-]?\s*(.*?)Diagnostic",
        "Diagnostic": r"(?:Diagnostic|Verdict)\s*[:=\-]?\s*(.*?)(?:Cas important|Prescription)",
        "Cas important": r"(?:Cas important)\s*[:=\-]?\s*(oui|non)",
        "Prescription": r"(?:Prescription|Traitement)\s*[:=\-]?\s*(.*)"
    }

    # Appliquer les regex pour chaque champ
    for key, pattern in regex_patterns.items():
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            # Nettoyage des données extraites
            data[key] = match.group(1).strip()
            # Cas particulier pour "Cas important"
            if key == "Cas important" and match.group(1).strip().lower() == "oui":
                data[key] = "oui"
            # Cas particulier pour "Sexe"
            elif key == "Sexe":
                sex = data[key].lower()
                if sex in ['h', 'homme']:
                    data[key] = 'M'
                elif sex in ['f', 'femme']:
                    data[key] = 'F'
            elif key == "Date de consultation":
                # Conversion JJ/MM/AAAA -> YYYY-MM-DD pour MySQL
                try:
                    data[key] = datetime.strptime(data[key], "%d/%m/%Y").strftime("%Y-%m-%d")
                except Exception:
                    pass  # Si échec, on garde la valeur brute
                    

    return data