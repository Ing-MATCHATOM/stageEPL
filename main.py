# main.py - Fichier principal pour démarrer l'application FastAPI.

import uvicorn
from fastapi import FastAPI, Request, UploadFile, File
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from api import router as api_router

# Création de l'application FastAPI
app = FastAPI(
    title="Extracteur de Données Médicales",
    description="API pour extraire et structurer des données médicales à partir de fichiers."
)

# Inclure le routeur de l'API (si tu as d'autres routes dans api.py)
app.include_router(api_router)

# Configuration des templates Jinja2
templates = Jinja2Templates(directory="templates")

# Montée du dossier static pour CSS/JS/images
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root(request: Request):
    """
    Point de terminaison racine de l'API.
    Sert la page HTML d'upload.
    """
    return templates.TemplateResponse("upload.html", {"request": request})


if __name__ == "__main__":
    # Lancer le serveur FastAPI
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=True)
