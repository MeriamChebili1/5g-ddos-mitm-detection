"""
Détection des attaques DDoS — entraînement et comparaison de 3 modèles.

Reproduit la démarche du rapport : trois algorithmes supervisés entraînés sur
CIC-IDS-2017, comparés en précision ET en temps de traitement.

  - Decision Tree  : rapide, faible latence
  - Random Forest  : robuste, non linéaire, mais coûteux
  - XGBoost        : boosting, meilleur compromis précision/latence

Usage :
    python3 train_ddos.py --data detection/data/Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import joblib
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, classification_report, confusion_matrix)

try:
    from xgboost import XGBClassifier
    HAS_XGB = True
except ImportError:
    HAS_XGB = False

from preprocess import prepare

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
RESULTS_DIR = HERE / "results"


def get_models():
    """Instancie les modèles à comparer (XGBoost inclus si disponible)."""
    models = {
        "Decision Tree": DecisionTreeClassifier(random_state=42),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, n_jobs=-1, random_state=42),
    }
    if HAS_XGB:
        models["XGBoost"] = XGBClassifier(
            n_estimators=100, max_depth=6, learning_rate=0.3,
            eval_metric="logloss", n_jobs=-1, random_state=42)
    else:
        print("[!] xgboost non installé : modèle ignoré (pip install xgboost)")
    return models


def train_and_evaluate(models, X_train, X_test, y_train, y_test):
    """Entraîne chaque modèle et mesure précision + temps d'entraînement."""
    results = {}
    for name, model in models.items():
        print(f"\n=== {name} ===")
        start = time.perf_counter()
        model.fit(X_train, y_train)
        train_time = time.perf_counter() - start

        y_pred = model.predict(X_test)
        metrics = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred, zero_division=0),
            "recall": recall_score(y_test, y_pred, zero_division=0),
            "f1": f1_score(y_test, y_pred, zero_division=0),
            "train_time_s": round(train_time, 2),
        }
        results[name] = metrics

        print(f"Accuracy  : {metrics['accuracy']*100:.2f} %")
        print(f"Precision : {metrics['precision']*100:.2f} %")
        print(f"Recall    : {metrics['recall']*100:.2f} %")
        print(f"F1-score  : {metrics['f1']*100:.2f} %")
        print(f"Temps     : {metrics['train_time_s']} s")
        print("Matrice de confusion :")
        print(confusion_matrix(y_test, y_pred))
        print(classification_report(y_test, y_pred,
                                    target_names=["BENIGN", "DDoS"],
                                    zero_division=0))

        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        slug = name.lower().replace(" ", "_")
        joblib.dump(model, MODELS_DIR / f"ddos_{slug}.joblib")

    return results


def main():
    parser = argparse.ArgumentParser(description="Entraînement détection DDoS")
    parser.add_argument("--data", required=True, help="CSV CIC-IDS-2017 (DDoS)")
    parser.add_argument("--label", default="Label")
    parser.add_argument("--test-size", type=float, default=0.3)
    args = parser.parse_args()

    print(f"Chargement du dataset : {args.data}")
    X_train, X_test, y_train, y_test, _ = prepare(
        args.data, label_col=args.label, test_size=args.test_size)
    print(f"Train : {len(y_train):,} flux | Test : {len(y_test):,} flux")

    models = get_models()
    results = train_and_evaluate(models, X_train, X_test, y_train, y_test)

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out = RESULTS_DIR / "ddos_metrics.json"
    out.write_text(json.dumps(results, indent=2))
    print(f"\n[OK] Métriques enregistrées -> {out}")


if __name__ == "__main__":
    main()
