# Analiza anulowania rezerwacji hotelowych
Projekt z przedmiotu Metody analizy i eksploracji danych.

## Cel
Analiza cech związanych z anulowaniem rezerwacji oraz porównanie dwóch modeli klasyfikacji binarnej. Zmienna docelowa: `is_canceled` (0 — brak anulowania, 1 — anulowanie).

## Zakres pracy
- **Miłosz Kucza:** wczytanie i ocena danych, czyszczenie, EDA, wykrywanie leakage oraz przygotowanie wspólnego podziału train/test.
- **Szymon Sarna i Mateusz Potoczny:** budowa dwóch modeli klasyfikacyjnych, ocena i porównanie wyników.
- Każda osoba opisuje swoją część sprawozdania. Końcowe wnioski i skład dokumentu ustalamy wspólnie.

## Struktura
- `data/` — instrukcja pobrania danych; oryginalny CSV pozostaje lokalny.
- `notebooks/01_analiza_danych.ipynb` — wczytanie danych, struktura i podstawowe statystyki.
- `notebooks/02_analiza_zaleznosci.py` — EDA anulowań, ADR, sezonowości i długości pobytu; tworzy raport, tabele i wykresy.
- `notebooks/03_przygotowanie_danych.py` — wyklucza leakage, wykonuje czyszczenie i stratyfikowany podział grupowy; domyślnie zachowuje identyczne rekordy.
- `reports/analiza_wstepna.md` — raport tworzony przez skrypt EDA.
- `reports/figures/` i `reports/tables/` — wykresy i tabele tworzone przez skrypt EDA.
- `data/processed/` — lokalne pliki `train.csv`, `test.csv` i `summary.json`; katalog jest ignorowany przez Git.
- `requirements.txt` — biblioteki projektu.

## Uruchomienie lokalne
Potrzebny jest Python 3.11 lub 3.12 oraz Git.

```bash
git clone https://github.com/ColdPizza1/hotel-booking-analysis.git
cd hotel-booking-analysis
python -m venv .venv
```

Aktywacja w Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Aktywacja w macOS/Linux:
```bash
source .venv/bin/activate
```

Instalacja bibliotek:
```bash
python -m pip install -r requirements.txt
```

Pobierz CSV zgodnie z [instrukcją danych](data/README.md) i umieść go w `data/hotel_bookings.csv`. Następnie, z katalogu głównego projektu, uruchom:

```bash
python notebooks/02_analiza_zaleznosci.py
python notebooks/03_przygotowanie_danych.py
python notebooks/04_rozszerzona_analiza.py
python -m src.train
```

Pierwszy skrypt zapisuje raport do `reports/analiza_wstepna.md`, tabele CSV do `reports/tables/` i wykresy do `reports/figures/`. Drugi tworzy `data/processed/train.csv` oraz `test.csv` (około 80/20, stratyfikowany podział grupowy, `random_state=42`) i `summary.json`.

Pliki źródłowe i przetworzone dane są lokalne i nie trafiają do Git. Aby uzyskać identyczny podział, każdy członek zespołu musi użyć tego samego oryginalnego CSV i wersji kodu z repozytorium. Gotowe pliki train/test można przekazać osobom modelującym albo odtworzyć lokalnie tym skryptem.

## Ustalenia dla modeli
- Celem jest przewidywanie anulowania na podstawie informacji dostępnych w chwili rezerwacji.
- `reservation_status` i `reservation_status_date` ujawniają wynik i są usuwane.
- `booking_changes`, `days_in_waiting_list` oraz `assigned_room_type` (jeśli występują) są wykluczone jako informacje powstające po utworzeniu rezerwacji.
- Domyślnie identyczne rekordy są zachowane: mogą oznaczać odrębne rezerwacje. Grupy identycznych oczyszczonych wektorów cech bez depozytu (przed imputacją) nie są dzielone pomiędzy train/test ani foldy CV. Opcja `--deduplicate` pozwala usunąć identyczne pełne rekordy.
- Braki pozostają w CSV; pipeline dopasowuje medianę, kodowanie i (dla regresji logistycznej) skalowanie wyłącznie na danych treningowych danego foldu. Brak kategorii ma etykietę `__BRAK__`.
- Te same dane train/test i ten sam `random_state` należy stosować w obu modelach.
- Porównanie powinno uwzględniać Accuracy, Precision, Recall, F1-score i macierze pomyłek; sama accuracy nie wystarczy.

## Etap połówkowy

Szczegółowy opis nowych plików, eksperymentów i ograniczeń: [INSTRUKCJA_POLOWKOWA.md](INSTRUKCJA_POLOWKOWA.md). Stare wyniki EDA dotyczą oryginalnego zbioru; wyniki nowych modeli dotyczą oczyszczonych danych i nowego podziału. Nie porównuj ich bez uwzględnienia różnic.
