import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Dashboard Keuangan Mahasiswa", page_icon="💸", layout="wide")
st.title("💸 Dashboard Penerimaan & Pengeluaran Mahasiswa")
st.write("Pantau pemasukan & pengeluaran kamu dengan mode Mingguan & Bulanan 👇")

# File Upload
uploaded = st.file_uploader("📂 Upload Data (Excel/CSV)", type=["xlsx", "csv"])

# Contoh Data Otomatis
if uploaded:
    if uploaded.name.endswith(".csv"):
        df = pd.read_csv(uploaded)
    else:
        df = pd.read_excel(uploaded)
else:
    st.info("Belum ada data diupload. Menggunakan contoh data otomatis.")
    df = pd.DataFrame({
        "Tanggal": pd.date_range("2025-01-01", periods=30),
        "Tipe": ["Pemasukan", "Pengeluaran"] * 15,
        "Deskripsi": ["Uang Kiriman", "Makan", "Part-time", "Transport",
                      "Beasiswa", "Nongkrong", "Tabungan", "Pulsa",
                      "Freelance", "Kopi", "Uang Kiriman", "Makan", 
                      "Part-time", "Fotocopy", "Transport"] * 2,
        "Jumlah": [800000, -50000, 200000, -30000, 1000000, -45000,
                  -60000, -25000, 150000, -20000, 700000, -30000,
                  100000, -15000, -20000] * 2
    })

# Pastikan type kolom
df["Tanggal"] = pd.to_datetime(df["Tanggal"])
df["Jumlah"] = pd.to_numeric(df["Jumlah"], errors="coerce")

# Pilih Mode
mode = st.radio("Pilih Mode Tampilan", ["Bulanan", "Mingguan"])

# Buat kolom periode
df["Bulan"] = df["Tanggal"].dt.to_period("M").astype(str)
df["Minggu"] = df["Tanggal"].dt.isocalendar().week.astype(str)

# Pilih dashboard summary berdasarkan mode
periode_col = "Bulan" if mode == "Bulanan" else "Minggu"

# Hitung agregat
grouped = df.groupby([periode_col, "Tipe"])["Jumlah"].sum().unstack(fill_value=0).reset_index()
grouped["Net"] = grouped["Pemasukan"] - grouped["Pengeluaran"].abs()

# KPI Summary Keseluruhan
total_income = grouped["Pemasukan"].sum()
total_expense = grouped["Pengeluaran"].abs().sum()
net = total_income - total_expense

col1, col2, col3 = st.columns(3)
col1.metric("Total Pemasukan", f"Rp {total_income:,.0f}")
col2.metric("Total Pengeluaran", f"Rp {total_expense:,.0f}")
col3.metric("Sisa Uang", f"Rp {net:,.0f}")

# Line Chart
st.subheader(f"📈 Tren {mode} Pemasukan vs Pengeluaran")
fig_trend = px.line(
    grouped, x=periode_col, y=["Pemasukan", "Pengeluaran", "Net"],
    markers=True, title=f"Tren Keuangan per {mode}"
)
st.plotly_chart(fig_trend, use_container_width=True)

# PIe Pengeluaran
st.subheader(f"🥧 Komposisi Pengeluaran per {mode}")
periode_selected = st.selectbox(f"Pilih {mode}", grouped[periode_col])

filtered = df[df[periode_col] == periode_selected]
exp_filtered = filtered[filtered["Tipe"] == "Pengeluaran"]

if not exp_filtered.empty:
    fig_pie = px.pie(
        exp_filtered, names="Deskripsi", values=abs(exp_filtered["Jumlah"]),
        title=f"Distribusi Pengeluaran {periode_selected}"
    )
    st.plotly_chart(fig_pie, use_container_width=True)
else:
    st.info("Tidak ada pengeluaran pada periode ini.")

# Tabel Detail Transaksi
st.subheader("📋 Detail Transaksi")
st.dataframe(df)

st.caption("Dashboard Keuangan Mahasiswa — dibuat oleh kamu 😎")
