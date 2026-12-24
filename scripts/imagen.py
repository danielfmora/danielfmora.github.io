"""Copia una imagen (sin metadatos de ubicación) a la carpeta de la entrada abierta."""
import pathlib, re, struct, sys, unicodedata

def limpiar_jpg(d):
    out, i, giro = bytearray(), 2, None
    while i + 4 <= len(d) and d[i] == 0xFF:
        m = d[i + 1]
        if m == 0xDA:  # datos de la imagen: se copia hasta el primer fin
            fin = d.find(b"\xff\xd9", i)
            out += d[i:fin + 2] if fin >= 0 else d[i:]
            break
        n = struct.unpack(">H", d[i + 2:i + 4])[0]
        seg = d[i:i + 2 + n]
        if m == 0xE1 and seg[4:10] == b"Exif\0\0":
            t = seg[10:]
            e = "<" if t[:2] == b"II" else ">"
            p = struct.unpack(e + "I", t[4:8])[0]
            for k in range(struct.unpack(e + "H", t[p:p + 2])[0]):
                c = p + 2 + 12 * k
                if struct.unpack(e + "H", t[c:c + 2])[0] == 0x0112:
                    giro = struct.unpack(e + "H", t[c + 8:c + 10])[0]
        icc = m == 0xE2 and seg[4:15] == b"ICC_PROFILE"
        if icc or not (0xE1 <= m <= 0xED or m == 0xFE):
            out += seg
        i += 2 + n
    exif = b""
    if giro:  # se conserva solo la orientación
        x = b"Exif\0\0MM\0*" + struct.pack(">IHHHIHHI", 8, 1, 0x0112, 3, 1, giro, 0, 0)
        exif = b"\xff\xe1" + struct.pack(">H", len(x) + 2) + x
    return b"\xff\xd8" + exif + bytes(out)

def limpiar_png(d):
    out, i = bytearray(d[:8]), 8
    while i + 8 <= len(d):
        n = struct.unpack(">I", d[i:i + 4])[0]
        if d[i + 4:i + 8] not in (b"eXIf", b"tEXt", b"zTXt", b"iTXt"):
            out += d[i:i + 12 + n]
        i += 12 + n
    return bytes(out)

entrada = pathlib.Path(sys.argv[1])
origen = pathlib.Path(sys.argv[2].strip().strip("\"'").replace("\\ ", " ")).expanduser()
uso = sys.argv[3]
if entrada.name != "index.md":
    sys.exit("Abre primero el index.md de la entrada.")
if not origen.is_file():
    sys.exit(f"No encuentro la imagen: {origen}")
datos = origen.read_bytes()
if datos[:2] == b"\xff\xd8":
    datos, ext = limpiar_jpg(datos), ".jpg"
elif datos[:8] == b"\x89PNG\r\n\x1a\n":
    datos, ext = limpiar_png(datos), ".png"
else:
    sys.exit("Solo acepto JPG o PNG. Si es HEIC, expórtala como JPEG desde Vista Previa.")
plano = unicodedata.normalize("NFKD", origen.stem).encode("ascii", "ignore").decode().lower()
base = re.sub(r"[^a-z0-9]+", "-", plano).strip("-") or "imagen"
destino, n = entrada.parent / (base + ext), 2
while destino.exists():
    destino, n = entrada.parent / f"{base}-{n}{ext}", n + 1
destino.write_bytes(datos)
print("Copiada:", destino)

texto = entrada.read_text(encoding="utf-8")
if uso == "portada":
    partes = texto.split("---\n", 2)
    if len(partes) < 3:
        sys.exit("No encontré el encabezado; agrega la línea image a mano.")
    cabeza = re.sub(r"^image:.*\n", "", partes[1], flags=re.M) + f'image: "{destino.name}"\n'
    entrada.write_text("---\n".join(["", cabeza, partes[2]]), encoding="utf-8")
    print("Quedó como portada.")
else:
    entrada.write_text(texto.rstrip("\n") + f"\n\n![]({destino.name})\n", encoding="utf-8")
    print("Agregada al final del texto; muévela donde quieras.")
