from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/hotel_bookings.csv'
PROCESSED = ROOT / 'data/processed'
TABLES = ROOT / 'reports/tables'
FIGURES = ROOT / 'reports/figures'
MODELS = ROOT / 'models'
TARGET = 'is_canceled'
SEED = 42
LEAKAGE = ['reservation_status', 'reservation_status_date', 'booking_changes',
           'days_in_waiting_list', 'assigned_room_type']
CATEGORICAL = ['hotel','arrival_date_month','meal','country','market_segment',
               'distribution_channel','reserved_room_type','deposit_type','agent',
               'company','customer_type','is_repeated_guest']
GROUP = '_group_id'
