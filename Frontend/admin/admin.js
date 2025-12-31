async function login() {
    // 1. Ambil input dari user
    const usernameInput = document.getElementById("username").value;
    const passwordInput = document.getElementById("password").value;

    // Validasi sederhana sebelum kirim ke server
    if (!usernameInput || !passwordInput) {
        alert("Silakan isi username dan password terlebih dahulu!");
        return;
    }

    try {
        // 2. Kirim data ke API Flask
        // Sesuaikan URL jika port Flask kamu berbeda (default: 5000)
        const response = await fetch('http://localhost:5000/api/admin/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                username: usernameInput,
                password: passwordInput
            })
        });

        const data = await response.json();

        // 3. Cek respon dari server
        if (response.ok) {
            // Login Berhasil
            alert("Login Berhasil! Selamat datang, " + data.admin.nama_lengkap);
            
            // Simpan data admin di browser (agar dashboard tahu siapa yang login)
            localStorage.setItem("isAdminLoggedIn", "true");
            localStorage.setItem("adminData", JSON.stringify(data.admin));

            // Pindah ke halaman dashboard
            window.location.href = "dashboard.html";
        } else {
            // Login Gagal (Username/Password salah)
            alert("❌ Gagal: " + data.message);
        }

    } catch (error) {
        // Jika Server Flask mati atau tidak terjangkau
        console.error("Error Koneksi:", error);
        alert("❌ Tidak dapat terhubung ke server. Pastikan API Flask sudah dijalankan!");
    }
}

// Fitur tambahan: Bisa tekan 'Enter' untuk login
document.addEventListener('keypress', function (e) {
    if (e.key === 'Enter') {
        login();
    }
});