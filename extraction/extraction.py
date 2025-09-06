import os
import re
import PyPDF2
import docx
import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import speech_recognition as sr

class ExtracteurTexte:
    def __init__(self):
        pass
    
    def extraire_texte_depuis_pdf(self, chemin_fichier):
        """Extraire le texte d'un fichier PDF"""
        texte = ""
        try:
            with open(chemin_fichier, 'rb') as fichier:
                lecteur = PyPDF2.PdfReader(fichier)
                for page in lecteur.pages:
                    texte += page.extract_text() + "\n"
        except Exception as e:
            print(f"Erreur lors de l'extraction PDF: {e}")
        return texte
    
    def extraire_texte_depuis_docx(self, chemin_fichier):
        """Extraire le texte d'un fichier Word"""
        texte = ""
        try:
            doc = docx.Document(chemin_fichier)
            for paragraphe in doc.paragraphs:
                texte += paragraphe.text + "\n"
        except Exception as e:
            print(f"Erreur lors de l'extraction DOCX: {e}")
        return texte
    
    def extraire_texte_depuis_image(self, chemin_fichier):
        """Extraire le texte d'une image ou PDF scanné avec OCR"""
        texte = ""
        try:
            if chemin_fichier.lower().endswith(('.png', '.jpg', '.jpeg')):
                texte = pytesseract.image_to_string(Image.open(chemin_fichier), lang='fra')
            elif chemin_fichier.lower().endswith('.pdf'):
                images = convert_from_path(chemin_fichier)
                for image in images:
                    texte += pytesseract.image_to_string(image, lang='fra') + "\n"
        except Exception as e:
            print(f"Erreur lors de l'extraction OCR: {e}")
        return texte
    
    def extraire_texte_depuis_audio(self, chemin_fichier):
        """Extraire le texte d'un fichier audio"""
        texte = ""
        try:
            reconnaisseur = sr.Recognizer()
            with sr.AudioFile(chemin_fichier) as source:
                donnees_audio = reconnaisseur.record(source)
                texte = reconnaisseur.recognize_google(donnees_audio, language='fr-FR')
        except Exception as e:
            print(f"Erreur lors de l'extraction audio: {e}")
        return texte
    
    def extraire_texte(self, chemin_fichier):
        """Extraire le texte en fonction du type de fichier"""
        extension_fichier = os.path.splitext(chemin_fichier)[1].lower()
        
        if extension_fichier == '.pdf':
            texte = self.extraire_texte_depuis_pdf(chemin_fichier)
            if len(texte.strip()) < 50:
                texte = self.extraire_texte_depuis_image(chemin_fichier)
        elif extension_fichier == '.docx':
            texte = self.extraire_texte_depuis_docx(chemin_fichier)

        elif extension_fichier == '.doc':
            raise ValueError("⚠️ Les fichiers .doc (Word 97-2003) ne sont pas encore supportés. "
                            "Merci de les convertir en .docx avant import.")
        elif extension_fichier in ['.txt']:
            with open(chemin_fichier, 'r', encoding='utf-8') as fichier:
                texte = fichier.read()
        elif extension_fichier in ['.png', '.jpg', '.jpeg']:
            texte = self.extraire_texte_depuis_image(chemin_fichier)
        elif extension_fichier in ['.wav', '.mp3']:
            texte = self.extraire_texte_depuis_audio(chemin_fichier)
        else:
            raise ValueError(f"Format de fichier non supporté: {extension_fichier}")
        
        return texte
    
    def pretraiter_texte(self, texte):
        """Nettoyer et prétraiter le texte"""
        texte = re.sub(r'\s+', ' ', texte)
        texte = re.sub(r'[^\w\sàâäéèêëîïôöùûüçÀÂÄÉÈÊËÎÏÔÖÙÛÜÇ.,;:!?()\-\/\']', ' ', texte)
        return texte.strip()