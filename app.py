import streamlit as st
import pandas as pd
import datetime
import os
import sqlite3
from pathlib import Path
from io import BytesIO
from fpdf import FPDF

def _pdf_safe(text: str) -> str:
    """PDF için Türkçe karakterleri ASCII'ye çevir (Helvetica font desteği)."""
    replacements = {
        "İ": "I", "ı": "i",
        "Ğ": "G", "ğ": "g",
        "Ü": "U", "ü": "u",
        "Ş": "S", "ş": "s",
        "Ö": "O", "ö": "o",
        "Ç": "C", "ç": "c",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text

# --- GENEL UYGULAMA AYARLARI ---
st.set_page_config(
    page_title="Serteser Branda Stok v2026",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# --- BASİT KULLANICI GİRİŞİ (ismail / ismail) ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("🔐 Serteser Branda Stok - Giriş")
    st.markdown("Lütfen kullanıcı adı ve şifre ile giriş yapın.")

    with st.form("login_form"):
        username = st.text_input("Kullanıcı Adı")
        password = st.text_input("Şifre", type="password")
        submitted = st.form_submit_button("Giriş Yap", width="stretch")

        if submitted:
            if username == "ismail" and password == "ismail":
                st.session_state.authenticated = True
                st.success("Giriş başarılı! Yönlendiriliyorsunuz...")
                st.rerun()
            else:
                st.error("Kullanıcı adı veya şifre hatalı!")

    st.stop()  # Giriş yapılmadıysa devam etme

# --- DOSYA YOLLARI (SQLite tabanlı kalıcı depolama) ---
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
DB_PATH = DATA_DIR / "stok_hareketleri.db"
CSV_PATH = DATA_DIR / "stok_hareketleri.csv"  # sadece migration için

# --- PARAMETRELER VE SABİTLER ---
METRAJ_SABITLERI = {
    "MOTOR": 6.5,
    "ARABA": 8.0,
    "ATV": 8.0,
    "MASA": 9.0,
    "SANDALYE": 3.0,
    "BARBEKÜ": 4.5
}

# --- VERİ YÜKLEME / KAYDETME (SQLite - daha güvenilir kalıcılık) ---
def _get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS stok_hareketleri (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            Tarih TEXT NOT NULL,
            Tür TEXT NOT NULL,
            Ürün TEXT NOT NULL,
            Renk TEXT NOT NULL,
            Adet INTEGER NOT NULL,
            Metre REAL NOT NULL,
            Evrak TEXT
        )
    """)
    conn.commit()
    return conn

def _migrate_from_csv_if_needed():
    """Eski CSV varsa SQLite'e taşı (bir kerelik)."""
    if CSV_PATH.exists() and not DB_PATH.exists():
        try:
            df_old = pd.read_csv(CSV_PATH)
            if "Tarih" in df_old.columns:
                df_old["Tarih"] = pd.to_datetime(df_old["Tarih"]).dt.strftime("%Y-%m-%d")
            conn = _get_conn()
            df_old.to_sql("stok_hareketleri", conn, if_exists="append", index=False)
            conn.close()
            # İsteğe bağlı: CSV'yi yedekle
            CSV_PATH.rename(CSV_PATH.with_suffix(".csv.bak"))
        except Exception:
            pass  # migration başarısız olursa normal seed devam eder

def load_data() -> pd.DataFrame:
    """SQLite'den yükle, yoksa milat sayımı ile seed et."""
    _migrate_from_csv_if_needed()
    conn = _get_conn()
    try:
        df = pd.read_sql_query("SELECT Tarih, Tür, Ürün, Renk, Adet, Metre, Evrak FROM stok_hareketleri ORDER BY id", conn)
    except Exception:
        df = pd.DataFrame(columns=["Tarih", "Tür", "Ürün", "Renk", "Adet", "Metre", "Evrak"])
    conn.close()

    if df.empty:
        # Başlangıç veritabanı (İsmail'in Sayımı: 01.06.2026)
        seed = pd.DataFrame([
            {"Tarih": "2026-06-01", "Tür": "MİLAT SAYIMI", "Ürün": "BAŞLANGIÇ", "Renk": "GRİ", "Adet": 0, "Metre": 9342.0, "Evrak": "İsmail Sayım"},
            {"Tarih": "2026-06-01", "Tür": "MİLAT SAYIMI", "Ürün": "BAŞLANGIÇ", "Renk": "SİYAH", "Adet": 0, "Metre": 3442.0, "Evrak": "İsmail Sayım"},
            {"Tarih": "2026-06-01", "Tür": "MİLAT SAYIMI", "Ürün": "BAŞLANGIÇ", "Renk": "POMPIX", "Adet": 0, "Metre": 0.0, "Evrak": "İsmail Sayım"}
        ])
        conn = _get_conn()
        seed.to_sql("stok_hareketleri", conn, if_exists="append", index=False)
        conn.close()
        df = seed.copy()

    # Tarih kolonunu date objesine çevir
    df["Tarih"] = pd.to_datetime(df["Tarih"]).dt.date
    return df

def save_data(df: pd.DataFrame):
    """Tüm tabloyu SQLite'e yaz (basit yaklaşım - küçük veri için yeterli)."""
    conn = _get_conn()
    # Mevcut veriyi silip yeniden yaz (kolaylık için)
    conn.execute("DELETE FROM stok_hareketleri")
    df_to_save = df.copy()
    df_to_save["Tarih"] = pd.to_datetime(df_to_save["Tarih"]).dt.strftime("%Y-%m-%d")
    df_to_save.to_sql("stok_hareketleri", conn, if_exists="append", index=False)
    conn.close()

def add_record(record: dict):
    """Yeni kayıt ekle (doğrudan INSERT - daha verimli)."""
    conn = _get_conn()
    conn.execute(
        "INSERT INTO stok_hareketleri (Tarih, Tür, Ürün, Renk, Adet, Metre, Evrak) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            record["Tarih"].isoformat() if isinstance(record["Tarih"], datetime.date) else str(record["Tarih"]),
            record["Tür"], record["Ürün"], record["Renk"],
            int(record["Adet"]), float(record["Metre"]), record.get("Evrak", "")
        )
    )
    conn.commit()
    conn.close()
    return load_data()

def undo_last_record() -> bool:
    """Son kaydı sil (milat hariç)."""
    conn = _get_conn()
    cur = conn.execute("SELECT COUNT(*) FROM stok_hareketleri")
    count = cur.fetchone()[0]
    if count <= 3:
        conn.close()
        return False
    conn.execute("DELETE FROM stok_hareketleri WHERE id = (SELECT MAX(id) FROM stok_hareketleri)")
    conn.commit()
    conn.close()
    return True


# --- YENİ ÖZELLİKLER: AYLIK ÖZET + PDF RAPOR ---

def get_monthly_consumption(df: pd.DataFrame) -> pd.DataFrame:
    """Aylık kumaş tüketim özeti (sadece ÇIKIŞ kayıtları)."""
    cikis = df[df["Tür"] == "ÇIKIŞ"].copy()
    if cikis.empty:
        return pd.DataFrame(columns=["Ay", "Tüketilen Metre", "Üretilen Adet"])
    cikis["Ay"] = pd.to_datetime(cikis["Tarih"]).dt.to_period("M").astype(str)
    monthly = cikis.groupby("Ay").agg(
        Tüketilen_Metre=("Metre", lambda x: abs(x).sum()),
        Üretilen_Adet=("Adet", "sum")
    ).reset_index()
    monthly = monthly.rename(columns={"Tüketilen_Metre": "Tüketilen Metre"})
    return monthly.sort_values("Ay")


def generate_pdf_report(df: pd.DataFrame) -> bytes:
    """Tüm hareketler + özet içeren PDF raporu oluştur."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    # Başlık
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, _pdf_safe("Serteser Branda Stok Raporu"), ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"Rapor Tarihi: {datetime.datetime.now().strftime('%d.%m.%Y %H:%M')}", ln=True, align="C")
    pdf.ln(8)

    # Özet Bilgiler
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("GENEL ÖZET"), ln=True)
    pdf.set_font("Helvetica", "", 10)

    gri = df[df["Renk"] == "GRİ"]["Metre"].sum()
    siyah = df[df["Renk"] == "SİYAH"]["Metre"].sum()
    pompix = df[df["Renk"] == "POMPIX"]["Metre"].sum()
    toplam_cikis = abs(df[df["Tür"] == "ÇIKIŞ"]["Metre"].sum())
    toplam_giris = df[df["Tür"] == "GİRİŞ"]["Metre"].sum()
    toplam_uretim = int(df[df["Tür"] == "ÇIKIŞ"]["Adet"].sum())

    pdf.cell(0, 7, _pdf_safe(f"GRİ Kalan: {gri:,.1f} m    |    SİYAH Kalan: {siyah:,.1f} m    |    POMPIX Kalan: {pompix:,.1f} m"), ln=True)
    pdf.cell(0, 7, _pdf_safe(f"Toplam Tüketilen Kumaş: {toplam_cikis:,.1f} m    |    Toplam Yüklenen: {toplam_giris:,.1f} m"), ln=True)
    pdf.cell(0, 7, _pdf_safe(f"Toplam Üretilen Adet: {toplam_uretim}"), ln=True)
    pdf.ln(6)

    # Aylık Özet Tablosu
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("AYLIK TÜKETİM ÖZETİ"), ln=True)
    pdf.set_font("Helvetica", "", 9)

    monthly = get_monthly_consumption(df)
    if not monthly.empty:
        # Basit tablo
        pdf.cell(40, 7, _pdf_safe("Ay"), border=1)
        pdf.cell(40, 7, _pdf_safe("Tüketilen (m)"), border=1)
        pdf.cell(30, 7, _pdf_safe("Adet"), border=1, ln=True)
        for _, row in monthly.iterrows():
            pdf.cell(40, 7, str(row["Ay"]), border=1)
            pdf.cell(40, 7, f"{row['Tüketilen Metre']:,.1f}", border=1)
            pdf.cell(30, 7, str(int(row["Üretilen Adet"])), border=1, ln=True)
    else:
        pdf.cell(0, 7, _pdf_safe("Henüz tüketim kaydı yok."), ln=True)
    pdf.ln(8)

    # Hareket Log Tablosu
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 8, _pdf_safe("TÜM HAREKET LOGU"), ln=True)
    pdf.set_font("Helvetica", "", 8)

    # Başlık satırı
    headers = ["Tarih", "Tür", "Ürün", "Renk", "Adet", "Metre", "Evrak"]
    col_widths = [22, 22, 25, 18, 15, 20, 50]
    for i, h in enumerate(headers):
        pdf.cell(col_widths[i], 6, _pdf_safe(h), border=1)
    pdf.ln()

    # Veriler (en yeni üstte)
    sorted_df = df.sort_values("Tarih", ascending=False)
    for _, row in sorted_df.iterrows():
        pdf.cell(col_widths[0], 6, str(row["Tarih"]), border=1)
        pdf.cell(col_widths[1], 6, _pdf_safe(str(row["Tür"])), border=1)
        pdf.cell(col_widths[2], 6, _pdf_safe(str(row["Ürün"])), border=1)
        pdf.cell(col_widths[3], 6, _pdf_safe(str(row["Renk"])), border=1)
        pdf.cell(col_widths[4], 6, str(int(row["Adet"])), border=1)
        pdf.cell(col_widths[5], 6, f"{row['Metre']:.1f}", border=1)
        pdf.cell(col_widths[6], 6, _pdf_safe(str(row["Evrak"])[:30]), border=1, ln=True)

    return bytes(pdf.output(dest="S"))  # bytes for download_button


# --- ANA BAŞLIK ---
st.title("🏭 Serteser Branda Stok Yönetim Portalı")
st.markdown("**İsmail'in 01.06.2026 fiziksel sayımına göre güncellenmiş kalıcı takip sistemi.**")
st.caption("Veriler SQLite (`data/stok_hareketleri.db`) ile kalıcı olarak saklanır. Render persistent disk ile deploy'lar arasında veri korunur.")
st.write("---")

# --- VERİ YÜKLE ---
df = load_data()

# --- SOL PANEL: VERİ GİRİŞ FORMU ---
st.sidebar.header("📥 Yeni İşlem Kaydı")

islem_turu = st.sidebar.selectbox(
    "İşlem Türü",
    ["Depodan Çıkış (Satış/Üretim)", "Depoya Giriş (Yükleme)"],
    key="islem_turu"
)
kumas_rengi = st.sidebar.selectbox("Kumaş Rengi", ["GRİ", "SİYAH", "POMPIX"], key="renk")

evrak_no = st.sidebar.text_input(
    "İrsaliye / Açıklama Notu",
    placeholder="Örn: Sipariş-102 veya Fabrika Sevk",
    key="evrak"
)

today = datetime.date.today()

if islem_turu == "Depodan Çıkış (Satış/Üretim)":
    secilen_urun = st.sidebar.selectbox("Üretilen Ürün Tipi", list(METRAJ_SABITLERI.keys()))
    adet = st.sidebar.number_input("Üretim Adedi", min_value=1, step=1, value=1)
    hesaplanan_metre = adet * METRAJ_SABITLERI[secilen_urun]
    st.sidebar.warning(f"⚠️ Stoktan düşecek metraj: **{hesaplanan_metre:,.1f}** metre")

    if st.sidebar.button("✅ Kayıt Ekle (Çıkış Yap)", type="primary", width="stretch"):
        yeni_kayit = {
            "Tarih": today,
            "Tür": "ÇIKIŞ",
            "Ürün": secilen_urun,
            "Renk": kumas_rengi,
            "Adet": adet,
            "Metre": -hesaplanan_metre,
            "Evrak": evrak_no if evrak_no else "Belirtilmedi"
        }
        df = add_record(yeni_kayit)
        st.sidebar.success(f"Çıkış kaydedildi → {adet} adet {secilen_urun} ({hesaplanan_metre:,.1f} m)")
        st.rerun()

else:
    giris_metresi = st.sidebar.number_input("Yüklenen Kumaş (Metre)", min_value=1.0, step=50.0, value=100.0)
    if st.sidebar.button("✅ Kayıt Ekle (Giriş Yap)", type="primary", width="stretch"):
        yeni_kayit = {
            "Tarih": today,
            "Tür": "GİRİŞ",
            "Ürün": "TOP KUMAŞ",
            "Renk": kumas_rengi,
            "Adet": 0,
            "Metre": giris_metresi,
            "Evrak": evrak_no if evrak_no else "Yükleme"
        }
        df = add_record(yeni_kayit)
        st.sidebar.success(f"Depo girişi kaydedildi → +{giris_metresi:,.1f} metre")
        st.rerun()

st.sidebar.divider()

# --- Tehlikeli İşlemler ---
st.sidebar.subheader("⚠️ Tehlikeli İşlemler")

if st.sidebar.button("↩️ Son İşlemi Geri Al", width="stretch"):
    if undo_last_record():
        st.sidebar.success("Son kayıt silindi.")
        st.rerun()
    else:
        st.sidebar.error("Silinecek işlem kalmadı (sadece milat sayımı var).")

if st.sidebar.button("🗑️ Tüm Veriyi Sıfırla (Milat Sayımına Dön)", width="stretch"):
    if CSV_PATH.exists():
        CSV_PATH.unlink()
    if DB_PATH.exists():
        DB_PATH.unlink()
    st.session_state.clear()
    st.sidebar.warning("Veri sıfırlandı. Sayfa yenileniyor...")
    st.rerun()

st.sidebar.divider()
if st.sidebar.button("🚪 Çıkış Yap (Logout)", width="stretch"):
    st.session_state.authenticated = False
    st.rerun()

# --- SAĞ ANA PANEL: HESAPLAMALAR VE KPI KARTLARI ---
# Renklere Göre Güncel Stok Hesaplama
gri_stok = df[df["Renk"] == "GRİ"]["Metre"].sum()
siyah_stok = df[df["Renk"] == "SİYAH"]["Metre"].sum()
pompix_stok = df[df["Renk"] == "POMPIX"]["Metre"].sum()

# Bu ay hesaplamaları (gerçek ay bazlı)
bugun = datetime.date.today()
ay_basi = bugun.replace(day=1)
df["Tarih"] = pd.to_datetime(df["Tarih"]).dt.date
bu_ay_cikis = df[(df["Tür"] == "ÇIKIŞ") & (df["Tarih"] >= ay_basi)]

gri_aylik = bu_ay_cikis[bu_ay_cikis["Renk"] == "GRİ"]["Metre"].sum()
siyah_aylik = bu_ay_cikis[bu_ay_cikis["Renk"] == "SİYAH"]["Metre"].sum()
pompix_aylik = bu_ay_cikis[bu_ay_cikis["Renk"] == "POMPIX"]["Metre"].sum()

# KPI Kartları
col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        label="🟢 GRİ KUMAŞ GÜNCEL STOK",
        value=f"{gri_stok:,.1f} m",
        delta=f"{gri_aylik:,.1f} m (Bu Ay Çıkış)"
    )
with col2:
    st.metric(
        label="⚫ SİYAH KUMAŞ GÜNCEL STOK",
        value=f"{siyah_stok:,.1f} m",
        delta=f"{siyah_aylik:,.1f} m (Bu Ay Çıkış)"
    )
with col3:
    st.metric(
        label="🔵 POMPIX GÜNCEL STOK",
        value=f"{pompix_stok:,.1f} m",
        delta=f"{pompix_aylik:,.1f} m (Bu Ay Çıkış)"
    )

# Ek özet satırı
toplam_cikis_bu_ay_adet = int(bu_ay_cikis["Adet"].sum())
toplam_cikis_bu_ay_metre = bu_ay_cikis["Metre"].sum()

st.info(
    f"📅 **{bugun.strftime('%B %Y')} Özeti** — "
    f"Toplam üretim: **{toplam_cikis_bu_ay_adet} adet** | "
    f"Toplam kumaş tüketimi: **{abs(toplam_cikis_bu_ay_metre):,.1f} metre**"
)

# --- YENİ: AYLIK TÜKETİM GRAFİĞİ + ÖZET TABLOSU ---
st.subheader("📈 Aylık Kumaş Tüketim Grafiği")

monthly_df = get_monthly_consumption(df)
if not monthly_df.empty:
    st.bar_chart(
        data=monthly_df,
        x="Ay",
        y="Tüketilen Metre",
        width="stretch"
    )
else:
    st.caption("Henüz aylık tüketim verisi yok.")

# Kısa Özet Tablosu (kullanıcı talebi)
st.subheader("📋 Kısa Özet Tablosu")

# Mevcut stok (elde kalan)
toplam_kalan = gri_stok + siyah_stok + pompix_stok
toplam_kullanilan = abs(df[df["Tür"] == "ÇIKIŞ"]["Metre"].sum())
toplam_yuklenen = df[df["Tür"] == "GİRİŞ"]["Metre"].sum()

# Bu ay + tüm zaman
summary_data = {
    "Metrik": [
        "Bu Ay Tüketim (m)",
        "Bu Ay Üretim (adet)",
        "Tüm Zaman Tüketilen (m)",
        "Tüm Zaman Yüklenen (m)",
        "Güncel Toplam Kalan Stok (m)"
    ],
    "Değer": [
        f"{abs(toplam_cikis_bu_ay_metre):,.1f}",
        f"{toplam_cikis_bu_ay_adet}",
        f"{toplam_kullanilan:,.1f}",
        f"{toplam_yuklenen:,.1f}",
        f"{toplam_kalan:,.1f}"
    ]
}
summary_df = pd.DataFrame(summary_data)
st.dataframe(summary_df, hide_index=True, width="stretch")

# Renk bazlı hızlı kalan + bu ay tüketim
st.caption("Renk Bazlı Güncel Durum")
renk_ozet = pd.DataFrame({
    "Renk": ["GRİ", "SİYAH", "POMPIX"],
    "Kalan Stok (m)": [gri_stok, siyah_stok, pompix_stok],
    "Bu Ay Tüketim (m)": [abs(gri_aylik), abs(siyah_aylik), abs(pompix_aylik)]
})
st.dataframe(renk_ozet, hide_index=True, width="stretch")

st.write("---")

# --- GRAFİK VE DETAY TABLOLARI ---
col_tablo, col_grafik = st.columns([3, 2])

with col_tablo:
    st.subheader("📋 Depo Hareket Logları (Canlı Akış)")

    # Filtreler
    with st.expander("🔍 Filtrele", expanded=False):
        filtre_renk = st.multiselect("Renk", ["GRİ", "SİYAH", "POMPIX"], default=["GRİ", "SİYAH", "POMPIX"])
        min_date = df["Tarih"].min()
        max_date = df["Tarih"].max()
        date_range = st.date_input(
            "Tarih Aralığı",
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date
        )

    # Filtre uygula
    filtered_df = df[df["Renk"].isin(filtre_renk)].copy()
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_d, end_d = date_range
        filtered_df = filtered_df[(filtered_df["Tarih"] >= start_d) & (filtered_df["Tarih"] <= end_d)]

    # En yeni üstte
    filtered_df = filtered_df.sort_values("Tarih", ascending=False).reset_index(drop=True)

    st.dataframe(
        filtered_df,
        width="stretch",
        hide_index=True,
        column_config={
            "Metre": st.column_config.NumberColumn(format="%.1f m"),
            "Adet": st.column_config.NumberColumn(format="%d"),
        }
    )

    # İndirme butonları (CSV + Excel)
    csv_data = filtered_df.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
    st.download_button(
        label="📥 Filtrelenmiş Veriyi İndir (CSV)",
        data=csv_data,
        file_name=f"stok_hareketleri_{bugun.strftime('%Y%m%d')}.csv",
        mime="text/csv",
        width="stretch"
    )

    # Excel export (openpyxl ile)
    excel_buffer = BytesIO()
    with pd.ExcelWriter(excel_buffer, engine="openpyxl") as writer:
        filtered_df.to_excel(writer, index=False, sheet_name="Stok Hareketleri")
        # Sütun genişliklerini otomatik ayarla (güvenli)
        worksheet = writer.sheets["Stok Hareketleri"]
        for column_cells in worksheet.columns:
            try:
                length = max(len(str(cell.value)) for cell in column_cells if cell.value is not None)
                worksheet.column_dimensions[column_cells[0].column_letter].width = min(length + 3, 30)
            except Exception:
                worksheet.column_dimensions[column_cells[0].column_letter].width = 15
    excel_buffer.seek(0)

    st.download_button(
        label="📊 Filtrelenmiş Veriyi İndir (Excel)",
        data=excel_buffer,
        file_name=f"stok_hareketleri_{bugun.strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        width="stretch"
    )

    # PDF Rapor Butonu (kullanıcı talebi - tüm hareketler)
    if st.button("📄 Tüm Hareketleri PDF Rapor Olarak İndir", width="stretch"):
        pdf_bytes = generate_pdf_report(df)  # Tüm veri (filtre uygulanmadan)
        st.download_button(
            label="📥 PDF Raporu İndir",
            data=pdf_bytes,
            file_name=f"Serteser_Branda_Stok_Raporu_{bugun.strftime('%Y%m%d')}.pdf",
            mime="application/pdf",
            width="stretch"
        )

with col_grafik:
    st.subheader("📊 Stok Dağılım Oranı (Güncel)")
    stok_ozet = pd.DataFrame({
        "Kumaş Rengi": ["GRİ", "SİYAH", "POMPIX"],
        "Mevcut Metraj (m)": [gri_stok, siyah_stok, pompix_stok]
    })
    st.bar_chart(
        data=stok_ozet,
        x="Kumaş Rengi",
        y="Mevcut Metraj (m)",
        color="#4A90E2",
        width="stretch"
    )

    st.subheader("📈 Bu Ay Üretim Dağılımı (Adet)")
    if not bu_ay_cikis.empty:
        uretim_ozet = bu_ay_cikis.groupby("Ürün")["Adet"].sum().reset_index()
        uretim_ozet = uretim_ozet[uretim_ozet["Adet"] > 0]
        if not uretim_ozet.empty:
            st.bar_chart(uretim_ozet, x="Ürün", y="Adet", width="stretch")
        else:
            st.caption("Bu ay henüz üretim kaydı yok.")
    else:
        st.caption("Bu ay henüz üretim kaydı yok.")

# --- ALT PANEL: ÜRETİM ÖZETİ + PARAMETRELER ---
with st.expander("📊 Detaylı Üretim Özeti (Tüm Zamanlar)", expanded=False):
    uretim_tum = df[df["Tür"] == "ÇIKIŞ"].groupby(["Ürün", "Renk"])["Adet"].sum().reset_index()
    uretim_tum = uretim_tum[uretim_tum["Adet"] > 0].sort_values("Adet", ascending=False)
    if not uretim_tum.empty:
        st.dataframe(uretim_tum, hide_index=True, width="stretch")
    else:
        st.caption("Henüz üretim kaydı bulunmuyor.")

with st.expander("⚙️ Sistem Birim Çarpan Ayarlarını Görüntüle (Sabit)", expanded=False):
    st.table(
        pd.DataFrame(
            list(METRAJ_SABITLERI.items()),
            columns=["Ürün Tipi", "Harcanan Standart Metraj (m)"]
        )
    )
    st.caption("Bu değerler kod içinde sabittir. Değiştirmek isterseniz app.py dosyasındaki METRAJ_SABITLERI sözlüğünü güncelleyin.")

st.write("---")

# --- ALT BİLGİ ---
col_a, col_b = st.columns(2)
with col_a:
    st.caption(f"Toplam kayıt sayısı: **{len(df)}** | Veri: SQLite (Render disk ile kalıcı)")
with col_b:
    st.caption("Serteser Branda Stok v2026 • Veriler tarayıcıda değil, kalıcı SQLite + disk'te saklanır (Render uyumlu).")

# Debug / Gelişmiş (gizli)
with st.expander("🛠️ Gelişmiş: Ham Veri (Sadece Geliştirici)", expanded=False):
    st.dataframe(df, width="stretch", hide_index=True)
    st.caption("Not: Bu bölüm sadece yerel geliştirme için. Render'da dosya sistemi salt okunur olabilir.")
