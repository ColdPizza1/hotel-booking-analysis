# Dane

Źródło: Hotel Booking Demand, wskazane w specyfikacji projektu:
https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

Pobierz zbiór z Kaggle (może być wymagane konto) i umieść oryginalny plik CSV jako data/hotel_bookings.csv. Nie zmieniaj nazwy kolumn ani nie edytuj oryginału.

Opcjonalnie można użyć zainstalowanego Kaggle CLI po skonfigurowaniu własnego tokenu API:

~~~bash
kaggle datasets download -d jessemostipak/hotel-booking-demand -p data --unzip
~~~

Sprawdź, czy archiwum zawiera hotel_bookings.csv; plik CSV i archiwa są ignorowane przez Git i nie zostaną dodane do repozytorium. Każdy członek zespołu powinien korzystać z tego samego oryginalnego pliku. W sprawozdaniu podaj źródło i datę pobrania, a liczbę rekordów oraz kolumn potwierdź po wczytaniu.

Przepływ EDA: python scripts/analyze_data.py.
Przepływ czyszczenia: python scripts/clean_data.py.

Oczekiwane informacje ze specyfikacji do weryfikacji po pobraniu: 119 390 rekordów, 32 kolumny, dane z lat 2015–2017.
