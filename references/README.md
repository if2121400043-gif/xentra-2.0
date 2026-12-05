# Referensi Gaya Video

Folder ini menyimpan **style card** hasil analisis video referensi. Video aslinya
tidak disimpan di repo: yang dipakai hanya atribut gaya (palet, tipografi,
pacing, tone narasi, audio), bukan footage atau musiknya.

## Referensi aktif

| File | Sumber | Gaya |
|---|---|---|
| `howcome-undersea-cable.style.json` | [How Come? — Foto yang Kamu Kirim Itu Lewat Dasar Laut](https://youtube.com/shorts/Tnm_-udDDhA) | 3D low-poly cinematic diorama, narasi orang kedua, kinetic text putih |

## Cara menambah referensi baru

1. Simpan video di luar repo, misalnya
   `%TEMP%\xentra-ref\reference.mp4`.
2. Ekstrak metadatanya:

   ```powershell
   ffprobe -v error -show_entries `
     format=duration:stream=width,height,r_frame_rate `
     -of json reference.mp4
   ```

3. Ambil 20-30 frame merata, lalu analisis:
   - palet warna dominan;
   - ukuran, posisi, dan warna subtitle;
   - jumlah shot dan durasi rata-rata;
   - jumlah kata per menit dan jeda panjang;
   - loudness audio (`loudnorm`).
4. Tulis style card baru mengikuti struktur
   `howcome-undersea-cable.style.json`.
5. Tambahkan barisnya ke tabel di atas.

## Batas yang perlu diingat

- **Video mentah tidak bisa langsung menjadi prompt.** Model teks hanya menerima
  JSON, jadi video harus diterjemahkan menjadi style card.
- **Style card hanya mengubah parameter**, bukan komponen Remotion. Efek 3D,
  kamera orbit, atau karakter baru tetap memerlukan komponen `.tsx` yang
  ditulis manusia.
- **Jangan menyalin aset.** Musik, footage, dan desain karakter tetap milik
  pembuat aslinya. Yang diambil hanya prinsip gaya.
- Spesifikasi Xentra tetap menang: **1080x1920, 60 FPS, 110-120 detik, 15-18
  scene, 280-310 kata, tanpa maskot**. Referensi 30 FPS/135 detik/berkarakter
  tidak boleh menimpa spesifikasi itu.

## Status integrasi

Style card ini belum dibaca otomatis oleh pipeline. Langkah berikutnya adalah
menambahkan `XENTRA_REFERENCE_STYLE` agar prompt Bima, Dimas, Nadia, Ayu, dan
Raka menerima ringkasan gaya yang dipilih.
