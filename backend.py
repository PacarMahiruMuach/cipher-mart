import sqlite3
from web3 import Web3
from cryptography.fernet import Fernet

# ==========================================
# KONFIGURASI KRIPTOGRAFI
# ==========================================
KEY = b'c2VjcmV0X2tleV9mb3JfZmVybmV0X2VuY3J5cHRpb24='
cipher = Fernet(KEY)

# ==========================================
# KONFIGURASI DATABASE
# ==========================================
def init_db():
    conn = sqlite3.connect('marketplace.db', check_same_thread=False)
    c = conn.cursor()
    # Hapus kata AUTOINCREMENT
    c.execute('CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL, encrypted_license BLOB)')
    conn.commit()
    return conn, c

conn, c = init_db()

# ==========================================
# KONFIGURASI WEB3 & SMART CONTRACT
# ==========================================
RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"
web3 = Web3(Web3.HTTPProvider(RPC_URL))

CONTRACT_ADDRESS = "0xc0cbDcd928C7b990f4F23959e74870B2F8a70A14"
CONTRACT_ABI = [
    {"inputs": [{"internalType": "uint256", "name": "_productId", "type": "uint256"}], "name": "buyProduct", "outputs": [], "stateMutability": "payable", "type": "function"},
    {"inputs": [{"internalType": "uint256", "name": "_productId", "type": "uint256"}, {"internalType": "address", "name": "_buyer", "type": "address"}], "name": "checkOwnership", "outputs": [{"internalType": "bool", "name": "", "type": "bool"}], "stateMutability": "view", "type": "function"},
    {"inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}, {"internalType": "address", "name": "", "type": "address"}], "name": "hasPurchased", "outputs": [{"internalType": "bool", "name": "", "type": "bool"}], "stateMutability": "view", "type": "function"}
]
contract = web3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)

# ==========================================
# FUNGSI-FUNGSI BACKEND
# ==========================================
def encrypt_and_save_product(product_id, name, price, license_key):
    encrypted_data = cipher.encrypt(license_key.encode())
    # Tambahkan id ke dalam perintah INSERT
    c.execute("INSERT INTO products (id, name, price, encrypted_license) VALUES (?, ?, ?, ?)", (product_id, name, price, encrypted_data))
    conn.commit()
    return product_id, encrypted_data.decode()

def check_web3_connection():
    return web3.is_connected()

def is_valid_address(address):
    return web3.is_address(address)

def verify_and_decrypt(product_id, buyer_address):
    try:
        # 1. Cek dulu apakah ada data di Database Lokal
        c.execute("SELECT name, encrypted_license FROM products WHERE id=?", (product_id,))
        result = c.fetchone()
        
        # Jika result None (ID tidak ditemukan di SQLite)
        if result is None:
            return {"status": "error", "message": f"❌ Akses Ditolak: ID Produk {product_id} tidak terdaftar di sistem CipherMart!"}
        
        # 2. Jika ID ditemukan, baru cek ke Blockchain apakah dompet ini pemiliknya
        is_owner = contract.functions.checkOwnership(product_id, web3.to_checksum_address(buyer_address)).call()
        
        # Jika dompet berbeda dengan yang ada di Smart Contract
        if not is_owner:
            return {"status": "error", "message": f"⛔ Akses Ditolak: Dompet {buyer_address} bukan pemilik sah dari lisensi ini!"}
        
        # 3. Jika ID ada dan Dompet terbukti sah, barulah lakukan dekripsi
        decrypted_license = cipher.decrypt(result[1]).decode()
        return {"status": "success", "name": result[0], "license": decrypted_license}
        
    except Exception as e:
        return {"status": "error", "message": f"Terjadi kesalahan: {str(e)}"}
