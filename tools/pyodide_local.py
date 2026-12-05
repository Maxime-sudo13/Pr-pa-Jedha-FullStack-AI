"""Copie dans dist/py/ le cœur de Pyodide et les seuls paquets dont les leçons ont besoin.

Pourquoi : l'hébergement des artefacts Claude autorise le script pyodide.js venant du CDN, mais bloque
tous les téléchargements suivants (moteur WebAssembly, bibliothèque standard, numpy, pandas…).
Servis depuis l'artefact lui-même, ils sont autorisés. GitHub Pages n'a pas ce blocage : sans
dossier py/, l'application utilise le CDN.

Utilisation : python tools/pyodide_local.py <dossier pyodide extrait de pyodide-0.28.3.tar.bz2>
(archive : https://github.com/pyodide/pyodide/releases/download/0.28.3/pyodide-0.28.3.tar.bz2)
"""
import json, os, shutil, sys

SOURCE = sys.argv[1]
DEST = os.path.join(os.path.dirname(__file__), "..", "dist", "py")
RACINES = ["matplotlib", "numpy", "pandas", "pydantic", "scikit-learn", "scipy", "sqlite3"]
COEUR = ["pyodide.js", "pyodide.asm.js", "pyodide.asm.wasm", "python_stdlib.zip", "pyodide-lock.json"]

lock = json.load(open(os.path.join(SOURCE, "pyodide-lock.json")))
paquets = lock["packages"]
norm = lambda n: n.lower().replace("_", "-")
index = {norm(k): k for k in paquets}
a_voir, gardes = list(RACINES), set()
while a_voir:
    n = index[norm(a_voir.pop())]
    if n not in gardes:
        gardes.add(n)
        a_voir += paquets[n].get("depends", [])

shutil.rmtree(DEST, ignore_errors=True)
os.makedirs(DEST)
fichiers = COEUR + [paquets[n]["file_name"] for n in sorted(gardes)]
# Le visualiseur d'artefacts refuse de servir les .zip et .whl (erreur 415) : on leur ajoute « .wasm ».
# Le contenu ne change pas ; app.js redirige les demandes de Pyodide vers ces noms.
noms = [f + ".wasm" if f.endswith((".zip", ".whl")) else f for f in fichiers]
for f, n in zip(fichiers, noms):
    shutil.copy2(os.path.join(SOURCE, f), os.path.join(DEST, n))
taille = sum(os.path.getsize(os.path.join(DEST, n)) for n in noms)
print(f"dist/py : {len(noms)} fichiers, {taille / 1e6:.1f} Mo ({len(gardes)} paquets)")
