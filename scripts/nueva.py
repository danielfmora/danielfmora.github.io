import datetime, json, pathlib, re, shutil, subprocess, sys, unicodedata

titulo, tipo = sys.argv[1].strip(), sys.argv[2]
if not titulo:
    sys.exit("Falta el título.")
ahora = datetime.datetime.now().astimezone().replace(microsecond=0)
plano = unicodedata.normalize("NFKD", titulo).encode("ascii", "ignore").decode().lower()
slug = re.sub(r"[^a-z0-9]+", "-", plano).strip("-") or "entrada"
carpeta = pathlib.Path("content/post") / f"{ahora:%Y-%m-%d}-{slug}"
archivo = carpeta / "index.md"
if archivo.exists():
    sys.exit(f"Ya existe: {archivo}")
carpeta.mkdir(parents=True, exist_ok=True)
lineas = ["---", f"title: {json.dumps(titulo, ensure_ascii=False)}",
          f"date: {ahora.isoformat()}", f'slug: "{slug}"']
if tipo == "haiku":
    lineas.append('tags: ["haiku"]')
lineas += ["draft: true", "---", "", ""]
archivo.write_text("\n".join(lineas), encoding="utf-8")
print("Creada:", archivo)
if shutil.which("code"):
    subprocess.run(["code", "-r", str(archivo)])
