# Ce module gère l'extraction de texte à partir de différents formats de fichiers.

from PyPDF2 import PdfReader
from PIL import Image
import pytesseract
import docx
import io

def extract_from_pdf(file_path: str) -> str:
    """
    Extrait le texte d'un fichier PDF.
    :param file_path: Chemin vers le fichier PDF.
    :return: Texte extrait.
    """
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        return f"Erreur lors de l'extraction du PDF : {e}"

def extract_from_word(file_path: str) -> str:
    """
    Extrait le texte d'un fichier Word (.docx).
    :param file_path: Chemin vers le fichier Word.
    :return: Texte extrait.
    """
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
        return text
    except Exception as e:
        return f"Erreur lors de l'extraction du Word : {e}"

def extract_from_image(file_bytes: bytes) -> str:
    """
    Utilise l'OCR (Tesseract) pour extraire le texte d'une image.
    :param file_bytes: Octets de l'image.
    :return: Texte extrait.
    """
    try:
        image = Image.open(io.BytesIO(file_bytes))
        return pytesseract.image_to_string(image, lang='fra')
    except Exception as e:
        return f"Erreur lors de l'extraction de l'image (OCR) : {e}"

def extract_from_text(file_path: str) -> str:
    """
    Lit le contenu d'un fichier texte (.txt).
    :param file_path: Chemin vers le fichier texte.
    :return: Contenu du fichier.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        return f"Erreur lors de l'extraction du fichier texte : {e}"