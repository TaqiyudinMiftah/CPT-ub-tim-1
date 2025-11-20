# **Fine-Tuning Model Bahasa Qwen pada Domain Kompetensi Okupansi**

## **Ringkasan Proyek**

Proyek ini bertujuan untuk melakukan *Continued Pre-Training* (CPT) pada model bahasa Qwen (versi 0.6B) menggunakan dataset khusus yang berisi Peta Okupansi Nasional untuk 255 peran pekerjaan yang berbeda. Tujuannya adalah untuk mengadaptasi model dasar agar memiliki pemahaman mendalam tentang struktur, terminologi, dan relasi antar kompetensi kerja di Indonesia, sehingga mampu menghasilkan teks yang relevan dengan domain spesifik ini.

Proses ini melibatkan persiapan data dari ratusan file CSV, analisis token untuk optimasi, dan *fine-tuning* model menggunakan *script* berbasis Pytorch dan Hugging Face Transformers.

## **⚙️ Alur Kerja Proyek**

Alur kerja proyek ini dibagi menjadi tiga tahap utama:

1. **Persiapan Data**: Mengonversi 255 file CSV yang berisi data okupansi menjadi satu file teks (.txt) terstruktur yang siap untuk training. Setiap baris diberi tag konteks berupa peran (\[Role: ...\]) untuk memungkinkan model belajar asosiasi.  
2. **Analisis & Optimasi**: Menganalisis distribusi panjang token dari dataset yang telah diproses untuk menentukan max\_length yang efisien, menyeimbangkan antara kecepatan training dan kehilangan informasi.  
3. **Pelatihan Model**: Menjalankan proses CPT menggunakan notebook Jupyter yang telah dikonfigurasi, melatih model pada data spesifik domain, dan memvalidasi performanya menggunakan metrik *validation loss*.

## **📁 Dataset**

* **Sumber Data**: 255 file .csv, masing-masing merepresentasikan Peta Okupansi untuk satu peran pekerjaan (contoh: AI\_ENGINEER\_Level\_9.csv).  
* **Data Olahan**: Satu file teks bernama cpt\_data\_all\_roles.txt.

#### **Struktur Data Olahan**

Untuk mengajarkan model asosiasi antara peran dan kompetensinya, setiap baris dalam file cpt\_data\_all\_roles.txt diformat dengan struktur berikut:

\[Role: NAMA\_ROLE LEVEL\_X\] Teks: Teks Gabungan Kompetensi...

**Contoh:**

\[Role: AI ENGINEER LEVEL 9\] Teks: Membuat Laporan Akhir Proyek Data Science. 1\. Merencanakan penyusunan laporan akhir proyek data science. 1.1 Sistematika penyusunan laporan akhir proyek data science disiapkan sesuai dengan standar yang berlaku. Ketepatan dalam menyusun laporan akhir proyek data science berdasarkan hasil rangkuman

Teks kompetensi adalah gabungan dari kolom JUDUL UK, JUDUL EK, JUDUL KUK, dan Aspek Kritis dari file CSV sumber.

## **🛠️ Pipeline & Skrip**

### **1\. Pipeline Persiapan Data (data\_preparation\_pipeline.py)**

Skrip ini mengotomatiskan proses penggabungan 255 file CSV.

* **Input**: Sebuah folder berisi 255 file .csv.  
* **Proses**:  
  1. Mencari semua file .csv di dalam folder input.  
  2. Mengekstrak nama peran (Role) dari setiap nama file.  
  3. Membaca setiap file CSV, menggabungkan kolom-kolom yang relevan.  
  4. Menambahkan prefiks \[Role: ...\] Teks: ... di setiap baris.  
  5. Menulis hasilnya ke satu file output cpt\_data\_all\_roles.txt.  
* **Output**: cpt\_data\_all\_roles.txt

### **2\. Analisis Panjang Token (analyze\_length.py)**

Sebelum training, penting untuk mengetahui max\_length yang optimal. Skrip ini membantu menentukan nilai tersebut.

* **Input**: cpt\_data\_all\_roles.txt.  
* **Proses**:  
  1. Memuat tokenizer dari model Qwen lokal.  
  2. Membaca setiap baris dari file input.  
  3. Menghitung jumlah token *asli* (tanpa *padding* atau pemotongan) untuk setiap baris.  
  4. Menampilkan statistik distribusi panjang token (rata-rata, maksimum, dan persentil).  
* **Output**: Rekomendasi nilai max\_length untuk efisiensi training. Berdasarkan analisis, nilai **256** direkomendasikan untuk dataset ini.

## **🚀 Pelatihan Model**

Proses CPT dilakukan menggunakan notebook qwen-qwen3-8b.ipynb.

* **Model Dasar**: Qwen 0.6B (dimuat dari direktori lokal F:\\aitf\\qwen-0.6B-model).  
* **Framework**: Pytorch, Hugging Face transformers, accelerate, dan peft.  
* **Notebook Pelatihan**: \[qwen-qwen3-8b.ipynb\]\[Link ke Notebook Anda\]

#### **Konfigurasi Penting**

Untuk mengatasi keterbatasan VRAM (seperti CUDA OutOfMemoryError pada GPU tunggal), konfigurasi berikut diterapkan dalam TrainingArguments:

* **max\_length**: 256 (berdasarkan hasil analyze\_length.py untuk efisiensi maksimal).  
* **Kuantisasi**: Model dimuat menggunakan kuantisasi 4-bit (NF4) melalui BitsAndBytesConfig untuk mengurangi jejak memori.  
* **per\_device\_train\_batch\_size**: 1 (pengaturan paling aman untuk VRAM terbatas).  
* **gradient\_accumulation\_steps**: 4 (untuk mensimulasikan *batch size* yang lebih besar dan menjaga stabilitas training).

## **▶️ Cara Menjalankan**

1. **Setup Lingkungan**:  
   * Pastikan Python dan pip terinstal.  
   * Instal semua *library* yang dibutuhkan:  
     pip install transformers datasets bitsandbytes accelerate peft sentencepiece torch numpy

2. **Persiapan Data**:  
   * Letakkan semua 255 file .csv Peta Okupansi di dalam satu folder.  
   * Jalankan skrip data\_preparation\_pipeline.py, pastikan csv\_folder\_path sudah diatur dengan benar.  
   * (Opsional) Jalankan analyze\_length.py pada file cpt\_data\_all\_roles.txt untuk memverifikasi distribusi token.  
3. **Setup Model**:  
   * Unduh atau pastikan model Qwen 0.6B tersedia di direktori lokal Anda (misal: F:\\aitf\\qwen-0.6B-model).  
4. **Jalankan Training**:  
   * Buka notebook qwen-qwen3-8b.ipynb.  
   * Pastikan path ke model dan file data (cpt\_data\_all\_roles.txt) sudah benar.  
   * Pastikan max\_length di fungsi tokenize\_fn diatur ke 256\.  
   * Pastikan TrainingArguments sudah dikonfigurasi untuk VRAM terbatas (batch\_size=1, grad\_accum=4).  
   * Jalankan semua sel di notebook.

## **📊 Evaluasi**

Performa model dievaluasi dengan dua cara:

1. **Metrik Teknis**: eval\_loss (Validation Loss) dihitung secara berkala selama training. Penurunan nilai eval\_loss secara konsisten menandakan bahwa model berhasil mempelajari pola dari data.  
2. **Uji Kualitatif**: Setelah training selesai, model diuji dengan *prompt* yang meniru format data untuk memeriksa kemampuannya dalam:  
   * **Melengkapi (Completion)**: Melanjutkan teks kompetensi yang belum selesai.  
   * **Menghasilkan (Generation)**: Membuat deskripsi kompetensi baru hanya dari tag \[Role: ...\].