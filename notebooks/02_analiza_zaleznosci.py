"""EDA anulowania rezerwacji: raport, tabele i wykresy.

Uruchom z katalogu głównego projektu po pobraniu data/hotel_bookings.csv:
    python notebooks/02_analiza_zaleznosci.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "hotel_bookings.csv"
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"
TABLES = REPORTS / "tables"
sns.set_theme(style="whitegrid")

MONTHS_EN = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTHS_PL = [
    "styczeń", "luty", "marzec", "kwiecień", "maj", "czerwiec",
    "lipiec", "sierpień", "wrzesień", "październik", "listopad", "grudzień",
]
MONTH_LABELS = dict(zip(MONTHS_EN, MONTHS_PL))


def summarize(frame, column, labels=None):
    work = frame[[column, "is_canceled"]].dropna().copy()
    if labels is not None:
        work[column] = work[column].map(labels).fillna(work[column].astype(str))
    result = (
        work.groupby(column, observed=False)["is_canceled"]
        .agg(rezerwacje="size", anulowane="sum", odsetek_anulowan="mean")
        .reset_index()
    )
    result["odsetek_anulowan"] *= 100
    return result


def save_bar(table, label_col, title, filename, xlabel=None, rotate=0):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(table[label_col].astype(str), table["odsetek_anulowan"], color="#4472C4")
    ax.set(title=title, ylabel="Anulowane rezerwacje [%]", xlabel=xlabel or label_col)
    ax.tick_params(axis="x", labelrotation=rotate)
    ax.set_ylim(0, max(10, float(table["odsetek_anulowan"].max()) * 1.15))
    fig.tight_layout()
    fig.savefig(FIGURES / filename, dpi=180)
    plt.close(fig)


def markdown_table(table, rename=None, digits=2):
    display = table.copy()
    if rename:
        display = display.rename(columns=rename)
    for col in display.select_dtypes(include="number"):
        if col == "Anulowane [%]":
            display[col] = display[col].map(lambda x: f"{x:.{digits}f}%")
    return display.to_markdown(index=False)


def main():
    if not DATA.is_file():
        raise FileNotFoundError(f"Brak {DATA}. Pobierz plik zgodnie z data/README.md.")
    FIGURES.mkdir(parents=True, exist_ok=True)
    TABLES.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DATA)
    source_column_count = df.shape[1]
    required = {"is_canceled", "hotel", "lead_time", "adr", "arrival_date_month",
                "stays_in_weekend_nights", "stays_in_week_nights"}
    missing_cols = sorted(required - set(df.columns))
    if missing_cols:
        raise ValueError(f"Brak wymaganych kolumn: {missing_cols}")
    if df["is_canceled"].isna().any() or not df["is_canceled"].isin([0, 1]).all():
        raise ValueError("is_canceled musi zawierać wyłącznie 0 i 1.")

    df["total_nights"] = (
        pd.to_numeric(df["stays_in_weekend_nights"], errors="coerce")
        + pd.to_numeric(df["stays_in_week_nights"], errors="coerce")
    )
    duplicate_count = int(df.duplicated().sum())
    cancel_rate = float(df["is_canceled"].mean() * 100)
    missing = df.isna().sum().rename("braki").to_frame()
    missing["udział [%]"] = df.isna().mean() * 100
    missing = missing.query("braki > 0").sort_values("braki", ascending=False)
    missing_table = missing.reset_index(names="zmienna").head(12)
    missing_table.to_csv(TABLES / "braki_danych.csv", index=False)

    target = (
        df["is_canceled"].value_counts().reindex([0, 1], fill_value=0)
        .rename_axis("is_canceled").rename("rezerwacje").reset_index()
    )
    target["udział [%]"] = target["rezerwacje"] / len(df) * 100
    target.to_csv(TABLES / "status_rezerwacji.csv", index=False)

    hotel = summarize(df, "hotel")
    hotel.to_csv(TABLES / "anulowania_hotel.csv", index=False)

    lead_bins = [-1, 0, 7, 30, 90, 180, 365, np.inf]
    lead_labels = ["0 dni", "1–7 dni", "8–30 dni", "31–90 dni",
                   "91–180 dni", "181–365 dni", "366+ dni"]
    df["lead_time_group"] = pd.cut(df["lead_time"], bins=lead_bins, labels=lead_labels)
    lead = summarize(df, "lead_time_group")
    lead.to_csv(TABLES / "anulowania_lead_time.csv", index=False)

    month = summarize(df, "arrival_date_month", MONTH_LABELS)
    month["_order"] = month["arrival_date_month"].map({m: i for i, m in enumerate(MONTHS_PL)})
    month = month.sort_values("_order").drop(columns="_order")
    month.to_csv(TABLES / "anulowania_miesiac.csv", index=False)

    adr = pd.to_numeric(df["adr"], errors="coerce")
    adr_summary = adr.describe(percentiles=[.25, .5, .75]).rename_axis("statystyka").reset_index(name="adr")
    adr_summary.to_csv(TABLES / "statystyki_adr.csv", index=False)
    df["adr_group"] = pd.qcut(adr, q=4, duplicates="drop")
    adr_groups = summarize(df, "adr_group")
    adr_groups.to_csv(TABLES / "anulowania_adr_kwartyle.csv", index=False)

    night_bins = [-np.inf, 0, 1, 3, 7, 14, np.inf]
    night_labels = ["≤0", "1", "2–3", "4–7", "8–14", "15+ nocy"]
    df["stay_group"] = pd.cut(df["total_nights"], bins=night_bins, labels=night_labels)
    stay = summarize(df, "stay_group")
    stay.to_csv(TABLES / "anulowania_dlugosc_pobytu.csv", index=False)

    optional_specs = [
        ("deposit_type", "Rodzaj depozytu", "anulowania_depozyt.csv"),
        ("market_segment", "Segment rynku", "anulowania_segment.csv"),
        ("previous_cancellations", "Wcześniejsze anulowania", "anulowania_poprzednie.csv"),
        ("total_of_special_requests", "Liczba specjalnych życzeń", "anulowania_zyczenia.csv"),
    ]
    optional_tables = {}
    for col, title, filename in optional_specs:
        if col in df.columns:
            table = summarize(df, col)
            table.to_csv(TABLES / filename, index=False)
            optional_tables[col] = (table, title)

    save_bar(hotel, "hotel", "Odsetek anulowań według hotelu", "analiza_hotel.png")
    save_bar(lead, "lead_time_group", "Odsetek anulowań a wyprzedzenie rezerwacji",
             "analiza_lead_time.png")
    save_bar(month, "arrival_date_month", "Odsetek anulowań według miesiąca przyjazdu",
             "analiza_miesiac.png", rotate=35)
    save_bar(adr_groups, "adr_group", "Odsetek anulowań według kwartylu ADR",
             "analiza_adr.png", rotate=15)
    save_bar(stay, "stay_group", "Odsetek anulowań a długość pobytu",
             "analiza_dlugosc_pobytu.png")
    if len(missing_table):
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.barh(missing_table["zmienna"][::-1], missing_table["udział [%]"][::-1],
                color="#ED7D31")
        ax.set(title="Udział brakujących wartości", xlabel="Braki [%]")
        fig.tight_layout()
        fig.savefig(FIGURES / "braki_danych.png", dpi=180)
        plt.close(fig)

    def compact(table, group):
        return table.rename(columns={
            group: "Grupa", "rezerwacje": "Rezerwacje",
            "anulowane": "Anulowane", "odsetek_anulowan": "Anulowane [%]",
        })

    lines = [
        "# Analiza wstępna anulowań rezerwacji hotelowych", "",
        "Raport jest tworzony przez `notebooks/02_analiza_zaleznosci.py` z lokalnego CSV.",
        "Zależności mają charakter opisowy i nie dowodzą przyczynowości.", "",
        "## Dane i jakość", "",
        f"- Wiersze: **{len(df):,}**; kolumny źródłowe: **{source_column_count}**.".replace(",", " "),
        f"- Anulowania: **{cancel_rate:.2f}%** ({int(df['is_canceled'].sum()):,} z {len(df):,}).".replace(",", " "),
        f"- Identyczne wiersze: **{duplicate_count:,}**; w EDA nie są automatycznie usuwane.".replace(",", " "),
        "- Braków nie imputowano w analizie opisowej; w przygotowaniu modeli imputacja jest dopasowywana na train.", "",
        "### Najczęstsze braki", "", markdown_table(
            missing_table.rename(columns={"zmienna": "Zmienna", "braki": "Braki", "udział [%]": "Udział [%]"})
        ), "",
        "## Anulowania i najważniejsze cechy", "",
        "### Udział zmiennej docelowej", "", markdown_table(target), "",
        "### Hotel", "", markdown_table(compact(hotel, "hotel")), "",
        "### Wyprzedzenie rezerwacji", "", markdown_table(compact(lead, "lead_time_group")), "",
        "### ADR", "",
        "ADR opisuje średnią cenę dobową rezerwacji. Pokazano statystyki oraz odsetek anulowań w kwartylach ceny.",
        "", markdown_table(adr_summary.rename(columns={"statystyka": "Statystyka", "adr": "ADR"})), "",
        markdown_table(compact(adr_groups, "adr_group")), "",
        "### Sezonowość: miesiąc przyjazdu", "", markdown_table(compact(month, "arrival_date_month")), "",
        "### Długość pobytu", "",
        "Długość pobytu to suma nocy weekendowych i roboczych. Skrajne wartości zebrano w przedziale 15+.",
        "", markdown_table(compact(stay, "stay_group")), "",
    ]
    for col, (table, title) in optional_tables.items():
        lines.extend([f"### {title}", "", markdown_table(compact(table, col)), ""])
    lines.extend([
        "## Uwagi do modelowania", "",
        "- Wyklucz `reservation_status` i `reservation_status_date`: ujawniają końcowy wynik rezerwacji.",
        "- Do prognozy w chwili rezerwacji wykluczono też zmienne powstające później: `booking_changes`, `days_in_waiting_list` i `assigned_room_type` (jeśli występują).",
        "- Duplikaty są raportowane w EDA. Skrypt przygotowania danych usuwa identyczne wiersze przed podziałem, aby nie rozdzielić ich między train i test.",
        "- Udziały dla małych grup są niestabilne; patrz liczebności w tabelach.",
        "- Pliki CSV z tabelami znajdują się w `reports/tables/`, a wykresy w `reports/figures/`.", "",
    ])
    (REPORTS / "analiza_wstepna.md").write_text("\n".join(lines), encoding="utf-8")

    print(
        f"Gotowe: {len(df)} wierszy, {df.shape[1]} kolumn, anulowania {cancel_rate:.2f}%, "
        f"duplikaty {duplicate_count}; raport, tabele i wykresy zapisane w reports/."
    )


if __name__ == "__main__":
    main()
