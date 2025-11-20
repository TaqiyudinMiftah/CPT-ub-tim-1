# **Proyek Pembersihan Data Teks Hibrida (Regex \+ AI)**

Repositori ini berisi kode untuk membersihkan data teks mentah (khususnya jurnal ilmiah dalam Bahasa Indonesia) dari *noise*, *typo*, dan kesalahan format.

Tujuannya adalah untuk menyiapkan data bersih berkualitas tinggi yang siap digunakan untuk *Continued Pre-training* (CPT) model bahasa. Proses pembersihan ini menggunakan **pipeline hibrida**:

1. **Pembersihan Cepat (Regex):** Menghapus 90% "sampah" umum seperti nomor halaman, *header/footer*, sitasi, dan *typo* format sederhana.  
2. **Polesan Kontekstual (AI):** Menggunakan Google Gemini (gemini-1.5-flash) untuk memperbaiki *typo* kontekstual yang sulit (misal: Huku m \-\> hukum atau marakdi \-\> marak di) yang tidak bisa ditangkap oleh Regex.

## **Struktur Proyek**

.  
├── Cleaning Data/   \# Berisi skrip pembersihan hibrida (advanced\_cleaner.py)  
├── Experiment Model/  \# (WIP) Skrip/Notebook untuk melatih/eksperimen model CPT  
├── Load data/       \# (DIABAIKAN) Tempat untuk meletakkan data mentah (.txt)  
├── Research/        \# (WIP) Berisi paper atau riset pendukung  
├── .env             \# (LOKAL) File untuk menyimpan API key (tidak di-push)  
├── .gitignore       \# Mengabaikan file/folder sensitif  
├── README.md        \# Dokumentasi ini  
└── requirements.txt \# Daftar dependensi Python

## **1\. Instalasi**

1. **Clone repositori ini:**  
   git clone \[https://github.com/USERNAME/NAMA-REPO.git\](https://github.com/USERNAME/NAMA-REPO.git)  
   cd NAMA-REPO

2. **(Disarankan) Buat dan aktifkan *virtual environment*:**  
   python \-m venv venv  
   source venv/bin/activate  \# (atau \`venv\\Scripts\\activate\` di Windows)

3. **Instal dependensi yang diperlukan:**  
   pip install \-r requirements.txt

## **2\. Konfigurasi (Paling Penting)**

Pipeline pembersihan ini menggunakan Google Gemini API. Anda **wajib** memiliki API Key.

1. Dapatkan API key gratis Anda dari [**Google AI Studio**](https://aistudio.google.com/app/apikey).  
2. Buat file bernama .env di dalam folder *root* proyek ini.  
3. Tambahkan API key Anda ke dalam file .env tersebut. Isi filenya harus seperti ini:  
   GEMINI\_API\_KEY=MASUKKAN\_API\_KEY\_ANDA\_DISINI

4. File .env sudah ada di dalam .gitignore, sehingga aman dan tidak akan ter-push ke GitHub.

## **3\. Cara Penggunaan**

1. Letakkan file data mentah Anda (misal: jurnal\_kotor\_01.txt) ke dalam folder Load data/.  
2. Buka skrip Cleaning Data/advanced\_cleaner.py.  
3. Ubah path file di bagian if \_\_name\_\_ \== "\_\_main\_\_": untuk menunjuk ke file Anda:  
   \# Tentukan file  
   input\_file \= "Load data/jurnal\_kotor\_01.txt"  
   output\_file \= "Cleaning Data/hasil\_bersih\_01.txt"

4. Jalankan skrip pembersih dari *root* folder:  
   python "Cleaning Data/advanced\_cleaner.py"

5. Proses akan berjalan (termasuk memanggil AI), dan hasil pembersihan akan disimpan di lokasi output\_file yang Anda tentukan.