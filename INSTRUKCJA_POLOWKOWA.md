# Etap połówkowy — uruchamianie i metodologia

## Instalacja (Windows, PowerShell, katalog główny projektu)

Rozpakuj archiwum zmian, skopiuj jego zawartość do głównego katalogu istniejącego repozytorium i zezwól na zastąpienie `README.md`, `.gitignore`, `requirements.txt` oraz `notebooks/03_przygotowanie_danych.py`. Zachowaj własne zmiany w tych plikach, jeśli od ostatniego ZIP-u były edytowane. Nie usuwaj `data/`, `reports/`, `.git/` ani `.venv/`. Archiwum zawiera tylko nowe i zmienione pliki.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python notebooks/02_analiza_zaleznosci.py
python notebooks/03_przygotowanie_danych.py
python notebooks/04_rozszerzona_analiza.py
python -m unittest discover -s tests -v
python -m src.train
```

Jeśli `.venv` już istnieje i jest środowiskiem Python 3.12, pomiń tworzenie go. Jeśli PowerShell blokuje aktywację, używaj bezpośrednio `.\.venv\Scripts\python.exe` zamiast `python`. Oryginalny plik musi znajdować się w `data/hotel_bookings.csv`. Polecenia uruchamiaj z katalogu głównego. `03` nadpisuje stare lokalne `train.csv`, `test.csv`, `summary.json` — zarchiwizuj je wcześniej, jeżeli są potrzebne.

## Co robią pliki

- `src/config.py` — ścieżki, seed 42, cel, jawne typy kategorii i lista wykluczonych cech.
- `src/data_dictionary.py` — opis 32 oryginalnych zmiennych i `total_nights`.
- `src/quality.py` — reguły jakości, czyszczenie i tworzenie cechy `total_nights`.
- `src/prepare.py` / `notebooks/03_przygotowanie_danych.py` — wspólny podział grupowy 80/20; zapis CSV z brakami i techniczną kolumną `_group_id`. Ta kolumna nigdy nie trafia do modelu.
- `src/eda.py` / `notebooks/04_rozszerzona_analiza.py` — słownik, rozkłady, braki, flagi, IQR, Pearson i skorygowane V Craméra.
- `src/preprocessing.py` — jawna konwersja kategorii, imputacja, One-Hot Encoding i opcjonalna standaryzacja w pipeline.
- `src/baseline.py`, `src/logistic_regression.py`, `src/random_forest.py` — modele referencyjny, liniowy i nieliniowy.
- `src/evaluation.py` — metryki, macierze pomyłek i krzywe ROC/PR.
- `src/feature_importance.py` — współczynniki i ilorazy szans regresji, ważność impurity dla RF oraz permutacja oryginalnych kolumn (spadek Average Precision).
- `src/train.py` — wspólna grupowa walidacja krzyżowa, trening na train, ewaluacja na test, zapis modeli i wyników, dwa warianty depozytu.
- `tests/test_pipeline.py` — testy słownika, V Craméra, transformacji nieznanych kategorii, metryk i rozłączności grup.

## Wyniki

- `reports/tables/extended/`: `data_dictionary.csv`, `missing_and_unique.csv`, `quality_flags.csv`, `quality_flagged_rows.csv` (indeksy wierszy od 0, flagi mogą się pokrywać), `deduplication_impact.csv`, `numeric_statistics.csv`, `iqr_outliers.csv`, `categorical_frequencies.csv`, `pearson.csv`, `cramers_v.csv`.
- `reports/figures/extended/`: histogramy i boxploty, słupki kategorii (20 największych + pozostałe), dwie mapy cieplne.
- `reports/tables/models/final/`: `test_metrics.csv`, `cv_folds.csv`, `cv_summary.csv`, `experiment.json` oraz foldery `with_deposit/`, `without_deposit/` z predykcjami i ważnościami.
- `reports/figures/models/final/`: analogiczne warianty z wykresami ROC, PR, macierzami pomyłek, współczynnikami i istotnością cech.
- `models/final/`: pipeline zapisane jako Joblib. Wczytuj wyłącznie z zaufanego źródła i w tym samym środowisku. Przed predykcją użyj `src.preprocessing.normalize_types()` na ramce tych samych cech (bez celu i `_group_id`). Dane muszą odpowiadać tym samym regułom czyszczenia i konstrukcji cech. To nie jest jeszcze gotowy system produkcyjny.

## Konfiguracje eksperymentów

Domyślnie: 5 foldów, 100 drzew (max_depth=15, min_samples_leaf=2), LR C=1, próg domyślny 0,5, 5 powtórzeń permutation importance na losowej próbce do 5000 obserwacji testowych. Obie wersje depozytu mają dokładnie ten sam podział i foldy. Nie wybieraj parametrów na podstawie testu; do tego służy wyłącznie CV. Jeśli wybierzesz wariant po obejrzeniu wyników testowych, do niezależnego potwierdzenia jakości potrzebujesz nowego holdoutu.

Szybkie sprawdzenie techniczne (nie wyniki końcowe):

```powershell
python -m src.train --folds 2 --trees 8 --jobs 2 --permutation-repeats 1 --importance-sample 300 --output-tag smoke
```

Wariant bez depozytu, ograniczenie liczby wątków:

```powershell
python -m src.train --variant without_deposit --jobs 2 --output-tag without_deposit_run
```

Porównanie z deduplikacją (nadpisuje przygotowane dane; osobny katalog wyników):

```powershell
python notebooks/03_przygotowanie_danych.py --deduplicate
python -m src.train --output-tag deduplicated
python notebooks/03_przygotowanie_danych.py
```

Do porównania deduplikacji należy uwzględnić, że zmienia się zarówno populacja, jak i podział testowy. Nie jest to kontrolowany eksperyment na identycznych obserwacjach. Domyślne `deduplicate=false` jest świadomą zmianą względem dotychczasowego README.

## Reguły i ograniczenia

- 180 obserwacji bez gości usunięto przy założeniu, że nie reprezentują poprawnych rezerwacji. Ujemny ADR zastąpiono brakiem, nie usunięto rekordu. Rezerwacje na 0 nocy oraz ADR powyżej 1000 pozostawiono do oceny biznesowej. IQR identyfikuje, ale nie usuwa automatycznie wartości odstających; przy IQR=0 flaga wymaga szczególnej ostrożności. Inne niepoprawne daty przyjazdu, zakresy, liczniki lub etykiety są diagnozowane; nieprawidłowy cel zatrzymuje przygotowanie.
- Brak `agent`/`company` może oznaczać brak pośrednika, nie błąd; kod nie imputuje średniego identyfikatora. Liczby będące identyfikatorami pozostają kategoriami. Brak `children` uzupełniany medianą w foldzie.
- Pearson dotyczy zmiennych ilościowych wejściowych i używa dostępnych par obserwacji. V Craméra dotyczy kategorii wejściowych (brak osobną kategorią); korekta obciążenia ogranicza zawyżanie przy wielu poziomach. Wartość 0 oznacza brak wykrytej zależności w danej mierze, 1 silną zależność; brak kierunku i wniosku przyczynowego. Zależności deterministyczne `total_nights` z noclegami składowymi są oczekiwane.
- Pięć cech post factum wykluczono zgodnie z pierwotnym projektem. `deposit_type` pozostaje cechą o niepewnej dostępności w chwili rezerwacji: eksperyment bez niej bada wrażliwość, nie dowodzi braku leakage. Dostępność pozostałych cech (np. życzeń, ADR, parkingu) również wymaga potwierdzenia biznesowego. Dataset nie zawiera historii zmian ani unikalnego ID.
- Grupowanie wykorzystuje skrót oczyszczonych cech wejściowych (bez depozytu) przed imputacją. Nie gwarantuje rozdzielenia tego samego klienta, ani identycznych wektorów powstałych dopiero po imputacji. Podział losowy grupowy nie testuje generalizacji na przyszłe okresy; podział czasowy jest możliwym kolejnym eksperymentem.
- EDA opisuje pełny oryginalny zbiór, dlatego test nie był całkowicie niewidoczny podczas projektowania reguł. W treningu transformacje są dopasowywane tylko na train/foldzie treningowym. Nie stroimy na holdoucie.
- Główną proponowaną metryką jest F1 klasy anulowanej; podaj również Precision, Recall, ROC-AUC i AP. Wagi cech nie oznaczają przyczynowości. Współczynniki LR dla liczbowych dotyczą zmiany o odchylenie standardowe; dla kategorii dotyczą kolumn one-hot (pełne kodowanie z regularyzacją, bez prostej kategorii referencyjnej). Ważność RF impurity może preferować niektóre cechy; permutation importance może zaniżać znaczenie skorelowanych cech.
- Wyniki smoke służą sprawdzeniu działania, nie rankingowi algorytmów; pełne eksperymenty wykonaj z ustawieniami domyślnymi. Zapisuj parametry i wersje bibliotek. Python 3.12 jest docelowym środowiskiem projektu; testy wykonano na dostępnym Pythonie 3.13.
