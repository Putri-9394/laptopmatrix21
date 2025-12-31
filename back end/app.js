// Load environment variables
require('dotenv').config();

const express = require('express');
const mysql = require('mysql2/promise');
const cors = require('cors'); // ← tambahkan ini untuk akses dari frontend

const app = express();
app.use(cors()); // aktifkan CORS
app.use(express.json()); // biar bisa handle JSON body

// Fungsi koneksi database
async function getConn() {
  try {
    const connection = await mysql.createConnection({
      host: process.env.DB_HOST || 'localhost',
      user: process.env.DB_USER || 'root',
      password: process.env.DB_PASS || '',
      database: process.env.DB_NAME || 'db_laptopmatrix',
      port: process.env.DB_PORT || 3306
    });
    return connection;
  } catch (err) {
    console.error('❌ Gagal koneksi ke database:', err.message);
    throw err;
  }
}

// Route: ambil data dari tabel products
app.get('/data', async (req, res) => {
  try {
    const conn = await getConn();
    const [rows] = await conn.query('SELECT * FROM products LIMIT 50');
    await conn.end();
    res.json(rows);
  } catch (err) {
    console.error('❌ Error Query:', err.message);
    res.status(500).json({ error: err.message });
  }
});

// Route: login admin
app.post('/login', (req, res) => {
  const { username, password } = req.body;

  // Untuk sementara, kita pakai username & password statis
  // Nantinya, ini harus diganti dengan pengecekan ke database
  if (username === 'admin' && password === 'admin') {
    // Pengguna dan kata sandi cocok
    res.json({ success: true, message: 'Login berhasil!' });
  } else {
    // Jika tidak cocok, kirim error 401 (Unauthorized)
    res.status(401).json({ success: false, message: 'Username atau password salah.' });
  }
});

// Jalankan server
const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`✅ Server berjalan di: http://localhost:${PORT}/data`);
});
