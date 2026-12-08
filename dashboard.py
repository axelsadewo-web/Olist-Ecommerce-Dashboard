
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Konfigurasi halaman
st.set_page_config(
    page_title="Olist E-Commerce Dashboard",
    page_icon="📊",
    layout="wide"
)

# Judul dashboard
st.title("📊 Analisis E-Commerce Olist")
st.write(
    "Dashboard analisis performa penjualan, "
    "kepuasan pelanggan, dan ketepatan pengiriman."
)

# Membaca dataset
@st.cache_data
def load_data():
    orders = pd.read_csv("data/olist_orders_dataset.csv")
    items = pd.read_csv("data/olist_order_items_dataset.csv")
    products = pd.read_csv("data/olist_products_dataset.csv")
    reviews = pd.read_csv("data/olist_order_reviews_dataset.csv")

    return orders, items, products, reviews


orders, items, products, reviews = load_data()

# Mengubah kolom tanggal
orders['order_purchase_timestamp'] = pd.to_datetime(
    orders['order_purchase_timestamp'], errors='coerce'
)

orders['order_delivered_customer_date'] = pd.to_datetime(
    orders['order_delivered_customer_date'], errors='coerce'
)

orders['order_estimated_delivery_date'] = pd.to_datetime(
    orders['order_estimated_delivery_date'], errors='coerce'
)

# Menggabungkan dataset
df = orders.merge(items, on='order_id', how='inner')
df = df.merge(products, on='product_id', how='left')

# Mengambil pesanan yang sudah terkirim
df = df[df['order_status'] == 'delivered'].copy()

# Menghitung indikator utama
total_pesanan = df['order_id'].nunique()
total_penjualan = df['price'].sum()
rata_rata_harga = df['price'].mean()

# Menampilkan metrik
st.header("Ringkasan Penjualan")

col1, col2, col3 = st.columns(3)

col1.metric("Total Pesanan", f"{total_pesanan:,}")
col2.metric("Total Penjualan", f"R$ {total_penjualan:,.2f}")
col3.metric("Rata-rata Harga Produk", f"R$ {rata_rata_harga:,.2f}")

# Grafik perkembangan penjualan bulanan
st.header("Perkembangan Penjualan")

df['order_year_month'] = (
    df['order_purchase_timestamp'].dt.to_period('M').astype(str)
)

penjualan_bulanan = df.groupby('order_year_month').agg(
    total_penjualan=('price', 'sum'),
    total_pesanan=('order_id', 'nunique')
)

st.line_chart(penjualan_bulanan['total_penjualan'])

st.subheader("Jumlah Pesanan per Bulan")
st.bar_chart(penjualan_bulanan['total_pesanan'])

# Grafik rating pelanggan
st.header("Kepuasan Pelanggan")

distribusi_rating = reviews['review_score'].value_counts().sort_index()

st.bar_chart(distribusi_rating)

# Grafik ketepatan pengiriman
st.header("Ketepatan Pengiriman")

data_pengiriman = orders[
    orders['order_status'] == 'delivered'
].dropna(
    subset=[
        'order_delivered_customer_date',
        'order_estimated_delivery_date'
    ]
).copy()

data_pengiriman['delivery_delay_days'] = (
    data_pengiriman['order_delivered_customer_date']
    - data_pengiriman['order_estimated_delivery_date']
).dt.total_seconds() / 86400

data_pengiriman['status_pengiriman'] = data_pengiriman[
    'delivery_delay_days'
].apply(
    lambda x: 'Terlambat' if x > 0 else 'Tepat Waktu / Lebih Cepat'
)

status_pengiriman = data_pengiriman[
    'status_pengiriman'
].value_counts()

fig, ax = plt.subplots(figsize=(6, 4))

ax.pie(
    status_pengiriman,
    labels=status_pengiriman.index,
    autopct='%1.1f%%',
    startangle=90
)

ax.set_title("Persentase Ketepatan Pengiriman")

st.pyplot(fig)

# Kesimpulan
st.header("Kesimpulan")

st.write(
    "Dashboard ini menyajikan perkembangan penjualan, "
    "distribusi rating pelanggan, dan ketepatan pengiriman "
    "berdasarkan dataset E-Commerce Olist."
)

st.caption("Sumber data: Olist Brazilian E-Commerce Public Dataset")
