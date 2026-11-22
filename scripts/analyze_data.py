"""Run descriptive analysis and generate EDA tables, figures and a short report."""
from __future__ import annotations
import argparse
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data" / "hotel_bookings.csv"
DEFAULT_REPORTS = ROOT / "reports"
LEAD_TIME_BINS = [-1, 7, 30, 90, 180, 365, np.inf]
LEAD_TIME_LABELS = ["0–7", "8–30", "31–90", "91–180", "181–365", "366+"]

def load_data(path: Path) -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Nie znaleziono pliku: {path}. Pobierz hotel_bookings.csv z Kaggle i zapisz w katalogu data/.")
    frame = pd.read_csv(path)
    required = {"is_canceled", "hotel", "lead_time"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"Brakuje wymaganych kolumn: {', '.join(sorted(missing))}")
    if frame["is_canceled"].isna().any() or not frame["is_canceled"].isin([0, 1]).all():
        raise ValueError("is_canceled musi mieć wyłącznie wartości 0 i 1 bez braków.")
    return frame

def save_figures(frame: pd.DataFrame, output_dir: Path) -> dict[str, pd.DataFrame]:
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", palette="deep")
    target = frame["is_canceled"].value_counts().reindex([0, 1], fill_value=0)
    target_pct = target / target.sum() * 100
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(["Nieanulowane", "Anulowane"], target_pct.values, color=["#4C956C", "#D95D39"])
    ax.set(title="Udział anulowanych i nieanulowanych rezerwacji", ylabel="Udział rezerwacji [%]", ylim=(0, 100))
    for bar, count, pct in zip(bars, target.values, target_pct.values):
        ax.annotate(f"{pct:.1f}% (n={count:,})", (bar.get_x() + bar.get_width()/2, bar.get_height()), ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(output_dir / "01_status_rezerwacji.png", dpi=180)
    plt.close(fig)

    hotel = frame.groupby("hotel", observed=True)["is_canceled"].agg(
        odsetek_anulowan="mean", liczba_rezerwacji="size", anulowane="sum"
    )
    hotel["odsetek_anulowan"] *= 100
    order = [name for name in ["City Hotel", "Resort Hotel"] if name in hotel.index]
    fig, ax = plt.subplots(figsize=(7, 5))
    bars = ax.bar(order, hotel.loc[order, "odsetek_anulowan"], color=["#577590", "#F9C74F"][:len(order)])
    ax.set(title="Odsetek anulowań według rodzaju hotelu", ylabel="Anulowane rezerwacje [%]", ylim=(0, 100))
    for bar, name in zip(bars, order):
        row = hotel.loc[name]
        ax.annotate(f"{row['odsetek_anulowan']:.1f}% (n={int(row['liczba_rezerwacji']):,})",
                    (bar.get_x() + bar.get_width()/2, bar.get_height()), ha="center", va="bottom")
    fig.tight_layout()
    fig.savefig(output_dir / "02_anulowania_wedlug_hotelu.png", dpi=180)
    plt.close(fig)

    lead = frame[["lead_time", "is_canceled"]].copy()
    lead["przedzial_lead_time"] = pd.cut(lead["lead_time"], bins=LEAD_TIME_BINS, labels=LEAD_TIME_LABELS, include_lowest=True)
    lead_summary = (lead.groupby("przedzial_lead_time", observed=False)
                    .agg(liczba_rezerwacji=("is_canceled", "size"), anulowane=("is_canceled", "sum"),
                         odsetek_anulowan=("is_canceled", "mean")))
    lead_summary["odsetek_anulowan"] *= 100
    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(lead_summary))
    bars = ax.bar(x, lead_summary["odsetek_anulowan"], color="#577590")
    ax.set_xticks(x, labels=lead_summary.index.astype(str))
    ax.set(title="Anulowania a czas między rezerwacją i przyjazdem", xlabel="Lead time [dni]", ylabel="Anulowane rezerwacje [%]")
    ax.set_ylim(0, 100)
    for bar, (_, row) in zip(bars, lead_summary.iterrows()):
        ax.annotate(f"{row['odsetek_anulowan']:.1f}% (n={int(row['liczba_rezerwacji']):,})",
                    (bar.get_x() + bar.get_width()/2, bar.get_height()), ha="center", va="bottom", fontsize=9)
    fig.tight_layout()
    fig.savefig(output_dir / "03_lead_time_a_anulowanie.png", dpi=180)
    plt.close(fig)
    return {"hotel": hotel, "lead_time": lead_summary}

def analyze(frame: pd.DataFrame, report_dir: Path) -> None:
    report_dir.mkdir(parents=True, exist_ok=True)
    print(f"Liczba rekordów: {len(frame):,}")
    print(f"Liczba kolumn: {frame.shape[1]}")
    print("\nTypy zmiennych:\n", frame.dtypes.to_string())
    frame.dtypes.astype(str).rename("typ").to_csv(report_dir / "typy_zmiennych.csv", index_label="zmienna")
    descriptive = frame.describe(include="all").transpose()
    descriptive.to_csv(report_dir / "statystyki_opisowe.csv", index_label="zmienna")
    print("\nStatystyki opisowe:\n", descriptive.to_string())
    missing = pd.DataFrame({"liczba_brakow": frame.isna().sum(), "procent_brakow": (frame.isna().mean() * 100).round(3)}).sort_values("liczba_brakow", ascending=False)
    missing.to_csv(report_dir / "braki_danych.csv", index_label="zmienna")
    print("\nBraki danych:\n", missing.to_string())
    duplicate_count = int(frame.duplicated().sum())
    print(f"\nLiczba identycznych wierszy: {duplicate_count:,}")
    target = frame["is_canceled"].value_counts().reindex([0, 1], fill_value=0)
    target_df = pd.DataFrame({"status": ["Nieanulowane", "Anulowane"], "liczba": target.values, "procent": (target / len(frame) * 100).round(3).values})
    target_df.to_csv(report_dir / "rozkład_zmiennej_docelowej.csv", index=False)
    summaries = save_figures(frame, report_dir / "figures")
    hotel, lead = summaries["hotel"], summaries["lead_time"]
    high, low = lead["odsetek_anulowan"].idxmax(), lead["odsetek_anulowan"].idxmin()
    hotel_rows = "\n".join(
        f"| {name} | {int(row['liczba_rezerwacji']):,} | {int(row['anulowane']):,} | {row['odsetek_anulowan']:.2f}% |"
        for name, row in hotel.iterrows()
    )
    lead_rows = "\n".join(
        f"| {name} dni | {int(row['liczba_rezerwacji']):,} | {int(row['anulowane']):,} | {row['odsetek_anulowan']:.2f}% |"
        for name, row in lead.iterrows()
    )
    report = f"""# EDA — co widać w danych

Wczytany plik ma **{len(frame):,} rezerwacji i {frame.shape[1]} kolumn**.

## Anulowania

- Anulowano **{int(target.iloc[1]):,} rezerwacji ({target.iloc[1] / len(frame) * 100:.2f}%)**. Pozostałe **{int(target.iloc[0]):,} ({target.iloc[0] / len(frame) * 100:.2f}%)** nie zostały anulowane.

| Hotel | Rezerwacje | Anulowane | Udział anulowań |
|---|---:|---:|---:|
{hotel_rows}

W tym zbiorze City Hotel ma wyższy udział anulowań. To zależność w danych, nie dowód, że sam rodzaj hotelu powoduje anulowanie.

## Lead time

Wraz z dłuższym czasem między rezerwacją a przyjazdem rośnie udział anulowań:

| Lead time | Rezerwacje | Anulowane | Udział anulowań |
|---|---:|---:|---:|
{lead_rows}

W największym przedziale rezerwacji jest mniej, więc jego wynik warto oceniać razem z liczebnością.

## Braki i duplikaty

- Dokładnie powielone wiersze: **{duplicate_count:,}**. Zostawiliśmy je, bo bez identyfikatora rezerwacji nie da się stwierdzić, czy są błędem, czy odrębną rezerwacją.
- Braki są w pliku braki_danych.csv. Nie wypełnialiśmy ich na oko; imputację do modelu trzeba dopasować na danych treningowych.
- Zbiór modelowy pomija reservation_status i reservation_status_date, bo te kolumny zdradzają końcowy status rezerwacji.

## Pliki
Wykresy PNG są w katalogu figures. Typy zmiennych, statystyki opisowe, braki i rozkład celu są zapisane w osobnych plikach CSV.
"""
    (report_dir / "eda_wnioski.md").write_text(report, encoding="utf-8")
    print(f"\nZapisano tabele, wykresy i wnioski w: {report_dir}")

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORTS)
    args = parser.parse_args()
    analyze(load_data(args.input), args.output)

if __name__ == "__main__":
    main()
