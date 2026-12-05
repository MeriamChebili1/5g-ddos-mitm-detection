#!/usr/bin/env bash
# Lance en masse les 100 UE UERANSIM à partir du template ue.yaml.
# UERANSIM gère l'incrément d'IMSI via l'option -n.
#
# Usage : sudo bash run_ues.sh /chemin/vers/UERANSIM /chemin/vers/ue.yaml [N]
set -euo pipefail

UERANSIM_DIR="${1:?Chemin vers le dossier UERANSIM requis}"
UE_CONF="${2:?Chemin vers ue.yaml requis}"
N="${3:-100}"

cd "$UERANSIM_DIR"
echo "Lancement de $N UE à partir de $UE_CONF ..."
sudo ./build/nr-ue -c "$UE_CONF" -n "$N"
