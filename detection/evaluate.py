"""
Synthèse comparative des modèles DDoS et MITM.

Lit les fichiers de métriques produits par train_ddos.py / train_mitm.py,
affiche un tableau récapitulatif et génère des graphes (accuracy et temps
d'entraînement) dans detection/results/.
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # backend sans affichage (serveur / headless)
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"


def load_metrics(filename: str) -> dict | None:
    path = RESULTS_DIR / filename
    if not path.exists():
        print(f"[!] {filename} introuvable — lancez d'abord le script d'entraînement.")
        return None
    return json.loads(path.read_text())


def print_table(title: str, metrics: dict):
    print(f"\n{'='*60}\n{title}\n{'='*60}")
    print(f"{'Modèle':<22}{'Accuracy':>10}{'Precision':>11}"
          f"{'Recall':>9}{'Temps(s)':>10}")
    print("-" * 62)
    for name, m in metrics.items():
        print(f"{name:<22}{m['accuracy']*100:>9.2f}%{m['precision']*100:>10.2f}%"
              f"{m['recall']*100:>8.2f}%{m['train_time_s']:>10}")


def plot_comparison(metrics: dict, title: str, outfile: str):
    names = list(metrics.keys())
    acc = [metrics[n]["accuracy"] * 100 for n in names]
    times = [metrics[n]["train_time_s"] for n in names]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.5))
    fig.suptitle(title, fontsize=13, fontweight="bold")

    bars1 = ax1.bar(names, acc, color="#2e7d32")
    ax1.set_title("Accuracy (%)")
    ax1.set_ylim(min(acc) - 0.3 if acc else 0, 100.2)
    ax1.bar_label(bars1, fmt="%.2f", padding=3)
    ax1.tick_params(axis="x", rotation=15)

    bars2 = ax2.bar(names, times, color="#ef6c00")
    ax2.set_title("Temps d'entraînement (s)")
    ax2.bar_label(bars2, fmt="%.2f", padding=3)
    ax2.tick_params(axis="x", rotation=15)

    fig.tight_layout(rect=[0, 0, 1, 0.95])
    out = RESULTS_DIR / outfile
    fig.savefig(out, dpi=130)
    plt.close(fig)
    print(f"[OK] Graphe -> {out}")


def main():
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    ddos = load_metrics("ddos_metrics.json")
    if ddos:
        print_table("COMPARAISON — Détection DDoS", ddos)
        plot_comparison(ddos, "Comparaison des modèles — DDoS", "ddos_comparison.png")

    mitm = load_metrics("mitm_metrics.json")
    if mitm:
        print_table("COMPARAISON — Détection MITM", mitm)
        plot_comparison(mitm, "Comparaison des modèles — MITM", "mitm_comparison.png")

    if not ddos and not mitm:
        print("\nAucune métrique trouvée. Lancez train_ddos.py et/ou train_mitm.py.")


if __name__ == "__main__":
    main()
