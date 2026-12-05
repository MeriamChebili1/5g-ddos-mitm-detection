"""
Détection des attaques Man-in-the-Middle (MITM).

Reproduit la démarche du rapport : deux modèles supervisés comparés sur un
dataset étiqueté (CIC-IDS-2017 enrichi d'un scénario Telesurgery / MITM).

  - Random Forest       : référence, meilleure exactitude
  - Logistic Regression : très rapide, légèrement moins précise

Le cas d'usage visé est la téléchirurgie (URLLC) : l'intégrité des commandes
de contrôle est vitale, d'où l'exigence d'un détecteur sans faux négatifs.

Usage :
    python3 train_mitm.py --data detection/data/mitm_dataset.csv
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, classification_report, confusion_matrix)

from preprocess import prepare

HERE = Path(__file__).resolve().parent
MODELS_DIR = HERE / "models"
RESULTS_DIR = HERE / "results"


def get_models():
    return {
        "Random Forest": RandomForestClassifier(
            n_estimators=100, n_jobs=-1, random_state=42),
        "Logistic Regression": LogisticRegression(
            max_iter=1000, n_jobs=-1, random_state=42),
    }


def train_and_evaluate(models, X_train, X_test, y_train, y_test):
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
        print(f"Temps     : {metrics['train_time_s']} s")
        print("Matrice de confusion :")
        print(confusion_matrix(y_test, y_pred))
        print(classification_report(y_test, y_pred,
                                    target_names=["SAIN", "MITM"],
                                    zero_division=0))

        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        slug = name.lower().replace(" ", "_")
        joblib.dump(model, MODELS_DIR / f"mitm_{slug}.joblib")

    return results


def main():
    parser = argparse.ArgumentParser(description="Entraînement détection MITM")
    parser.add_argument("--data", required=True,
                        help="CSV étiqueté (SAIN / MITM)")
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
    out = RESULTS_DIR / "mitm_metrics.json"
    out.write_text(json.dumps(results, indent=2))
    print(f"\n[OK] Métriques enregistrées -> {out}")


if __name__ == "__main__":
    main()
