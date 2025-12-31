const form = document.getElementById("form-kriteria");
const hasilDiv = document.getElementById("hasil-ranking");
const loadingScreen = document.getElementById("loading-screen");

// Saat form disubmit
form.addEventListener("submit", async (e) => {
  e.preventDefault();

  // Ambil nilai input dari user
  const w_harga = parseFloat(document.getElementById("harga").value);
  const w_ram = parseFloat(document.getElementById("ram").value);
  const w_ssd = parseFloat(document.getElementById("ssd").value);
  const w_prosesor = parseFloat(document.getElementById("prosesor").value) || 1;
  const w_gpu = parseFloat(document.getElementById("gpu").value) || 1;
  const w_berat = parseFloat(document.getElementById("berat").value);

  if (!w_harga || !w_ram || !w_ssd || !w_berat) {
    alert("⚠️ Tolong isi semua kriteria dengan benar!");
    return;
  }

  // Tampilkan animasi loading
  loadingScreen.style.display = "flex";
  hasilDiv.innerHTML = "";

  try {
    const response = await fetch("http://127.0.0.1:5000/api/hitung", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        w_harga,
        w_ram,
        w_prosesor,
        w_gpu,
        w_ssd,
        w_berat
      }),
    });

    const data = await response.json();
    loadingScreen.style.display = "none";

    if (response.ok) {
      let html = `
        <div class="result-card">
          <h2>📊 Hasil Ranking Laptop</h2>
          <p>Berikut urutan rekomendasi terbaik berdasarkan metode SAW:</p>
          <ol class="ranking-list">
      `;

      data.hasil.forEach((item, index) => {
        html += `
          <li class="rank-item ${index === 0 ? "top" : ""}">
            <span>${index + 1}. <b>${item.nama_laptop}</b></span>
            <span class="score">Skor: ${item.skor}</span>
          </li>`;
      });

      html += "</ol></div>";
      hasilDiv.innerHTML = html;
    } else {
      hasilDiv.innerHTML = `<div class="error-box">❌ ${data.message}</div>`;
    }

  } catch (err) {
    loadingScreen.style.display = "none";
    hasilDiv.innerHTML = `
      <div class="error-box">
        ⚠️ Gagal menghubungi server Flask.<br>
        Pesan: ${err.message}
      </div>
    `;
  }
});
