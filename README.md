# E-UDI – Evidenca UDI medicinskih pripomočkov

Samostojen modul za evidentiranje, shranjevanje in sledljivost UDI (Unique Device Identifier) podatkov za medicinske pripomočke v UKC Maribor.

## Pravna podlaga

- Uredba (EU) 2017/745 (MDR), 9. odstavek 27. člena
- Zakon o medicinskih pripomočkih (ZMedPri-1), 1. odstavek 12. člena

## Funkcionalnosti

- Skeniranje UDI (QR in 1D črtne kode)
- Ročni vnos pripomočkov in serij/LOT
- Pregled in iskanje po UDI-DI, imenu, proizvajalcu, LOT, oddelku
- Upravljanje dokumentacije o skladnosti (izjava o skladnosti, CE certifikat)
- Povezava s klinično evidenco (za vsadke razreda III)
- Poročila in izvozi (CSV, Excel, PDF)

## Zahteve

- Python 3.11+
- SQLite (razvoj) / PostgreSQL (produkcija)

## Namestitev

```bash
git clone https://github.com/UKC-Maribor/e-udi.git
cd e-udi
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
flask --app app run
