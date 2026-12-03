# Monta dist/colhedora-cana.zip para publicar como jogo HTML5 no navegador.
# O index.html do zip é o documento completo; só entram os arquivos que a página carrega.
# Uso: py -3 ferramentas/empacotar.py
import os, zipfile, glob

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RAIZ)
CAB = ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
       '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n')
corpo = open("index.html", encoding="utf-8").read()
arqs = (glob.glob("data/*.json") + glob.glob("models/*.json") + glob.glob("img/*.webp") + glob.glob("sons/*.mp3"))
os.makedirs("dist", exist_ok=True)
saida = os.path.join("dist", "colhedora-cana.zip")
with zipfile.ZipFile(saida, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("index.html", CAB + corpo + "\n</html>")
    for a in sorted(arqs):
        z.write(a, a.replace("\\", "/"))
print(saida, len(arqs) + 1, "arquivos", round(os.path.getsize(saida) / 1e6, 1), "MB")
