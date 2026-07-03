import streamlit as st
import backend

# ==========================================
# KONFIGURASI HALAMAN & CUSTOM CSS
# ==========================================
st.set_page_config(page_title="CipherMart", layout="centered")

# CSS Minimalis, Elegan, dan adaptif untuk Dark Mode
st.markdown("""
    <style>
    /* Mengatur Header Utama */
    .main-header {
        text-align: center;
        font-family: 'Inter', sans-serif;
        font-weight: 600;
        padding-bottom: 15px;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
        margin-bottom: 30px;
    }
    
    /* Panel Informasi yang lebih subtle (tidak mencolok mata) */
    .info-panel {
        padding: 12px 16px;
        background-color: rgba(59, 130, 246, 0.1);
        border-left: 3px solid #3b82f6;
        border-radius: 4px;
        font-size: 0.9rem;
        margin-bottom: 24px;
        color: inherit;
    }
    
    /* Desain Tombol yang lebih modern */
    .stButton>button {
        background-color: #2563eb;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.6rem;
        font-weight: 500;
        transition: all 0.2s ease;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #1d4ed8;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    /* Kotak Hasil Dekripsi (Success Box) */
    .success-box {
        padding: 24px;
        border-radius: 8px;
        border: 1px solid rgba(16, 185, 129, 0.3);
        background-color: rgba(16, 185, 129, 0.05);
        text-align: center;
        margin-top: 15px;
    }
    
    /* Teks Kunci Lisensi */
    .license-code {
        font-family: 'Courier New', Courier, monospace;
        font-size: 1.5rem;
        color: #10b981;
        font-weight: bold;
        letter-spacing: 3px;
        margin-top: 12px;
    }
    
    /* Menyembunyikan elemen bawaan Streamlit yang mengganggu */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# Header Utama (Tanpa Emoji)
st.markdown("<h1 class='main-header'>CipherMart</h1>", unsafe_allow_html=True)

# Membuat Tab yang lebih bersih
tab1, tab2 = st.tabs(["Panel Penjual", "Panel Pembeli"])

# ==========================================
# TAB 1: SISI PENJUAL
# ==========================================
with tab1:
    st.markdown("<div class='info-panel'>Enkripsi kunci lisensi menggunakan AES-128 dan simpan data secara aman ke database lokal.</div>", unsafe_allow_html=True)
    
    # Input untuk Custom ID diletakkan di atas agar jelas
    custom_id = st.number_input("Masukkan ID Produk (Angka Custom)", min_value=1, step=1)
    
    col1, col2 = st.columns(2)
    with col1:
        prod_name = st.text_input("Nama Produk")
        prod_price = st.number_input("Harga (ETH)", min_value=0.0001, format="%f")
    with col2:
        prod_license = st.text_input("Kunci Lisensi Asli", type="password")
        st.write("") # Memberi jarak agar sejajar
        st.write("")
        submit_btn = st.button("Enkripsi & Simpan Data")

    if submit_btn and prod_name and prod_license:
        # Masukkan custom_id ke dalam fungsi backend
        p_id, cipher_txt = backend.encrypt_and_save_product(int(custom_id), prod_name, prod_price, prod_license)
        st.success(f"Data tersimpan. ID Produk: {p_id}")
        
        with st.expander("Lihat Ciphertext (Data Terenkripsi)"):
            st.code(cipher_txt, language='text')

# ==========================================
# TAB 2: SISI PEMBELI
# ==========================================
with tab2:
    st.markdown("<div class='info-panel'>Verifikasi kepemilikan melalui Smart Contract di jaringan Sepolia untuk mendekripsi lisensi.</div>", unsafe_allow_html=True)
    
    col3, col4 = st.columns([1, 2.5])
    with col3:
        check_id = st.number_input("ID Produk", min_value=1, step=1)
    with col4:
        buyer_address = st.text_input("Alamat Dompet (Public Key)")


    st.write("") # Spacing
    verify_btn = st.button("Verifikasi Blockchain & Dekripsi")

    if verify_btn:
        if not backend.check_web3_connection():
            st.error("Gagal terhubung ke RPC Sepolia. Periksa koneksi internet Anda.")
        elif not backend.is_valid_address(buyer_address):
            st.warning("Format alamat dompet tidak valid.")
        else:
            with st.spinner("Memvalidasi transaksi di buku besar blockchain..."):
                result = backend.verify_and_decrypt(check_id, buyer_address)
                
                if result["status"] == "success":
                    # Menampilkan hasil dengan desain UI yang bersih
                    st.markdown(f"""
                    <div class='success-box'>
                        <div style='font-size: 0.9rem; opacity: 0.8;'>Akses diverifikasi untuk produk: <b>{result['name']}</b></div>
                        <div class='license-code'>{result['license']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(result["message"])