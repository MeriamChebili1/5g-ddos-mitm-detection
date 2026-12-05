# Monitoring — Prometheus + Grafana

## Activer l'exporter de métriques Open5GS
Open5GS peut exposer ses métriques au format Prometheus. Dans les fichiers de
configuration (`/etc/open5gs/amf.yaml`, `smf.yaml`, `upf.yaml`), vérifier la
section `metrics` :

```yaml
metrics:
  server:
    - address: 127.0.0.1
      port: 9090        # 9091 pour smf, 9092 pour upf
```
Puis redémarrer les services : `sudo systemctl restart open5gs-amfd open5gs-smfd open5gs-upfd`.

## Prometheus
```bash
# Télécharger Prometheus puis :
./prometheus --config.file=prometheus.yml
# Interface : http://localhost:9090
```

## Grafana
```bash
sudo apt install -y grafana
sudo systemctl enable --now grafana-server
# http://localhost:3000  (admin/admin)
```
1. Ajouter Prometheus comme source de données (`http://localhost:9090`).
2. Importer `grafana/open5gs_dashboard.json`.

## KPIs visualisés
- **Active UE Sessions** — nombre de sessions PDU actives (stable à 100 en baseline, chute sous attaque).
- **Packets per 15 second** — volume de paquets (pic massif à l'établissement des PDU).
- **CPU AMF / UPF** — charge des fonctions réseau lors de l'injection de trafic malveillant.
