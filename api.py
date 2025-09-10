from fastapi import APIRouter, UploadFile, File, HTTPException
from extraction import extract_from_pdf, extract_from_word, extract_from_image, extract_from_text
from structuration import structure_data
from db_utils import insert_medical_data

router = APIRouter()

def normalize_text(text: str) -> str:
    """
    Normalise le texte brut pour le rendre compatible avec les regex.
    :param text: Texte brut.
    :return: Texte normalisé.
    """
    text = text.replace("=", ":").replace("-", ":").replace("\t", " ")
    text = " ".join(text.split())
    return text

@router.post("/extract/")
async def extract_and_structure(file: UploadFile = File(...)):
    try:
        # Détecter le type de fichier
        file_extension = file.filename.split(".")[-1].lower()

        # Lire le contenu du fichier
        content = await file.read()

        # Extraction selon le type
        if file_extension == "pdf":
            text = extract_from_pdf(file.file)
        elif file_extension == "docx":
            text = extract_from_word(file.file)
        elif file_extension in ["png", "jpg", "jpeg"]:
            text = extract_from_image(content)
        elif file_extension == "txt":
            text = extract_from_text(file.file)
        else:
            raise HTTPException(status_code=400, detail="Type de fichier non pris en charge.")

        # Normaliser + structurer
        normalized_text = normalize_text(text)
        structured_data = structure_data(normalized_text)

        # Enregistrement DB
        insert_medical_data(
            Nom_patient=structured_data.get("Nom"),
            Prenom_patient=structured_data.get("Prénom"),
            Sexe_patient=structured_data.get("Sexe"),
            Age_patient=structured_data.get("Age"),
            Date_consultation=structured_data.get("Date de consultation"),
            Motif_consultation=structured_data.get("Motif de consultation"),
            Diagnostic=structured_data.get("Diagnostic"),
            Cas_important=structured_data.get("Cas important"),
            Prescription=structured_data.get("Prescription")
        )

        # 👉 Réponse adaptée au front
        return {
            "status": "success",
            "detail": "Patient inséré dans la base",
            "data": structured_data
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Erreur lors de l'extraction : {e}"
        )
