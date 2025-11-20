import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

# --- KONFIGURASI PROMPT UNTUK AI ---

# 1. Prompt untuk LANGKAH 1: HANYA HAPUS NOISE
PROMPT_STEP_1_NOISE_REMOVAL = """
Anda adalah asisten pembersih data struktural. Tugas Anda HANYA menghapus teks yang bukan bagian dari paragraf artikel utama.

ATURAN KETAT:
1.  HAPUS SEMUA: Header bagian (contoh: "3. HASIL DAN PEMBAHASAN", "3.1 Perlindungan...").
2.  HAPUS SEMUA: Nomor halaman yang berdiri sendiri (contoh: "6", "9").
3.  HAPUS SEMUA: Blok sitasi/footnote yang tertanam di tengah teks (contoh: "4 Wahfidz Addiyansyah..." atau "5 Ari Wibowo...").
4.  JANGAN DIUBAH: JANGAN PERBAIKI typo, ejaan, atau tata bahasa apa pun.
5.  JANGAN DIHAPUS: JANGAN HAPUS angka yang merupakan bagian dari kalimat (contoh: "Tahun 2002", "Pasal 27", "UU Nomor 23").

Output Anda harus HANYA berisi teks paragraf yang sudah bersih dari noise. Jangan berikan komentar apa pun.
"""

# 2. Prompt untuk LANGKAH 2: HANYA PERBAIKI TYPO
PROMPT_STEP_2_TYPO_FIXING = """
Anda adalah seorang copy editor yang sangat teliti. Tugas Anda HANYA memperbaiki typo format dan ejaan pada teks berikut.

ATURAN KETAT:
1.  PERBAIKI: Kata yang terpisah (contoh: "Huku m" -> "hukum", "per judian" -> "perjudian", "menda patkan" -> "mendapatkan").
2.  PERBAIKI: Kata yang menempel (contoh: "marakdi" -> "marak di", "anakdi" -> "anak di", "Undangundang" -> "Undang-Undang", "hakhak" -> "hak-hak").
3.  JANGAN DIUBAH: JANGAN meringkas, menambah, atau mengubah kalimat.
4.  JANGAN DIHAPUS: JANGAN HAPUS angka apa pun yang ada di dalam teks (contoh: "Tahun 2002", "Pasal 27").

Output Anda harus HANYA berisi teks yang sudah diperbaiki typonya. Jangan berikan komentar apa pun.
"""

# --- FUNGSI UTAMA AI CLEANER ---
def call_ai_cleaner(text_content: str, system_prompt: str, model_name: str) -> str:
    """Fungsi generik untuk memanggil AI dengan prompt dan model tertentu."""
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(system_prompt + "\n\nTeks untuk diproses:\n\n" + text_content)
        return response.text.strip()
    except Exception as e:
        print(f"    !!! Error saat memanggil AI: {e}")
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
    output_file = "CPT_Ready_Data_AI_v2_Final.txt"
    
    # Model yang kita temukan dari check_models.py
    MODEL_TO_USE = 'gemini-2.5-flash-preview-09-2025' 

    try:
        # 3. Baca file kotor
        print(f"Membaca file: {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_text = f.read()

        # 4. JALANKAN PROSES AI 2-LANGKAH
        print("Memulai proses pembersihan AI 2-Langkah...")
        
        # Langkah 1: Panggil AI untuk HAPUS NOISE
        print("   > Langkah 1/2: Menghapus noise (header, sitasi, nomor halaman)...")
        text_no_noise = call_ai_cleaner(raw_text, PROMPT_STEP_1_NOISE_REMOVAL, MODEL_TO_USE)
        
        # Langkah 2: Panggil AI untuk PERBAIKI TYPO
        print("   > Langkah 2/2: Memperbaiki typo kontekstual (Huku m, marakdi)...")
        final_cleaned_text = call_ai_cleaner(text_no_noise, PROMPT_STEP_2_TYPO_FIXING, MODEL_TO_USE)
        
        # Langkah 3: Pembersihan whitespace terakhir (aman)
        final_cleaned_text = re.sub(r'\n{3,}', '\n\n', final_cleaned_text) # Hapus baris kosong berlebih

        # 5. Tulis file bersih
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_cleaned_text)
            
        print(f"\n✅ Pembersihan selesai! Hasil disimpan di: {output_file}")
        print("Harap periksa file output untuk memastikan angka-angka penting (Tahun, Pasal) sudah benar.")

    except FileNotFoundError:
        print(f"Error: File tidak ditemukan di '{input_file}'")
        print("Pastikan path file input sudah benar.")
    except Exception as e:
        print(f"Terjadi error: {e}")