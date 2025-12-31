<?php
// File: api/hitung.php

// 1. Headers untuk REST API (JSON & CORS)
header("Content-Type: application/json; charset=UTF-8");
header("Access-Control-Allow-Origin: *"); // Izinkan akses dari mana saja
header("Access-Control-Allow-Methods: POST, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Access-Control-Allow-Headers, Authorization, X-Requested-With");

// Untuk permintaan OPTIONS (preflight) — agar fetch() tidak gagal
if ($_SERVER['REQUEST_METHOD'] === 'OPTIONS') {
    http_response_code(200);
    exit();
}

include_once '../config.php'; // Hubungkan ke database

// 2. Ambil data JSON dari frontend
$input = file_get_contents("php://input");
$data = json_decode($input);

// Validasi JSON
if (!$data) {
    http_response_code(400);
    echo json_encode(["message" => "Format data tidak valid."]);
    exit();
}

// 3. Validasi bobot
$required = ['w_harga', 'w_ram', 'w_cpu', 'w_gpu', 'w_ssd', 'w_berat'];
foreach ($required as $key) {
    if (!isset($data->$key)) {
        http_response_code(400);
        echo json_encode(["message" => "Data bobot '$key' tidak lengkap."]);
        exit();
    }
}

// 4. Simpan bobot dalam array asosiatif
$bobot = [
    'harga' => (float) $data->w_harga,
    'ram'   => (float) $data->w_ram,
    'cpu'   => (float) $data->w_cpu,
    'gpu'   => (float) $data->w_gpu,
    'ssd'   => (float) $data->w_ssd,
    'berat' => (float) $data->w_berat,
];

try {
    // 5. Ambil data laptop
    $laptops = [];
    $result = $conn->query("SELECT * FROM laptops");

    if (!$result || $result->num_rows === 0) {
        http_response_code(404);
        echo json_encode(["message" => "Data laptop kosong."]);
        exit();
    }

    while ($row = $result->fetch_assoc()) {
        $laptops[] = $row;
    }

    // 6. Ambil nilai min/max untuk normalisasi
    $minmax = $conn->query("
        SELECT
            MIN(harga) AS min_harga,
            MAX(ram) AS max_ram,
            MAX(skor_cpu) AS max_cpu,
            MAX(skor_gpu) AS max_gpu,
            MAX(ssd) AS max_ssd,
            MIN(berat) AS min_berat
        FROM laptops
    ")->fetch_assoc();

    // 7. Hitung normalisasi dan skor SAW
    $hasil_saw = [];
    foreach ($laptops as $l) {
        $r_harga = $minmax['min_harga'] / $l['harga']; // cost
        $r_ram   = $l['ram'] / $minmax['max_ram'];
        $r_cpu   = $l['skor_cpu'] / $minmax['max_cpu'];
        $r_gpu   = $l['skor_gpu'] / $minmax['max_gpu'];
        $r_ssd   = $l['ssd'] / $minmax['max_ssd'];
        $r_berat = $minmax['min_berat'] / $l['berat']; // cost

        $skor = (
            ($bobot['harga'] * $r_harga) +
            ($bobot['ram'] * $r_ram) +
            ($bobot['cpu'] * $r_cpu) +
            ($bobot['gpu'] * $r_gpu) +
            ($bobot['ssd'] * $r_ssd) +
            ($bobot['berat'] * $r_berat)
        );

        $hasil_saw[] = [
            "nama_laptop" => $l['nama_laptop'],
            "skor" => round($skor, 4)
        ];
    }

    // 8. Urutkan hasil berdasarkan skor tertinggi
    usort($hasil_saw, fn($a, $b) => $b['skor'] <=> $a['skor']);

    // 9. Kirim hasil ke frontend
    http_response_code(200);
    echo json_encode($hasil_saw, JSON_PRETTY_PRINT);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["message" => "Kesalahan server: " . $e->getMessage()]);
}

// 10. Tutup koneksi
$conn->close();
?>
