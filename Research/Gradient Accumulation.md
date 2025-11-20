# **Dokumentasi: Gradient Accumulation**

## **1\. Definisi**

**Gradient Accumulation** adalah sebuah teknik untuk mensimulasikan *batch size* yang lebih besar daripada yang diizinkan oleh memori GPU (VRAM). Teknik ini bekerja dengan cara menjalankan beberapa *forward/backward pass* pada *batch-batch* data yang lebih kecil (*mini-batch*), mengakumulasi (menjumlahkan) gradien dari setiap *pass* tersebut, dan baru melakukan pembaruan bobot model (*optimizer step*) setelah sejumlah langkah yang ditentukan.

## **2\. Tujuan Utama**

* **Mengatasi Keterbatasan VRAM:** Memungkinkan pelatihan model besar atau penggunaan *batch size* besar pada GPU dengan VRAM terbatas yang normalnya akan menyebabkan error *Out-of-Memory* (OOM).  
* **Menstabilkan Pelatihan:** *Batch size* yang lebih besar cenderung menghasilkan gradien yang lebih stabil dan representatif dari keseluruhan data, yang dapat mengarah pada konvergensi model yang lebih baik dan lebih mulus.

## **3\. Mekanisme Kerja**

Proses ini dapat dianalogikan seperti menghitung rata-rata nilai dari 16 siswa (batch size efektif) ketika Anda hanya bisa memeriksa 2 kertas ujian (mini-batch size) dalam satu waktu.

Alih-alih langsung menghitung rata-rata per 2 siswa, Anda:

1. **Hitung Gradien Parsial:** Proses sebuah *mini-batch* dan hitung gradiennya.  
2. **Simpan & Akumulasi:** Simpan gradien tersebut. Untuk *mini-batch* berikutnya, hitung gradien baru dan **tambahkan** ke total gradien yang sudah tersimpan.  
3. **Ulangi:** Lakukan ini sebanyak N kali (gradient\_accumulation\_steps).  
4. **Update Bobot:** Setelah N langkah, gunakan total gradien yang terakumulasi untuk memperbarui bobot model.  
5. **Reset:** Kosongkan akumulator gradien dan ulangi prosesnya.

## **4\. Implementasi dalam transformers.TrainingArguments**

Teknik ini dikontrol oleh dua parameter utama:

* per\_device\_train\_batch\_size: Ukuran *mini-batch* yang benar-benar diproses oleh GPU dalam satu *pass*.  
* gradient\_accumulation\_steps: Jumlah *pass* yang gradiennya akan diakumulasi sebelum pembaruan bobot dilakukan.

Batch Size Efektif yang didapatkan adalah:

$$\\text{Batch Size Efektif} \= \\text{per\\\_device\\\_train\\\_batch\\\_size} \\times \\text{gradient\\\_accumulation\\\_steps}$$  
**Contoh dari Kode:**

training\_args \= TrainingArguments(  
    ...  
    per\_device\_train\_batch\_size=2,      \# Hanya memuat 2 sampel ke VRAM  
    gradient\_accumulation\_steps=2,      \# Akumulasi gradien selama 2 langkah  
    ...  
)

Dengan konfigurasi di atas, **Batch Size Efektif** adalah 2 \* 2 \= 4\. Pembaruan bobot model (optimizer.step()) akan dijalankan setiap 2 langkah pelatihan, menggunakan gradien yang setara dengan memproses 4 data sekaligus.

## **5\. Kelebihan dan Kekurangan**

| Kelebihan 👍 | Kekurangan 👎 |
| :---- | :---- |
| **Hemat VRAM:** Secara signifikan mengurangi jejak memori GPU. | **Pelatihan Lebih Lambat:** Membutuhkan waktu lebih lama karena ada beberapa *forward/backward pass* untuk satu kali *update* bobot. |
| **Stabilitas Pelatihan:** Memungkinkan penggunaan *batch size* efektif yang besar, yang seringkali mengarah pada pelatihan yang lebih stabil. | **Tidak Identik 100% pada Layer Tertentu:** Untuk beberapa arsitektur yang menggunakan *Batch Normalization*, hasilnya mungkin sedikit berbeda (namun untuk model Transformer, ini umumnya bukan masalah besar). |
| **Fleksibel:** Mudah diimplementasikan hanya dengan mengubah parameter. | \- |

Secara ringkas, *gradient accumulation* adalah pertukaran (trade-off) antara **memori** dengan **waktu komputasi** untuk mencapai hasil pelatihan yang lebih stabil.