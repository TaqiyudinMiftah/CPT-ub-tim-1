import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

# --- KONFIGURASI PROMPT UNTUK AI ---

# Prompt Gabungan 1-Langkah
PROMPT_GABUNGAN_SINGLE_STEP = """
Anda adalah asisten pembersih data dan copy editor yang sangat teliti.
Tugas Anda adalah melakukan DUA hal secara bersamaan pada teks berikut:
1.  Menghapus SEMUA noise struktural (header, sitasi, nomor halaman).
2.  Memperbaiki SEMUA typo format (kata terpisah atau kata menempel).

ATURAN KETAT (WAJIB DIIKUTI):

== Aturan Penghapusan Noise ==
1.  HAPUS SEMUA: Header bagian (contoh: "3. HASIL DAN PEMBAHASAN", "3.1 Perlindungan...").
2.  HAPUS SEMUA: Nomor halaman yang berdiri sendiri (contoh: "6", "9").
3.  HAPUS SEMUA: Blok sitasi/footnote yang tertanam di tengah teks (contoh: "4 Wahfidz Addiyansyah..." atau "5 Ari Wibowo...").

== Aturan Perbaikan Typo ==
4.  PERBAIKI: Kata yang terpisah (contoh: "Huku m" -> "hukum", "per judian" -> "perjudian", "menda patkan" -> "mendapatkan").
5.  PERBAIKI: Kata yang menempel (contoh: "marakdi" -> "marak di", "anakdi" -> "anak di", "Undangundang" -> "Undang-Undang", "hakhak" -> "hak-hak").

== Aturan Global ==
6.  JANGAN DIUBAH: JANGAN meringkas, menambah, atau mengubah kalimat.
7.  JANGAN DIHAPUS: JANGAN HAPUS angka yang merupakan bagian dari kalimat (contoh: "Tahun 2002", "Pasal 27"). Angka yang dihapus HANYA nomor halaman yang berdiri sendiri (Aturan #2).

Output Anda harus HANYA berisi teks paragraf yang sudah bersih dari noise DAN sudah diperbaiki typonya. Jangan berikan komentar apa pun.
"""

# --- FUNGSI UTAMA AI CLEANER ---
def call_ai_cleaner(text_content: str, system_prompt: str, model_name: str) -> str:
    """Fungsi generik untuk memanggil AI dengan prompt dan model tertentu."""
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(system_prompt + "\n\nTeks untuk diproses:\n\n" + text_content)
        return response.text.strip()
    except Exception as e:
        print(f"     !!! Error saat memanggil AI: {e}")
        # Jika AI gagal, kembalikan teks asli agar pipeline tidak rusak
        return text_content

# --- SCRIPT UTAMA UNTUK MENJALANKAN ---
if __name__ == "__main__":
    # 1. Muat API Key dari file .env
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    
    if not api_key:
        print("Error: GEMINI_API_KEY tidak ditemukan.")
        print("Pastikan Anda sudah membuat file .env dan mengisinya.")
        exit()
    else:
        genai.configure(api_key=api_key)

    # 2. Tentukan file dan Model
    # GANTI PATH INI sesuai kebutuhan Anda
    input_file = r"F:\aitf\Tim-1\ub-tim-1\Cleaning Data\PRD-Sumber1-JudiOnline_CLEANED (2).txt"
    output_file = "CPT_Ready_Data_AI_v1_SINGLE_PROMPT.txt" 
    
    MODEL_TO_USE = 'gemini-2.5-flash-preview-09-2025' 

    try:
        # 3. Baca file kotor
        print(f"Membaca file: {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_text = f.read()

        # 4. JALANKAN PROSES AI 1-LANGKAH
        print("Memulai proses pembersihan AI 1-Langkah (Gabungan)...")
        
        # Panggil AI HANYA SATU KALI
        final_cleaned_text = call_ai_cleaner(raw_text, PROMPT_GABUNGAN_SINGLE_STEP, MODEL_TO_USE)
        
        # Langkah 3: Pembersihan whitespace terakhir (aman)
        final_cleaned_text = re.sub(r'\n{3,}', '\n\n', final_cleaned_text) # Hapus baris kosong berlebih

        # 5. Tulis file bersih
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_cleaned_text)
            
        print(f"\n✅ Pembersihan selesai! Hasil disimpan di: {output_file}")
        print("Silakan bandingkan file output ini dengan file output dari metode 2-langkah sebelumnya.")

    except FileNotFoundError:
        print(f"Error: File tidak ditemukan di '{input_file}'")
        print("Pastikan path file input sudah benar.")
    except Exception as e:
        print(f"Terjadi error: {e}")