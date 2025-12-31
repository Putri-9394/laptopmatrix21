<?php
// File: config.php

// === 1. Konfigurasi Database ===
$db_host = 'localhost';
$db_user = 'root';
$db_pass = ''; // Kosongkan jika default Laragon/XAMPP
$db_name = 'db_spk_laptop';

// === 2. Koneksi ke Database ===
$conn = new mysqli($db_host, $db_user, $db_pass, $db_name);

// === 3. Cek Koneksi ===
if ($conn->connect_error) {
    die(json_encode([
        "status" => "error",
        "message" => "Koneksi gagal: " . $conn->connect_error
    ]));
}

// Opsional: set charset biar tidak error huruf (misal data ada aksen atau simbol)
$conn->set_charset("utf8");

// === 4. Jika ingin digunakan di banyak file, kamu bisa require_once ini ===
// Contoh: include_once('config.php');
?>
