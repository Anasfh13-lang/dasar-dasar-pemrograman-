import pandas as pd
import streamlit as st

st.title("Dashboard Penjualan Kantin")


def baca_csv(sumber):
    return pd.read_csv(sumber, sep=None, engine="python", encoding="utf-8-sig")


file = st.sidebar.file_uploader("Unggah file CSV data kantin", type="csv")

if file is None:
    st.info("Silakan unggah file CSV lewat sidebar di sebelah kiri untuk menampilkan dashboard.")
    st.stop()

df = baca_csv(file)
df.columns = df.columns.str.strip().str.lower()

kolom_wajib = {"tanggal", "menu", "kategori", "harga", "jumlah", "total"}
if not kolom_wajib.issubset(df.columns):
    st.error(
        "Kolom CSV harus: tanggal, menu, kategori, harga, jumlah, total. "
        f"Kolom yang terbaca: {', '.join(df.columns)}"
    )
    st.stop()

for kol in ["harga", "jumlah", "total"]:
    df[kol] = pd.to_numeric(df[kol], errors="coerce")

df["tanggal"] = pd.to_datetime(df["tanggal"], format="%m/%d/%Y", errors="coerce")
df = df.dropna(subset=["tanggal", "harga", "jumlah", "total"])

if df.empty:
    st.warning("Tidak ada baris data yang valid di file ini.")
    st.stop()

st.sidebar.header("Filter")
kategori = st.sidebar.selectbox(
    "Kategori", ["Semua"] + sorted(df["kategori"].unique().tolist())
)
tanggal = st.sidebar.selectbox(
    "Tanggal",
    ["Semua"] + sorted(df["tanggal"].dt.date.unique().tolist()),
    format_func=lambda x: x if x == "Semua" else x.strftime("%d/%m/%Y"),
)

data = df.copy()
if kategori != "Semua":
    data = data[data["kategori"] == kategori]
if tanggal != "Semua":
    data = data[data["tanggal"].dt.date == tanggal]

if data.empty:
    st.warning("Tidak ada data untuk filter yang dipilih.")
    st.stop()

kol1, kol2 = st.columns(2)
total_pendapatan = int(data["total"].sum())
kol1.metric("Total pendapatan", f"Rp {total_pendapatan:,}".replace(",", "."))
kol2.metric("Total porsi terjual", int(data["jumlah"].sum()))

tab1, tab2 = st.tabs(["Tabel", "Grafik"])
tampil = data.copy()
tampil["tanggal"] = tampil["tanggal"].dt.strftime("%d/%m/%Y")
tab1.dataframe(tampil, width="stretch", hide_index=True)

per_menu = data.groupby("menu", as_index=False)["total"].sum()
tab2.bar_chart(per_menu, x="menu", y="total")