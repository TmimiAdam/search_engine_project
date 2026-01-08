# search_engine_project

Structure minimale d'un projet de moteur de recherche local.

Arborescence créée:

search_engine_project/
├── data/                  # Place your .txt, .pdf, .xlsx, .html files here
│   ├── document.pdf
│   ├── data.xlsx
│   └── test.txt
├── src/
│   ├── server.py          # Le serveur Flask minimal qui recherche dans les .txt
│   └── client.py          # Client CLI qui interroge le serveur
├── requirements.txt       # Dépendances (flask, requests)
└── README.md              # Cette documentation

Usage rapide:

1. Installer les dépendances (de préférence dans un venv):

    pip install -r requirements.txt

2. Lancer le serveur:

    python3 src/server.py

3. Dans un autre terminal, exécuter le client et saisir une requête ou la passer en argument:

    python3 src/client.py "moteur"

Limites:
- Le serveur actuel ne lit que les fichiers `.txt` dans `data/`.
- Les fichiers PDF/XLSX sont présents comme placeholders. Intégrer leur parsing nécessite des bibliothèques additionnelles (PyPDF2, openpyxl, etc.).

Contribuer:
- Remplacez les placeholders par de vrais fichiers et étendez `src/server.py` pour indexer d'autres formats.
