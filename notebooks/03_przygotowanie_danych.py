"""Przygotowanie wspólnego, powtarzalnego podziału danych dla modeli.

Uruchom z katalogu głównego projektu:
    python notebooks/03_przygotowanie_danych.py

Oryginalny CSV pozostaje bez zmian. Wyniki trafiają do data/processed/ (folder ignorowany przez Git).
"""
from pathlib import Path
import json
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data" / "hotel_bookings.csv"
OUTPUT = ROOT / "data" / "processed"
TARGET = "is_canceled"
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Te kolumny opisują wynik rezerwacji albo informacje powstałe po jej utworzeniu.
# Nie powinny być użyte do prognozy anulowania w chwili rezerwacji.
LEAKAGE_COLUMNS = [
    "reservation_status",
    "reservation_status_date",
    "booking_changes",
    "days_in_waiting_list",
    "assigned_room_type",
]
# Agent i company to identyfikatory kategorii, nie zmienne liczbowe.
ID_COLUMNS = ["agent", "company"]


def main():
    if not SOURCE.is_file():
        raise FileNotFoundError(
            f"Brak {SOURCE}. Pobierz hotel_bookings.csv zgodnie z data/README.md."
        )

    df = pd.read_csv(SOURCE)
    required = {TARGET, "stays_in_weekend_nights", "stays_in_week_nights"}
    missing_columns = sorted(required - set(df.columns))
    if missing_columns:
        raise ValueError(f"Brak wymaganych kolumn: {missing_columns}")
    if df[TARGET].isna().any() or not df[TARGET].isin([0, 1]).all():
        raise ValueError(f"{TARGET} musi zawierać wyłącznie 0 i 1, bez braków.")

    source_rows = len(df)
    exact_duplicates = int(df.duplicated().sum())
    df = df.drop_duplicates().reset_index(drop=True)

    # Długość pobytu jest użytecznym celem EDA i cechą dostępną przy rezerwacji.
    df["total_nights"] = (
        pd.to_numeric(df["stays_in_weekend_nights"], errors="coerce")
        + pd.to_numeric(df["stays_in_week_nights"], errors="coerce")
    )

    # Identyfikatory agentów i firm traktujemy jako kategorie.
    for col in ID_COLUMNS:
        if col in df.columns:
            df[col] = df[col].astype("string")

    drop_columns = [col for col in LEAKAGE_COLUMNS if col in df.columns]
    X = df.drop(columns=[TARGET, *drop_columns])
    y = df[TARGET].astype("int8")

    # Najpierw dzielimy rekordy, potem dopasowujemy uzupełnianie braków tylko na train.
    train_idx, test_idx = train_test_split(
        df.index,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    X_train = X.loc[train_idx].copy()
    X_test = X.loc[test_idx].copy()
    y_train = y.loc[train_idx]
    y_test = y.loc[test_idx]

    categorical = X_train.select_dtypes(include=["object", "string", "category"]).columns
    numeric = X_train.columns.difference(categorical)

    for col in categorical:
        X_train[col] = X_train[col].fillna("__BRAK__")
        X_test[col] = X_test[col].fillna("__BRAK__")

    for col in numeric:
        median = X_train[col].median()
        # Awaryjnie obsłuż kolumnę całkowicie pustą w zbiorze treningowym.
        if pd.isna(median):
            median = 0
        X_train[col] = X_train[col].fillna(median)
        X_test[col] = X_test[col].fillna(median)

    train = X_train.assign(**{TARGET: y_train})
    test = X_test.assign(**{TARGET: y_test})
    OUTPUT.mkdir(parents=True, exist_ok=True)
    train.to_csv(OUTPUT / "train.csv", index=False)
    test.to_csv(OUTPUT / "test.csv", index=False)

    summary = {
        "source_rows": source_rows,
        "exact_duplicates_removed": exact_duplicates,
        "rows_after_deduplication": len(df),
        "train_rows": len(train),
        "test_rows": len(test),
        "test_size": TEST_SIZE,
        "random_state": RANDOM_STATE,
        "target": TARGET,
        "excluded_leakage_columns": drop_columns,
        "features": list(X.columns),
        "train_cancellation_rate": round(float(y_train.mean()), 6),
        "test_cancellation_rate": round(float(y_test.mean()), 6),
        "adr_negative_values_retained_for_review": int(
            (pd.to_numeric(df["adr"], errors="coerce") < 0).sum()
        ) if "adr" in df.columns else None,
    }
    (OUTPUT / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Wiersze wejściowe: {source_rows}")
    print(f"Usunięte identyczne duplikaty: {exact_duplicates}")
    print(f"Train: {len(train)} | test: {len(test)} | seed: {RANDOM_STATE}")
    print(f"Udział anulowań — train: {y_train.mean():.2%}, test: {y_test.mean():.2%}")
    print(f"Zapisano: {OUTPUT / 'train.csv'}, {OUTPUT / 'test.csv'}")


if __name__ == "__main__":
    main()
