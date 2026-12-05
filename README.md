# Détection intelligente des attaques DDoS et MITM en 5G

Laboratoire d'audit de sécurité 5G couplé à de la détection d'intrusion par
Machine Learning. Un cœur de réseau 5G (**Open5GS**) et un RAN simulé
(**UERANSIM**) sont déployés en machines virtuelles, supervisés par
**Prometheus / Grafana**. Des attaques par saturation (DoS/DDoS) et
d'interception (MITM) sont lancées depuis **Kali Linux**, puis détectées par
des modèles de ML entraînés sur le jeu de données **CIC-IDS-2017**.

> ### À propos de ce dépôt
> Il s'agit d'une **réimplémentation personnelle** d'un mini-projet
> académique réalisé à l'ENIG (Système de Communications, 2025-2026).
> Le projet d'origine et son rapport sont l'œuvre de
> **Ranim Chaabanne** et **Meriam Chebili**, encadrées par
> Mme. Emna Ben Slimane. Ce dépôt reprend, restructure et documente leur
> travail à des fins d'apprentissage ; il ne revendique pas la paternité du
> concept original.

---

## Architecture

```
┌───────────────────────────── VM1 : Cœur réseau + simulation ─────────────────────────────┐
│                                                                                           │
│   UERANSIM (gNB)  ──SCTP(N2)──►  Open5GS 5GC  ◄──►  MongoDB (abonnés : IMSI, K, OPc)       │
│        │                        (AMF, SMF, UPF,                                            │
│   UERANSIM (100 × nr-ue)         AUSF, UDM, ...)                                           │
│        │                                                                                   │
│     ogstun (10.45.0.0/16)        Prometheus  ──►  Grafana  (KPIs temps réel)               │
└──────────────────────────────────────────┬────────────────────────────────────────────────┘
                                            │  réseau virtuel interne
┌───────────────────────────── VM2 : Audit / attaque ────────────────────────┴──────────────┐
│   Kali Linux  :  hping3 (UDP flood / DoS-DDoS)  ·  scapy (ARP spoof / MITM)  ·  Nmap        │
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

| Composant | Rôle |
|-----------|------|
| **Open5GS** | Cœur de réseau 5G (SBA) : AMF, SMF, UPF, AUSF, UDM |
| **UERANSIM** | Simulation du gNB et de 100 UE |
| **MongoDB** | Base des abonnés (IMSI, clés K/OPc) |
| **Prometheus + Grafana** | Collecte et visualisation des KPIs (sessions actives, paquets, CPU) |
| **Kali Linux** | Poste d'audit : génération des attaques |
| **Scikit-learn / XGBoost** | Détection par Machine Learning |

---

## Structure du dépôt

```
5g-ddos-mitm-detection/
├── detection/              # Partie IA — détection par Machine Learning
│   ├── preprocess.py       # Chargement + nettoyage CIC-IDS-2017
│   ├── train_ddos.py       # Decision Tree / Random Forest / XGBoost
│   ├── train_mitm.py       # Random Forest / Logistic Regression
│   ├── evaluate.py         # Tableaux comparatifs + graphes
│   ├── models/             # Modèles entraînés (.joblib) — généré
│   └── results/            # Métriques + figures — généré
├── testbed/                # Mise en place du réseau 5G
│   ├── ueransim/           # gnb.yaml, ue.yaml (template)
│   ├── open5gs/            # provisioning des 100 abonnés
│   └── monitoring/         # prometheus.yml + dashboard Grafana
├── attacks/                # Scénarios d'audit (lab isolé uniquement)
│   ├── udp_flood.sh        # DoS/DDoS via hping3
│   └── mitm_arp_spoof.py   # MITM via ARP spoofing (scapy)
├── docs/                   # Déposer ici report.pdf
├── requirements.txt
└── README.md
```

---

## Partie IA — démarrage rapide

### 1. Installer les dépendances
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Récupérer le dataset
Télécharger **CIC-IDS-2017** (version « MachineLearningCVE ») depuis Kaggle :
<https://www.kaggle.com/datasets/chethuhn/network-intrusion-dataset>
puis placer les CSV dans `detection/data/`. Pour la détection DDoS, le fichier
utilisé est `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`.

### 3. Entraîner et évaluer
```bash
# Détection DDoS : Decision Tree, Random Forest, XGBoost
python3 detection/train_ddos.py --data detection/data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv

# Détection MITM : Random Forest, Logistic Regression
python3 detection/train_mitm.py --data detection/data/mitm_dataset.csv

# Tableau comparatif + graphes récapitulatifs
python3 detection/evaluate.py
```

---

## Résultats attendus (reproduction du rapport)

### Détection DDoS

| Modèle | Accuracy | Temps d'entraînement |
|--------|:--------:|:--------------------:|
| **XGBoost** | **99.95 %** | 1.31 s |
| Random Forest | 99.93 % | 9.23 s |
| Decision Tree | 99.80 % | 0.73 s |

> XGBoost offre le meilleur compromis précision/latence. Decision Tree reste
> le plus rapide (idéal pour une détection à très faible latence), Random
> Forest le plus coûteux en calcul.

### Détection MITM

| Modèle | Accuracy | Temps d'entraînement |
|--------|:--------:|:--------------------:|
| **Random Forest** | **100.00 %** | 0.23 s |
| Logistic Regression | 99.32 % | 0.01 s |

> Random Forest est la référence pour l'intégrité du MITM ; la régression
> logistique est quasi instantanée mais présente un risque minime de faux
> négatifs.

*(Les valeurs exactes dépendent du dataset et du matériel ; le pipeline
reproduit la démarche et les ordres de grandeur du rapport d'origine.)*

---

## Testbed 5G — mise en place

Voir [`testbed/README.md`](testbed/README.md) pour l'installation complète
d'Open5GS + UERANSIM, le provisioning des 100 abonnés et la configuration du
monitoring.

---

## Avertissement

Les scripts du dossier `attacks/` sont destinés **exclusivement** à un
laboratoire virtuel isolé, dont vous êtes propriétaire, à des fins
pédagogiques. Toute utilisation sur un réseau ou des équipements que vous
n'êtes pas explicitement autorisé à auditer est illégale.

## Licence
MIT — voir [`LICENSE`](LICENSE).
