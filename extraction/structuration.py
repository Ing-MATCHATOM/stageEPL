import re
import pandas as pd
import json

class ExtracteurDonneesMedicales:
    def __init__(self):
        self.motifs = {
            "nom": r"(?i)(nom|patient|m\.|mr\.|mme|madame|monsieur)[\s:]*([A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-\s]{3,})",
            "prenom": r"(?i)(prénom|prenom)[\s:]*([A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-\s]{3,})",
            "date_naissance": r"(?i)(date de naissance|naissance|né le|née le)[\s:]*([0-9]{1,2}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{4})",
            "age": r"(?i)(âge|age)[\s:]*([0-9]{1,3})",
            "sexe": r"(?i)(sexe)[\s:]*([mfMF])",
            "telephone": r"(?i)(téléphone|tel|phone)[\s:]*([0-9\s\.\-\+\(\)]{8,15})",
            "adresse": r"(?i)(adresse|address)[\s:]*([0-9]*[\s,]*[a-zA-Zéèêëàâäîïôöùûüç\s\',\-]{5,})",
            "diagnostic": r"(?i)(diagnostic|dx|diagnostique)[\s:]*([a-zA-Zéèêëàâäîïôöùûüç0-9\s\-\'\(\)]{5,})",
            "symptomes": r"(?i)(symptômes|symptomes|symptôme|symptome)[\s:]*([a-zA-Zéèêëàâäîïôöùûüç0-9\s\-\'\(\)]{5,})",
            "traitement": r"(?i)(traitement|traitements|médicament|medicament|prescription)[\s:]*([a-zA-Zéèêëàâäîïôöùûüç0-9\s\-\'\(\)]{5,})",
            "allergies": r"(?i)(allergie|allergies|allergique)[\s:]*([a-zA-Zéèêëàâäîïôöùûüç0-9\s\-\'\(\)]{3,})",
            "antecedents": r"(?i)(antécédents|antecedents|antécédent|antecedent|historique médical)[\s:]*([a-zA-Zéèêëàâäîïôöùûüç0-9\s\-\'\(\)]{5,})",
            "groupe_sanguin": r"(?i)(groupe sanguin|groupe)[\s:]*([ABO][\+-])",
            "poids": r"(?i)(poids)[\s:]*([0-9]{2,3}[\.]?[0-9]?)\s*(kg|kilos)",
            "taille": r"(?i)(taille)[\s:]*([0-9]{1,2}[\.]?[0-9]?)\s*(m|cm)",
            "date_consultation": r"(?i)(date de consultation|consultation du|rendez-vous du)[\s:]*([0-9]{1,2}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{4})",
            "medecin": r"(?i)(médecin|medecin|docteur|dr\.)[\s:]*([A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-\s]{3,})",
            "numero_securite_sociale": r"(?i)(numéro de sécurité sociale|n° sécurité sociale|secu)[\s:]*([0-9\s]{15})",
        }
        
        self.mots_cles_medicaux = [
            "patient", "nom", "prénom", "âge", "date de naissance", "sexe",
            "diagnostic", "traitement", "médicament", "posologie", "allergie",
            "antécédents", "symptômes", "examen", "resultats", "prescription",
            "médecin", "date", "consultation", "hospitalisation", "ordonnance",
            "poids", "taille", "tension", "température", "groupe sanguin"
        ]
    
    def extraire_donnees_medicales(self, texte):
        """Extraire les données médicales avec regex"""
        donnees_extraites = {}
        
        for champ, motif in self.motifs.items():
            correspondances = re.findall(motif, texte)
            if correspondances:
                correspondance = correspondances[-1]
                if len(correspondance) == 2:
                    donnees_extraites[champ] = correspondance[1].strip()
                else:
                    donnees_extraites[champ] = correspondance.strip()
            else:
                donnees_extraites[champ] = ""
        
        self._recherche_contextuelle(texte, donnees_extraites)
        
        return donnees_extraites
    
    def _recherche_contextuelle(self, texte, donnees_extraites):
        """Recherche contextuelle pour compléter les informations manquantes"""
        lignes = texte.split('\n')
        
        for i, ligne in enumerate(lignes):
            ligne_minuscules = ligne.lower()
            
            if not donnees_extraites["nom"] and any(mot_cle in ligne_minuscules for mot_cle in ["patient", "nom", "mr", "mme", "monsieur", "madame"]):
                nom_potentiel = re.findall(r'[A-ZÉÈÊËÀÂÄÎÏÔÖÙÛÜÇ\-]{3,}', ligne)
                if nom_potentiel:
                    donnees_extraites["nom"] = nom_potentiel[0]
            
            if not donnees_extraites["date_naissance"] and any(mot_cle in ligne_minuscules for mot_cle in ["né", "née", "naissance"]):
                correspondance_date = re.search(r'([0-9]{1,2}[\/\-\.][0-9]{1,2}[\/\-\.][0-9]{4})', ligne)
                if correspondance_date:
                    donnees_extraites["date_naissance"] = correspondance_date.group(1)
            
            if not donnees_extraites["age"] and any(mot_cle in ligne_minuscules for mot_cle in ["âge", "age", "ans"]):
                correspondance_age = re.search(r'(\d{1,3})\s*(ans|an)?', ligne)
                if correspondance_age:
                    donnees_extraites["age"] = correspondance_age.group(1)
    
    def creer_dataframe(self, donnees):
        """Créer un DataFrame pandas à partir des données extraites"""
        return pd.DataFrame([donnees])
    
    def sauvegarder_en_json(self, donnees, chemin_sortie):
        """Sauvegarder les données extraites en JSON"""
        with open(chemin_sortie, 'w', encoding='utf-8') as f:
            json.dump(donnees, f, ensure_ascii=False, indent=4)
    
    def sauvegarder_en_csv(self, donnees, chemin_sortie):
        """Sauvegarder les données extraites en CSV"""
        df = self.creer_dataframe(donnees)
        
        colonnes_principales = ['nom', 'prenom', 'date_naissance', 'age', 'sexe', 
                               'diagnostic', 'symptomes', 'traitement', 'medecin']
        autres_colonnes = [col for col in df.columns if col not in colonnes_principales]
        colonnes_ordonnees = colonnes_principales + autres_colonnes
        
        df = df[colonnes_ordonnees]
        df.to_csv(chemin_sortie, index=False, encoding='utf-8')
        
        return df