# Analiza anulowania rezerwacji hotelowych

Projekt z przedmiotu Metody analizy i eksploracji danych. Celem jest analiza czynników związanych z anulowaniem rezerwacji (is_canceled) oraz późniejsze porównanie dwóch modeli klasyfikacji.

## Zakres

- Miłosz Kucza: wstępna analiza danych, przygotowanie zbioru, podstawowa EDA, wykresy i opis wyników.
- Pozostali członkowie zespołu: modele uczenia maszynowego i ich porównanie.
- Zbiór: Hotel Booking Demand, źródło wskazane w specyfikacji projektu: https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand
- Zbiór danych nie jest przechowywany w repozytorium.

## Wymagania i instalacja

Projekt przygotowano dla Python 3.12. W katalogu repozytorium:

~~~bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
~~~

W Windows PowerShell aktywuj środowisko poleceniem .venv/Scripts/Activate.ps1.

Pobierz zbiór poleceniem `python scripts/download_data.py`. Skrypt używa KaggleHub i zapisuje oryginalny CSV jako `data/hotel_bookings.csv`. Szczegóły są w [data/README.md](data/README.md).

## Uruchomienie

Z katalogu głównego repozytorium:

~~~bash
python scripts/analyze_data.py
python scripts/clean_data.py
~~~

Opcjonalne ścieżki wejściowe i wyjściowe:

~~~bash
python scripts/analyze_data.py --input data/hotel_bookings.csv --output reports
python scripts/clean_data.py --input data/hotel_bookings.csv --output data/processed/hotel_bookings_clean.csv
~~~

Skrypt pobierania uruchom przed analizą: `python scripts/download_data.py`. EDA zapisuje tabele CSV, krótki raport z obliczonymi wynikami oraz trzy wykresy PNG do reports/. Wstępne wyniki z wczytanego zbioru są w reports/eda_wnioski.md. Czyszczenie zapisuje zbiór modelowy do data/processed/ i audyt decyzji do pliku JSON obok.

## Decyzje dotyczące danych

- Nie usuwamy wierszy ani dokładnych duplikatów automatycznie. Bez identyfikatora rezerwacji nie można rozstrzygnąć, czy identyczne rekordy oznaczają błąd.
- Braki i wykryte anomalie są raportowane. Nieznane wartości pozostają brakami; imputację dla modeli należy dopasować wyłącznie na danych treningowych.
- Zbiór modelowy nie zawiera reservation_status ani reservation_status_date, ponieważ te kolumny ujawniają wynik rezerwacji.
- Zależności z EDA są opisowe i same w sobie nie dowodzą przyczynowości.

Istniejący notebook notebooks/01_analiza_danych.ipynb pozostaje zachowany jako notebook startowy; skrypty powyżej stanowią powtarzalny przepływ analizy i przygotowania danych.
