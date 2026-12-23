"""E-UDI – Streamlit aplikacija za evidenco UDI medicinskih pripomočkov."""

from datetime import date, datetime
import os
import pandas as pd
import streamlit as st

from database import (
    SessionLocal,
    Device,
    UDIRecord,
    ComplianceDocument,
    init_db,
)
from udi_parser import parse_udi, UDIParseError
from validation import validate_device_data, validate_udi_record

st.set_page_config(page_title="E-UDI", layout="wide")
init_db()


def get_session():
    return SessionLocal()


# ---------------------------------------------------------------------------
# Stranska vrstica
# ---------------------------------------------------------------------------
st.sidebar.title("E-UDI")
st.sidebar.caption("Evidenca UDI medicinskih pripomočkov")

page = st.sidebar.radio(
    "Izberite stran:",
    [
        "Domov",
        "Skeniranje UDI",
        "Pripomočki",
        "Nov pripomoček",
        "Dokumentacija o skladnosti",
        "Poročila",
    ],
)

# ---------------------------------------------------------------------------
# Domov
# ---------------------------------------------------------------------------
if page == "Domov":
    st.title("E-UDI – Evidenca UDI medicinskih pripomočkov")
    st.markdown(
        """
        **Namen:** evidentiranje, shranjevanje in sledljivost UDI podatkov
        za medicinske pripomočke v UKC Maribor.

        **Pravna podlaga:**
        - Uredba (EU) 2017/745 (MDR), 9. odstavek 27. člena
        - Zakon o medicinskih pripomočkih (ZMedPri-1), 1. odstavek 12. člena
        """
    )

    with get_session() as session:
        st.metric("Število pripomočkov", session.query(Device).count())
        st.metric("Število UDI zapisov", session.query(UDIRecord).count())
        st.metric("Število dokumentov", session.query(ComplianceDocument).count())

# ---------------------------------------------------------------------------
# Skeniranje UDI
# ---------------------------------------------------------------------------
elif page == "Skeniranje UDI":
    st.title("Skeniranje UDI")
    st.info(
        "Skenirajte QR ali črtno kodo z optičnim bralnikom ali ročno vnesite UDI."
    )

    raw_udi = st.text_input("UDI koda:", placeholder="(01)00867770000261(17)280203(10)01-26-0012(21)A320WF.831")

    if st.button("Razčleni UDI"):
        try:
            parsed = parse_udi(raw_udi)
            st.success("UDI je bil uspešno razčlenjen.")
            st.json(parsed)

            with get_session() as session:
                device = (
                    session.query(Device)
                    .filter_by(udi_di=parsed["udi_di"])
                    .first()
                )

            if device:
                st.info(f"Pripomoček najden: **{device.name}** ({device.manufacturer})")
                st.session_state["device_id"] = device.id
                st.session_state["parsed_udi"] = parsed
            else:
                st.warning(
                    "Pripomoček s tem UDI-DI še ni v evidenci. "
                    "Najprej ga dodajte pod »Nov pripomoček«."
                )
        except UDIParseError as e:
            st.error(str(e))

    # Obrazec za dodajanje novega UDI zapisa
    if "parsed_udi" in st.session_state:
        parsed = st.session_state["parsed_udi"]
        st.subheader("Dodaj nov UDI zapis")
        with st.form("udi_record_form"):
            quantity = st.number_input("Količina:", min_value=1, value=1)
            delivery_date = st.date_input("Datum dobave:", value=date.today())
            supplier = st.text_input("Dobavitelj:")
            location = st.text_input("Lokacija v skladišču:")
            department = st.text_input("Oddelek uporabe (neobvezno):")
            submitted = st.form_submit_button("Shrani UDI zapis")

            if submitted:
                data = {
                    "udi_pi": parsed["udi_pi"],
                    "expiry_date": parsed["expiry_date"],
                    "delivery_date": delivery_date,
                    "supplier": supplier,
                    "location": location,
                }
                errors = validate_udi_record(data)
                if errors:
                    for e in errors:
                        st.error(e)
                else:
                    with get_session() as session:
                        record = UDIRecord(
                            device_id=st.session_state["device_id"],
                            udi_pi=parsed["udi_pi"],
                            lot=parsed.get("lot"),
                            serial_number=parsed.get("serial_number"),
                            expiry_date=parsed["expiry_date"],
                            production_date=parsed.get("production_date"),
                            quantity=quantity,
                            delivery_date=delivery_date,
                            supplier=supplier,
                            location=location,
                            department=department or None,
                        )
                        session.add(record)
                        session.commit()
                    st.success("UDI zapis je bil uspešno shranjen.")
                    del st.session_state["parsed_udi"]

# ---------------------------------------------------------------------------
# Pripomočki
# ---------------------------------------------------------------------------
elif page == "Pripomočki":
    st.title("Pripomočki")

    with get_session() as session:
        devices = session.query(Device).order_by(Device.name).all()
        if not devices:
            st.info("V evidenci še ni pripomočkov.")
        else:
            data = [
                {
                    "ID": d.id,
                    "Ident": d.ident,
                    "Ime": d.name,
                    "Proizvajalec": d.manufacturer,
                    "Razred": d.risk_class,
                    "UDI-DI": d.udi_di,
                }
                for d in devices
            ]
            st.dataframe(pd.DataFrame(data), use_container_width=True)

            device_id = st.selectbox(
                "Izberite pripomoček za podrobnosti:",
                [d.id for d in devices],
                format_func=lambda x: next(
                    f"{d.name} ({d.ident})" for d in devices if d.id == x
                ),
            )
            device = session.query(Device).get(device_id)

            st.subheader(f"Podrobnosti: {device.name}")
            st.write(f"**Proizvajalec:** {device.manufacturer}")
            st.write(f"**Razred tveganja:** {device.risk_class}")
            st.write(f"**UDI-DI:** {device.udi_di}")

            st.subheader("Serije / LOT")
            records = device.udi_records
            if records:
                rec_data = [
                    {
                        "LOT": r.lot,
                        "Serijska št.": r.serial_number,
                        "Rok uporabe": r.expiry_date,
                        "Količina": r.quantity,
                        "Status": r.status,
                        "Lokacija": r.location,
                    }
                    for r in records
                ]
                st.dataframe(pd.DataFrame(rec_data), use_container_width=True)
            else:
                st.info("Ni UDI zapisov za ta pripomoček.")

            st.subheader("Dokumentacija o skladnosti")
            docs = device.documents
            if docs:
                doc_data = [
                    {
                        "Tip": doc.document_type,
                        "Številka": doc.document_number,
                        "Veljavnost": doc.valid_until,
                        "Rezultat": doc.check_result,
                    }
                    for doc in docs
                ]
                st.dataframe(pd.DataFrame(doc_data), use_container_width=True)
            else:
                st.info("Ni dokumentacije o skladnosti.")

# ---------------------------------------------------------------------------
# Nov pripomoček
# ---------------------------------------------------------------------------
elif page == "Nov pripomoček":
    st.title("Nov pripomoček")

    with st.form("new_device_form"):
        ident = st.text_input("Interna kataloška številka (ident):")
        name = st.text_input("Ime pripomočka:")
        manufacturer = st.text_input("Proizvajalec:")
        risk_class = st.selectbox("Razred tveganja:", ["I", "IIa", "IIb", "III"])
        udi_di = st.text_input("UDI-DI (npr. 00867770000261):")
        created_by = st.text_input("Vnesel (ime):", value="admin")
        submitted = st.form_submit_button("Shrani pripomoček")

        if submitted:
            data = {
                "ident": ident,
                "name": name,
                "manufacturer": manufacturer,
                "risk_class": risk_class,
                "udi_di": udi_di,
            }
            errors = validate_device_data(data)
            if errors:
                for e in errors:
                    st.error(e)
            else:
                with get_session() as session:
                    if session.query(Device).filter_by(ident=ident).first():
                        st.error("Pripomoček s to identifikacijsko številko že obstaja.")
                    else:
                        device = Device(
                            ident=ident,
                            name=name,
                            manufacturer=manufacturer,
                            risk_class=risk_class,
                            udi_di=udi_di,
                            created_by=created_by,
                        )
                        session.add(device)
                        session.commit()
                        st.success("Pripomoček je bil uspešno dodan.")

# ---------------------------------------------------------------------------
# Dokumentacija o skladnosti
# ---------------------------------------------------------------------------
elif page == "Dokumentacija o skladnosti":
    st.title("Dokumentacija o skladnosti")

    with get_session() as session:
        devices = session.query(Device).order_by(Device.name).all()
        if not devices:
            st.info("Najprej dodajte pripomoček.")
        else:
            device_id = st.selectbox(
                "Izberite pripomoček:",
                [d.id for d in devices],
                format_func=lambda x: next(
                    f"{d.name} ({d.ident})" for d in devices if d.id == x
                ),
            )
            device = session.query(Device).get(device_id)

            with st.form("new_document_form"):
                doc_type = st.selectbox(
                    "Tip dokumenta:",
                    ["izjava o skladnosti", "CE certifikat"],
                )
                doc_number = st.text_input("Številka dokumenta:")
                issue_date = st.date_input("Datum izdaje:", value=date.today())
                valid_until = st.date_input("Veljavnost do (neobvezno):", value=None)
                notified_body = st.text_input("Priglašeni organ (neobvezno):")
                received_date = st.date_input("Datum prejema:", value=date.today())
                checked_by = st.text_input("Preveril (ime):")
                check_result = st.selectbox(
                    "Rezultat preverjanja:",
                    ["ustrezno", "neustrezno", "pogojno"],
                )
                uploaded_file = st.file_uploader("Naloži PDF dokument:", type=["pdf"])
                submitted = st.form_submit_button("Shrani dokument")

                if submitted:
                    if not uploaded_file:
                        st.error("Datoteka je obvezna.")
                    else:
                        os.makedirs("instance/uploads", exist_ok=True)
                        filepath = os.path.join(
                            "instance/uploads", uploaded_file.name
                        )
                        with open(filepath, "wb") as f:
                            f.write(uploaded_file.getbuffer())

                        doc = ComplianceDocument(
                            device_id=device_id,
                            document_type=doc_type,
                            document_number=doc_number,
                            issue_date=issue_date,
                            valid_until=valid_until,
                            notified_body=notified_body or None,
                            file_path=filepath,
                            received_date=received_date,
                            checked_by=checked_by,
                            check_result=check_result,
                        )
                        session.add(doc)
                        session.commit()
                        st.success("Dokument je bil uspešno naložen.")

# ---------------------------------------------------------------------------
# Poročila
# ---------------------------------------------------------------------------
elif page == "Poročila":
    st.title("Poročila")

    with get_session() as session:
        devices = session.query(Device).all()
        records = session.query(UDIRecord).all()
        docs = session.query(ComplianceDocument).all()

        st.subheader("Pregled pripomočkov")
        if devices:
            df_devices = pd.DataFrame(
                [
                    {
                        "Ident": d.ident,
                        "Ime": d.name,
                        "Proizvajalec": d.manufacturer,
                        "Razred": d.risk_class,
                        "UDI-DI": d.udi_di,
                    }
                    for d in devices
                ]
            )
            st.dataframe(df_devices, use_container_width=True)
            st.download_button(
                "Izvozi pripomočke (CSV)",
                df_devices.to_csv(index=False).encode("utf-8"),
                "pripomocki.csv",
                "text/csv",
            )

        st.subheader("Potek roka uporabe")
        if records:
            expired = [r for r in records if r.expiry_date < date.today()]
            if expired:
                df_expired = pd.DataFrame(
                    [
                        {
                            "Pripomoček": r.device.name,
                            "LOT": r.lot,
                            "Rok uporabe": r.expiry_date,
                            "Status": r.status,
                        }
                        for r in expired
                    ]
                )
                st.dataframe(df_expired, use_container_width=True)
            else:
                st.success("Ni pripomočkov s poteklim rokom uporabe.")

        st.subheader("Potek veljavnosti certifikatov")
        if docs:
            expiring = [
                d
                for d in docs
                if d.valid_until and d.valid_until < date.today()
            ]
            if expiring:
                df_expiring = pd.DataFrame(
                    [
                        {
                            "Pripomoček": d.device.name,
                            "Tip": d.document_type,
                            "Številka": d.document_number,
                            "Veljavnost": d.valid_until,
                        }
                        for d in expiring
                    ]
                )
                st.dataframe(df_expiring, use_container_width=True)
            else:
                st.success("Ni dokumentov s poteklo veljavnostjo.")
