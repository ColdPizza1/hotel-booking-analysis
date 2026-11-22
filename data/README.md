# Dane

Źródło: Hotel Booking Demand, wskazane w specyfikacji projektu:
https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand

Pobierz zbiór poleceniem z katalogu głównego projektu:

~~~bash
python scripts/download_data.py
~~~

Skrypt używa KaggleHub i zapisuje oryginalny CSV jako data/hotel_bookings.csv. Jeśli KaggleHub poprosi o uwierzytelnienie, skonfiguruj lokalny dostęp do Kaggle zgodnie z jego instrukcją. Skrypt nie nadpisuje istniejącego pliku bez podania flagi --force. Nie zmieniaj nazwy kolumn ani nie edytuj oryginału.

Opcjonalnie można użyć zainstalowanego Kaggle CLI po skonfigurowaniu własnego tokenu API:

Plik CSV jest ignorowany przez Git i nie zostanie dodany do repozytorium. Każdy członek zespołu powinien korzystać z tego samego oryginalnego pliku. W sprawozdaniu podaj źródło i datę pobrania, a liczbę rekordów oraz kolumn potwierdź po wczytaniu.

Przepływ EDA: python scripts/analyze_data.py.
Przepływ czyszczenia: python scripts/clean_data.py.

Oczekiwane informacje ze specyfikacji do weryfikacji po pobraniu: 119 390 rekordów, 32 kolumny, dane z lat 2015–2017.
