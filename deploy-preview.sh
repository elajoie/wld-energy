#!/bin/sh
# Builds the marked draft and uploads it to https://lajoie.de/wld/ with lftp.
# Only touches public_html/wld/. lftp asks for the password.
set -eu
cd "$(dirname "$0")"
python3 build.py --preview wld
lftp -p 22 -u lajoie sftp://www304.your-server.de -e "${LFTP_PRE:-}set cmd:fail-exit yes; cd public_html; mkdir -p -f wld; mirror -R --delete --verbose preview/wld/ wld/; bye"
echo "Done. Check https://lajoie.de/wld/"
