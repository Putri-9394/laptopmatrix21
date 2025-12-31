# ==========================================================
# 💻 SPK Laptop - API Flask (Metode SAW)
# Dibuat oleh: Putri Padilah
# ==========================================================

from flask import Flask, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import datetime


# ==========================
# ⚙️ BAGIAN 1 — KONFIGURASI DASAR
# ==========================
app = Flask(__name__)
CORS(app)

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',  # sesuaikan kalau pakai password MySQL
    'database': 'db_spk_laptop'
}


# ==========================
# 🧩 BAGIAN 2 — FUNGSI BANTUAN
# ==========================
def log(msg):
    print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] 🔹 {msg}")


def get_db_connection():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            log("✅ Koneksi ke database berhasil")
            return conn
    except Error as e:
        log(f"❌ Gagal koneksi ke MySQL: {e}")
    return None


# ==========================
# 🎨 BAGIAN 3 — HALAMAN UTAMA
# ==========================
@app.route('/')
def home():
    return '''
    <html>
        <head><title>💻 API SPK Laptop - SAW Method</title></head>
        <body style="font-family:sans-serif;text-align:center;padding:50px;background:#222;color:white;">
            <h1>⚙️ API SPK Laptop - Metode SAW</h1>
            <p>Server berjalan dengan sukses ✅</p>
            <p>Gunakan endpoint berikut:</p>
            <ul style="text-align:left;display:inline-block;">
                <li>POST /api/hitung — Hitung SAW</li>
                <li>GET /api/laptops — Lihat semua laptop</li>
                <li>GET /api/laptops/&lt;id&gt; — Lihat 1 laptop</li>
                <li>POST /api/laptops — Tambah laptop</li>
                <li>PUT /api/laptops/&lt;id&gt; — Update laptop</li>
                <li>DELETE /api/laptops/&lt;id&gt; — Hapus laptop</li>
            </ul>
        </body>
    </html>
    '''


# ==========================
# 🧮 BAGIAN 4 — HITUNG SAW
# ==========================
@app.route('/api/hitung', methods=['POST'])
def hitung_saw():
    try:
        data = request.get_json(force=True)
        required_keys = ['w_harga', 'w_ram', 'w_prosesor', 'w_gpu', 'w_ssd', 'w_berat']
        if not all(k in data for k in required_keys):
            return jsonify({"message": "❗ Data bobot tidak lengkap."}), 400

        bobot = {k.replace('w_', ''): float(v) for k, v in data.items()}
        conn = get_db_connection()
        if conn is None:
            return jsonify({"message": "❌ Koneksi database gagal."}), 500

        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM laptops")
        laptops = cursor.fetchall()

        if not laptops:
            return jsonify({"message": "❗ Data laptop kosong."}), 404

        cursor.execute("""
            SELECT MIN(harga) AS min_harga, MAX(ram) AS max_ram, 
                   MAX(skor_prosesor) AS max_prosesor, MAX(skor_gpu) AS max_gpu, 
                   MAX(ssd) AS max_ssd, MIN(berat) AS min_berat
            FROM laptops
        """)
        minmax = cursor.fetchone()

        hasil = []
        for l in laptops:
            r_harga = minmax['min_harga'] / l['harga']
            r_ram = l['ram'] / minmax['max_ram']
            r_prosesor = l['skor_prosesor'] / minmax['max_prosesor']
            r_gpu = l['skor_gpu'] / minmax['max_gpu']
            r_ssd = l['ssd'] / minmax['max_ssd']
            r_berat = minmax['min_berat'] / l['berat']

            skor = (
                bobot['harga'] * r_harga +
                bobot['ram'] * r_ram +
                bobot['prosesor'] * r_prosesor +
                bobot['gpu'] * r_gpu +
                bobot['ssd'] * r_ssd +
                bobot['berat'] * r_berat
            )

            hasil.append({'nama_laptop': l['nama_laptop'], 'skor': round(skor, 4)})

        hasil_urut = sorted(hasil, key=lambda x: x['skor'], reverse=True)
        return jsonify({"message": "✅ Perhitungan SAW berhasil", "hasil": hasil_urut}), 200

    except Exception as e:
        return jsonify({"message": f"❌ Terjadi kesalahan server: {e}"}), 500
    finally:
        if 'cursor' in locals(): cursor.close()
        if 'conn' in locals() and conn.is_connected(): conn.close()


# ==========================
# 📦 BAGIAN 5 — CRUD LAPTOP
# ==========================

@app.route('/api/laptops', methods=['GET'])
def get_laptops():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM laptops ORDER BY id_laptop ASC")
    data = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(data), 200


@app.route('/api/laptops/<int:id_laptop>', methods=['GET'])
def get_laptop_by_id(id_laptop):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM laptops WHERE id_laptop = %s", (id_laptop,))
    data = cursor.fetchone()
    cursor.close()
    conn.close()
    if data:
        return jsonify(data), 200
    else:
        return jsonify({"message": "Laptop tidak ditemukan"}), 404


@app.route('/api/laptops', methods=['POST'])
def add_laptop():
    data = request.json
    required = ['nama_laptop', 'harga', 'ram', 'skor_prosesor', 'skor_gpu', 'ssd', 'berat']
    if not all(k in data for k in required):
        return jsonify({"message": "❗ Data tidak lengkap"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO laptops (nama_laptop, harga, ram, skor_prosesor, skor_gpu, ssd, berat)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        data['nama_laptop'], data['harga'], data['ram'],
        data['skor_prosesor'], data['skor_gpu'], data['ssd'], data['berat']
    ))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "✅ Laptop berhasil ditambahkan"}), 201


@app.route('/api/laptops/<int:id_laptop>', methods=['PUT'])
def update_laptop(id_laptop):
    data = request.json
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE laptops SET 
            nama_laptop=%s, harga=%s, ram=%s, skor_prosesor=%s, skor_gpu=%s, ssd=%s, berat=%s
        WHERE id_laptop=%s
    """, (
        data.get('nama_laptop'), data.get('harga'), data.get('ram'),
        data.get('skor_prosesor'), data.get('skor_gpu'), data.get('ssd'),
        data.get('berat'), id_laptop
    ))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "✅ Laptop berhasil diperbarui"}), 200


@app.route('/api/laptops/<int:id_laptop>', methods=['DELETE'])
def delete_laptop(id_laptop):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM laptops WHERE id_laptop = %s", (id_laptop,))
    conn.commit()
    rows = cursor.rowcount
    cursor.close()
    conn.close()
    if rows > 0:
        return jsonify({"message": "✅ Laptop berhasil dihapus"}), 200
    else:
        return jsonify({"message": "❗ Laptop tidak ditemukan"}), 404


@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"message": "Data tidak dikirim"}), 400

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"message": "Username dan password wajib diisi"}), 400

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT id_admin, username, password, nama_lengkap, role
            FROM admin
            WHERE username = %s
        """, (username,))

        admin = cursor.fetchone()

        if not admin:
            return jsonify({"message": "Username atau password salah"}), 401

        # ❗ PAKAI PASSWORD BIASA DULU
        if admin['password'] != password:
            return jsonify({"message": "Username atau password salah"}), 401

        return jsonify({
            "message": "Login admin berhasil",
            "admin": {
                "id_admin": admin['id_admin'],
                "username": admin['username'],
                "nama_lengkap": admin['nama_lengkap'],
                "role": admin['role']
            }
        }), 200

    except Exception as e:
        return jsonify({"message": f"Error server: {str(e)}"}), 500

    finally:
        if 'cursor' in locals():
            cursor.close()
        if 'conn' in locals() and conn.is_connected():
            conn.close()


# ==========================
# 🚀 RUN SERVER
# ==========================
if __name__ == '__main__':
    app.run(debug=True, port=5000)

