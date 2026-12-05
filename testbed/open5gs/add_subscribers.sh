#!/usr/bin/env bash
# Provisionne 100 abonnés 5G dans la base MongoDB d'Open5GS.
# Chaque abonné partage les mêmes clés K/OPc que le template UERANSIM ue.yaml ;
# seul l'IMSI est incrémenté (999700000000001 .. 999700000000100).
#
# Prérequis : open5gs-dbctl dans le PATH
#   (depuis le dépôt open5gs : misc/db/open5gs-dbctl)
#
# Usage : bash add_subscribers.sh [N]   (N = nombre d'abonnés, défaut 100)
set -euo pipefail

N="${1:-100}"
KEY="465B5CE8B199B49FAA5F0A2EE238A6BC"
OPC="E8ED289DEBA952E4283B54E88E6183CA"
BASE_IMSI="9997000000000"   # + numéro sur 2 chiffres -> 15 chiffres

if ! command -v open5gs-dbctl >/dev/null 2>&1; then
  echo "[ERREUR] open5gs-dbctl introuvable dans le PATH." >&2
  echo "         Copiez misc/db/open5gs-dbctl depuis le dépôt open5gs." >&2
  exit 1
fi

echo "Création de $N abonnés..."
for i in $(seq 1 "$N"); do
  IMSI=$(printf "%s%02d" "$BASE_IMSI" "$i")
  open5gs-dbctl add "$IMSI" "$KEY" "$OPC" >/dev/null
  printf "\r  ajouté : %d/%d (IMSI %s)" "$i" "$N" "$IMSI"
done
echo -e "\n[OK] $N abonnés provisionnés."
echo "Vérification : open5gs-dbctl showall | grep -c imsi"
