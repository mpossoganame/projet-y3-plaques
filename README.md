\# 🚗 Y3 — Détection de plaques d'immatriculation



Application de détection de plaques d'immatriculation basée sur \*\*YOLO11n\*\* (Ultralytics).



\## 📊 Performances



| Modèle | Précision | Rappel | mAP50 | mAP50-95 |

|---|---|---|---|---|

| \*\*Run A — Pré-entraîné COCO\*\* | 0.874 | 0.871 | \*\*0.895\*\* | 0.495 |

| Run B — Scratch | 0.933 | 0.708 | 0.811 | 0.399 |



\## 🎯 Fonctionnalités



\- Détection en temps réel de plaques d'immatriculation

\- Seuil de confiance ajustable

\- Choix du modèle (pré-entraîné vs scratch)

\- Recadrage automatique des plaques détectées

\- Export de l'image annotée



\## 🚀 Lancer en local



```bash

pip install -r requirements.txt

streamlit run app.py

