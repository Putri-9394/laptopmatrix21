<?php 
header("Access-Control-Allow-Origin: *");
header("Content-Type: application/json");

// === 1. Konfigurasi Database ===
$host = "localhost";
$username = "root";
$password = "";
$db_name = "db_spk_laptop";

// === 2. Koneksi ===
$conn = new mysqli($host, $username, $password, $db_name);
if ($conn->connect_error) {
    http_response_code(500);
    die(json_encode(["message" => "Koneksi gagal: " . $conn->connect_error]));
}

// === 3. Ambil JSON dari frontend ===
$input = json_decode(file_get_contents("php://input"), true);

if (!$input) {
    http_response_code(400);
    echo json_encode(["message" => "Tidak ada data JSON yang dikirim."]);
    exit;
}

// wajib ada:
$required_keys = ['w_harga', 'w_ram', 'w_prosesor', 'w_gpu', 'w_ssd', 'w_berat'];
foreach ($required_keys as $key) {
    if (!isset($input[$key])) {
        http_response_code(400);
        echo json_encode(["message" => "Data bobot tidak lengkap."]);
        exit;
    }
}

// === 4. Simpan bobot ===
$bobot = [
    'harga'     => (float)$input['w_harga'],
    'ram'       => (float)$input['w_ram'],
    'prosesor'  => (float)$input['w_prosesor'],   // ✔ GANTI CPU → PROSESOR
    'gpu'       => (float)$input['w_gpu'],
    'ssd'       => (float)$input['w_ssd'],
    'berat'     => (float)$input['w_berat']
];

// === 5. Ambil data laptop ===
$sql = "SELECT * FROM laptops";
$result = $conn->query($sql);

if ($result->num_rows === 0) {
    echo json_encode(["message" => "Data laptop kosong."]);
    exit;
}

$laptops = [];
while ($row = $result->fetch_assoc()) {
    $laptops[] = $row;
}

// === 6. Min-max ===
$minmax_sql = "
    SELECT
        MIN(harga) AS min_harga,
        MAX(ram) AS max_ram,
        MAX(skor_prosesor) AS max_prosesor,  -- ✔ CPU → PROSESOR
        MAX(skor_gpu) AS max_gpu,
        MAX(ssd) AS max_ssd,
        MIN(berat) AS min_berat
    FROM laptops
";
$minmax_result = $conn->query($minmax_sql);
$minmax = $minmax_result->fetch_assoc();

// === 7. Proses SAW ===
$hasil = [];

foreach ($laptops as $laptop) {

    $harga      = (float)$laptop['harga'];
    $ram        = (float)$laptop['ram'];
    $prosesor   = (float)$laptop['skor_prosesor'];   // ✔ CPU → PROSESOR
    $gpu        = (float)$laptop['skor_gpu'];
    $ssd        = (float)$laptop['ssd'];
    $berat      = (float)$laptop['berat'];

    // Normalisasi
    $r_harga       = $minmax['min_harga'] / $harga;
    $r_ram         = $ram / $minmax['max_ram'];
    $r_prosesor    = $prosesor / $minmax['max_prosesor'];  // ✔ CPU → PROSESOR
    $r_gpu         = $gpu / $minmax['max_gpu'];
    $r_ssd         = $ssd / $minmax['max_ssd'];
    $r_berat       = $minmax['min_berat'] / $berat;

    // Hitung skor
    $skor = (
        ($bobot['harga']     * $r_harga) +
        ($bobot['ram']       * $r_ram) +
        ($bobot['prosesor']  * $r_prosesor) +   // ✔ CPU → PROSESOR
        ($bobot['gpu']       * $r_gpu) +
        ($bobot['ssd']       * $r_ssd) +
        ($bobot['berat']     * $r_berat)
    );

    $hasil[] = [
        "nama_laptop" => $laptop['nama_laptop'],
        "skor" => round($skor, 4)
    ];
}

// === 8. Urutkan ===
usort($hasil, function($a, $b) {
    return $b['skor'] <=> $a['skor'];
});

// === 9. Output JSON ===
echo json_encode([
    "message" => "Perhitungan SAW berhasil.",
    "hasil" => $hasil
], JSON_PRETTY_PRINT);

$conn->close();
?>
