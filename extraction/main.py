from extraction import ExtracteurTexte
from structuration import ExtracteurDonneesMedicales
import uvicorn
import pandas as pd



def executer_en_ligne_de_commande():
    """Exécuter l'extraction en ligne de commande"""
    extracteur_texte = ExtracteurTexte()
    extracteur_donnees = ExtracteurDonneesMedicales()
    
    # Demander le chemin du fichier à l'utilisateur
    chemin_fichier = input("Entrez le chemin du fichier à analyser: ")
    chemin_sortie_json = input("Entrez le chemin de sortie JSON (appuyez sur Entrée pour ignorer): ")
    chemin_sortie_csv = input("Entrez le chemin de sortie CSV (appuyez sur Entrée pour ignorer): ")
    
    try:
        # Extraire et traiter le texte
        texte = extracteur_texte.extraire_texte(chemin_fichier)
        
        if not texte.strip():
            print("Aucun texte n'a pu être extrait du fichier.")
            return
        
        texte = extracteur_texte.pretraiter_texte(texte)
        
        # Extraire les données médicales
        donnees = extracteur_donnees.extraire_donnees_medicales(texte)
        donnees["texte_original"] = texte[:1000] + "..." if len(texte) > 1000 else texte
        
        # Créer et afficher le DataFrame
        dataframe = extracteur_donnees.creer_dataframe(donnees)
        print("\nAperçu du DataFrame:")
        print(dataframe.head())
        
        # Sauvegarder les résultats si demandé
        if chemin_sortie_json:
            extracteur_donnees.sauvegarder_en_json(donnees, chemin_sortie_json)
            print(f"\nDonnées sauvegardées en JSON: {chemin_sortie_json}")
        
        if chemin_sortie_csv:
            dataframe_csv = extracteur_donnees.sauvegarder_en_csv(donnees, chemin_sortie_csv)
            print(f"Données sauvegardées en CSV: {chemin_sortie_csv}")
        
        # Afficher les données extraites
        print("\nDonnées extraites:")
        for champ, valeur in donnees.items():
            if champ != "texte_original" and valeur:
                print(f"{champ}: {valeur}")
                
    except Exception as e:
        print(f"Erreur lors du traitement: {e}")

if __name__ == "__main__":
    # Demander à l'utilisateur ce qu'il veut faire
    print("Système d'Extraction de Données Médicales")
    print("1. Exécuter en ligne de commande")
    print("2. Démarrer le serveur API")
    
    choix = input("Choisissez une option (1 ou 2): ")
    
    if choix == "1":
        executer_en_ligne_de_commande()
    elif choix == "2":
        print("Démarrage du serveur API sur http://localhost:8001")
        print("Accédez à http://localhost:8001/docs pour l'interface interactive")
        uvicorn.run("api:app", host="0.0.0.0", port=8001, reload=True)
    else:
        print("Option invalide")