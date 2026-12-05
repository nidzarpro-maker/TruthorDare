# 🌙 Truth or Dare Bulan

Game Truth or Dare untuk ramai-ramai, dibuat dengan **Streamlit** dan bertema bulan.
Data permainan disimpan di `st.session_state`. Gunakan fitur ekspor/impor JSON untuk
menyimpan sesi di perangkat dan memulihkannya nanti; tidak ada database atau penyimpanan otomatis.

## ✨ Fitur

- Tambah dan hapus pemain (2 sampai 12 orang), giliran berputar otomatis
- Empat level yang fasenya terlihat di bulan: 🌕 Santai, 🌓 Seru, 🌑 Nekat, 🌗 Campur
- Tombol **Truth** (🌝), **Dare** (🌚), atau **Acak** (✨)
- Soal tidak berulang sampai semua soal di jenis dan level itu habis terpakai
- Tombol **Selesai**, **Ganti soal**, dan **Lewati**
- Efek suara bulan saat memilih soal, dengan kontrol untuk mematikannya
- Riwayat ronde dan tombol ulangi dari awal
- Tambah dan hapus soal sendiri; soal duplikat ditolak
- Simpan dan pulihkan pemain, giliran, soal, riwayat, dan pengaturan melalui JSON

## 📁 Struktur

```
truth-or-dare-bulan/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── config.toml
```

## 🚀 Menjalankan Lokal

```bash
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Jika `streamlit` tidak dikenali di Windows, pakai `python -m streamlit run app.py`.

## ☁️ Deploy

1. Buat repo baru di GitHub, lalu push semua file (pastikan folder `.streamlit` ikut).
2. Buka [share.streamlit.io](https://share.streamlit.io) → **Create app**.
3. Pilih repo, branch `main`, main file `app.py`, lalu **Deploy**.
4. Atur akses di **Settings → Sharing** supaya temanmu bisa membuka link-nya.

## 📝 Catatan

- Semua pemain boleh memakai **Lewati** kapan saja tanpa alasan. Jangan merekam, mengunggah, mengirim pesan, atau membagikan hal pribadi tanpa persetujuan.
- Soal buatan sendiri sebaiknya tetap aman dan nyaman untuk semua pemain.
- Berkas sesi JSON disimpan sendiri oleh pengguna dan dibatasi maksimal 1 MB.
- Fitur ini butuh Streamlit **≥ 1.39** (dukungan `key` pada container).
