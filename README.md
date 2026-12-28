# Croatie Collection

Album de cartes familial, protégé par un code. Tout le contenu (photos, vidéo, textes, jeu) est chiffré en AES-256-GCM ; seul l'écran du code est lisible.

- `index.html` : écran du code et déchiffrement ; `f/` : contenu chiffré ; `sw.js` : jeu hors ligne.
- `outils/ouvrir.py` : retrouve les sources et les photos avec le code, dans un dossier **hors du dépôt**.
- `outils/construire.py` puis `outils/icones.py` : reconstruisent l'appli.
- `android/` : appli Android (elle ouvre seulement l'adresse du jeu) ; GitHub la fabrique et la signe (`.github/workflows/apk.yml`), `outils/test_apk.py` la vérifie.

**Ne jamais ajouter ici** : le code, la clé, une photo, une vidéo ou un texte de carte non chiffrés.
