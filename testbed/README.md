# Testbed 5G — Open5GS + UERANSIM

Mise en place du cœur de réseau 5G, du RAN simulé, du provisioning des
abonnés et du monitoring. Deux machines virtuelles :

| VM | Rôle | OS | Ressources |
|----|------|----|-----------| 
| **VM1** | Cœur 5G (Open5GS) + UERANSIM + MongoDB + Prometheus/Grafana | Ubuntu 22.04 LTS | 16 Go RAM, 2 vCPU |
| **VM2** | Poste d'audit (attaques) | Kali Linux | 4 Go RAM, 2 vCPU |

Les deux VM sont sur le **même réseau interne** (host-only / NAT réseau) afin
que VM2 puisse atteindre l'interface du cœur et le tunnel `ogstun`.

---

## 1. VM1 — Installation du cœur Open5GS

```bash
# MongoDB (base des abonnés)
sudo apt update
sudo apt install -y gnupg curl
curl -fsSL https://pgp.mongodb.com/server-6.0.asc | \
  sudo gpg -o /usr/share/keyrings/mongodb-server-6.0.gpg --dearmor
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-6.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/6.0 multiverse" | \
  sudo tee /etc/apt/sources.list.d/mongodb-org-6.0.list
sudo apt update && sudo apt install -y mongodb-org
sudo systemctl enable --now mongod

# Open5GS (paquets officiels)
sudo add-apt-repository -y ppa:open5gs/latest
sudo apt update && sudo apt install -y open5gs
```

Référence : <https://open5gs.org/open5gs/docs/guide/01-quickstart/>

### Autoriser le trafic des UE vers l'extérieur (NAT sur ogstun)
```bash
sudo sysctl -w net.ipv4.ip_forward=1
sudo iptables -t nat -A POSTROUTING -s 10.45.0.0/16 ! -o ogstun -j MASQUERADE
```

---

## 2. VM1 — Installation d'UERANSIM

```bash
sudo apt install -y make gcc g++ libsctp-dev lksctp-tools iproute2 cmake git
git clone https://github.com/aligungr/UERANSIM
cd UERANSIM && make
```

Référence : <https://github.com/aligungr/UERANSIM>

Copier ensuite les fichiers de config fournis ici :
- `ueransim/gnb.yaml`  → configuration du gNB (adapter `linkIp`, `ngapIp`, `gtpIp` à l'IP de VM1, et `amfConfigs.address` à l'AMF).
- `ueransim/ue.yaml`   → template d'UE (IMSI, clés K/OPc).

---

## 3. Provisionnement des 100 abonnés

Chaque UE doit exister dans la base MongoDB d'Open5GS avec le même IMSI/K/OPc
que dans UERANSIM. Le script `open5gs/add_subscribers.sh` crée 100 abonnés
automatiquement.

```bash
# Installer l'utilitaire de gestion de la base Open5GS
git clone https://github.com/open5gs/open5gs
sudo cp open5gs/misc/db/open5gs-dbctl /usr/local/bin/
sudo chmod +x /usr/local/bin/open5gs-dbctl

# Créer les 100 abonnés (IMSI 999700000000001 .. 100)
bash open5gs/add_subscribers.sh
```

---

## 4. Lancement

```bash
# 1) Démarrer le cœur (déjà en service via systemd, sinon) :
sudo systemctl restart open5gs-amfd open5gs-smfd open5gs-upfd

# 2) gNB
cd UERANSIM && ./build/nr-gnb -c <chemin>/gnb.yaml

# 3) 100 UE (voir open5gs/run_ues.sh pour le lancement en masse)
sudo ./build/nr-ue -c <chemin>/ue.yaml -n 100
```

La réussite est confirmée lorsque les sessions PDU s'établissent et que chaque
UE reçoit une IP du subnet `10.45.0.0/16`.

---

## 5. Monitoring (Prometheus + Grafana)

Open5GS expose des métriques (format Prometheus) sur `:9090` via son metrics
exporter. Voir [`monitoring/README.md`](monitoring/README.md).

```bash
# Prometheus
./prometheus --config.file=monitoring/prometheus.yml
# Grafana : importer monitoring/grafana/open5gs_dashboard.json
```

KPIs suivis : **sessions UE actives**, **paquets / 15 s**, **CPU AMF/UPF**,
**débit sur ogstun**.
