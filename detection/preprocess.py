"""
Chargement et nettoyage du dataset CIC-IDS-2017.

Le dataset CIC-IDS-2017 fournit ~80 caractéristiques statistiques par flux
réseau, avec une colonne 'Label' (BENIGN ou le type d'attaque). Ce module
centralise les étapes communes aux détecteurs DDoS et MITM :
nettoyage, binarisation du label, split train/test et normalisation.
"""
from __future__ import annotations

import argparse
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler


def load_dataset(csv_path: str) -> pd.DataFrame:
    """Charge un CSV CIC-IDS-2017 et nettoie les anomalies classiques."""
    # Certains fichiers contiennent des octets non-UTF8 -> encoding tolérant.
    df = pd.read_csv(csv_path, encoding="latin1", low_memory=False)

    # Les noms de colonnes du dataset comportent des espaces parasites.
    df.columns = df.columns.str.strip()

    # Remplacer les valeurs infinies (fréquentes dans les ratios de débit)
    # puis supprimer les lignes incomplètes.
    df = df.replace([np.inf, -np.inf], np.nan)
    df = df.dropna()

    return df


def binarize_label(df: pd.DataFrame, label_col: str = "Label",
                   benign_value: str = "BENIGN") -> pd.DataFrame:
    """Transforme le label multi-classe en binaire : 0 = BENIGN, 1 = attaque."""
    if label_col not in df.columns:
        raise KeyError(
            f"Colonne de label '{label_col}' introuvable. "
            f"Colonnes disponibles : {list(df.columns)[-5:]} ..."
        )
    df = df.copy()
    df["y"] = (df[label_col].astype(str).str.upper().str.strip()
               != benign_value.upper()).astype(int)
    return df


def build_feature_matrix(df: pd.DataFrame, label_col: str = "Label"):
    """Sépare X (features numériques) et y (label binaire)."""
    # On ne garde que les colonnes numériques comme features.
    drop_cols = [c for c in (label_col, "y") if c in df.columns]
    X = df.drop(columns=drop_cols)
    X = X.select_dtypes(include=[np.number])
    y = df["y"]
    return X, y


def prepare(csv_path: str, label_col: str = "Label",
            test_size: float = 0.3, random_state: int = 42, scale: bool = True):
    """Pipeline complet : CSV -> (X_train, X_test, y_train, y_test, feature_names)."""
    df = load_dataset(csv_path)
    df = binarize_label(df, label_col=label_col)
    X, y = build_feature_matrix(df, label_col=label_col)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    if scale:
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)
    else:
        X_train, X_test = X_train.values, X_test.values

    return X_train, X_test, y_train.values, y_test.values, list(X.columns)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inspection rapide d'un CSV CIC-IDS-2017")
    parser.add_argument("--data", required=True, help="Chemin vers le CSV")
    parser.add_argument("--label", default="Label", help="Nom de la colonne label")
    args = parser.parse_args()

    df = load_dataset(args.data)
    df = binarize_label(df, label_col=args.label)
    print(f"Lignes : {len(df):,}")
    print(f"Features numériques : {df.select_dtypes(include=[np.number]).shape[1]}")
    print("Répartition du label binaire :")
    print(df["y"].value_counts().rename({0: "BENIGN", 1: "ATTAQUE"}))
