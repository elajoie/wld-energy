#!/bin/sh
# Builds the preview and uploads it by SFTP to https://lajoie.de/wld/
# Only writes to the wld folder; nothing else on the site is touched.
# If the web root isn't public_html:  WEBROOT=other/path ./deploy-preview.sh
set -eu
cd "$(dirname "$0")"
HOST="${HOST:-lajoie@www304.your-server.de}"
WEBROOT="${WEBROOT:-public_html}"
python3 build.py --preview wld
# -b stops at the first error; BatchMode=no still allows a password prompt
if ! sftp -oBatchMode=no -b - ${SFTP_OPTS:-} "$HOST" <<EOF
cd $WEBROOT
ls -l index.html
put -r preview/wld
bye
EOF
then echo "Upload failed." >&2; exit 1; fi
echo "Done. Check https://lajoie.de/wld/"
