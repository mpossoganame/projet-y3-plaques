"""
Automatise la création du dépôt GitHub et l'upload des fichiers.
Usage : python deploy_github.py
"""

import os
import sys
import base64
import json
import urllib.request
import urllib.error
from pathlib import Path

# ============================================================
# CONFIGURATION
# ============================================================
GITHUB_USERNAME = "votre-utilisateur"      # <-- À MODIFIER
GITHUB_TOKEN    = "ghp_xxxxxxxxxxxxxxxx"   # <-- À MODIFIER (token créé à l'étape 0)
REPO_NAME       = "projet-y3-plaques"
REPO_DESCRIPTION = "Y3 — Détection de plaques d'immatriculation (YOLO11n)"

FILES_TO_UPLOAD = [
    "app.py",
    "requirements.txt",
    "best.pt",
    "best_runB.pt",
    "README.md",
]
# ============================================================


def api_request(url, method="GET", data=None, token=None):
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    body = json.dumps(data).encode() if data else None
    if body:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def create_repo():
    print(f"→ Création du dépôt {REPO_NAME}...")
    status, resp = api_request(
        "https://api.github.com/user/repos",
        method="POST",
        data={
            "name": REPO_NAME,
            "description": REPO_DESCRIPTION,
            "private": False,
            "auto_init": False,
        },
        token=GITHUB_TOKEN,
    )
    if status == 201:
        print(f"  ✅ Dépôt créé : {resp['html_url']}")
        return True
    elif status == 422:
        print(f"  ℹ️  Dépôt déjà existant : https://github.com/{GITHUB_USERNAME}/{REPO_NAME}")
        return True
    else:
        print(f"  ❌ Erreur {status} : {resp}")
        return False


def upload_file(filepath):
    """Upload un fichier via l'API contents (base64)."""
    filename = os.path.basename(filepath)
    size_mb = os.path.getsize(filepath) / 1024 / 1024
    print(f"→ Upload {filename} ({size_mb:.1f} Mo)...")

    # Lire et encoder en base64
    with open(filepath, "rb") as f:
        content_b64 = base64.b64encode(f.read()).decode()

    url = f"https://api.github.com/repos/{GITHUB_USERNAME}/{REPO_NAME}/contents/{filename}"

    # Vérifier si le fichier existe déjà (pour mettre à jour)
    status, existing = api_request(url, token=GITHUB_TOKEN)
    payload = {
        "message": f"Ajout de {filename}",
        "content": content_b64,
        "branch": "main",
    }
    if status == 200:
        payload["sha"] = existing["sha"]  # update
        payload["message"] = f"Mise à jour de {filename}"

    status, resp = api_request(url, method="PUT", data=payload, token=GITHUB_TOKEN)
    if status in (200, 201):
        print(f"  ✅ {filename} uploadé")
        return True
    else:
        print(f"  ❌ Erreur {status} : {resp.get('message', resp)}")
        return False


def main():
    print("="*60)
    print("DÉPLOIEMENT GITHUB — Y3 Plaques")
    print("="*60)

    if GITHUB_TOKEN.startswith("ghp_xxxx"):
        print("❌ Modifiez GITHUB_TOKEN et GITHUB_USERNAME en haut du script.")
        sys.exit(1)

    # Vérifier que les fichiers existent
    missing = [f for f in FILES_TO_UPLOAD if not os.path.exists(f)]
    if missing:
        print(f"❌ Fichiers manquants : {missing}")
        sys.exit(1)

    # Créer le dépôt
    if not create_repo():
        sys.exit(1)

    # Attendre 2 s (propagation GitHub)
    import time
    time.sleep(2)

    # Uploader les fichiers
    print("\n→ Upload des fichiers...")
    for f in FILES_TO_UPLOAD:
        upload_file(f)

    print("\n" + "="*60)
    print(f"✅ Terminé !")
    print(f"   Dépôt : https://github.com/{GITHUB_USERNAME}/{REPO_NAME}")
    print("="*60)
    print("\n⚠️  Étape manuelle restante : déploiement Streamlit Cloud")
    print("   1. https://share.streamlit.io")
    print("   2. Continue with GitHub")
    print("   3. Create app → choisir votre dépôt → app.py → Deploy")


if __name__ == "__main__":
    main()