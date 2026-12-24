#!/bin/sh
set -e
git pull --rebase --autostash
git add content
if git diff --cached --quiet; then
  echo "No hay cambios nuevos en content."
else
  git commit -m "Publica entradas"
fi
git push
echo "Enviado. Revisa Actions en un par de minutos."
if grep -rl '^draft: true' content/post; then
  echo "Aviso: las entradas de arriba son borradores y no se ven en el blog."
fi
