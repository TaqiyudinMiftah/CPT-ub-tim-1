import google.generativeai as genai
import os
import re
from dotenv import load_dotenv

# --- FUNGSI LAMA KITA (REGEX V2) ---
# Kita tetap gunakan ini untuk pembersihan awal yang cepat
def clean_text_with_regex_v2(text_content: str) -> str:
    """Membersihkan teks dengan regex (V2) untuk sampah umum."""
    print("   > Menjalankan pembersihan Regex V2 (langkah 1/2)...")
    
    # Salin-tempel semua logika dari skrip V2 di sini...
    cleaned_text = text_content
    cleaned_text = re.sub(r'^\s*\d+(\.\d+)*\s+.*$', '', cleaned_text, flags=re.MULTILINE)
    cleaned_text = re.sub(r'^\s*\d+\s+\d+\..*$', '', cleaned_text, flags=re.MULTILINE)
    cleaned_text = re.sub(r'^\s*\d+\s*$', '', cleaned_text, flags=re.MULTILINE)
    cleaned_text = re.sub(r'^\s*\d+.*(Jurnal|dissertation|Universitas|no\.|Ibid\.).*?(\n|$)', '', cleaned_text, flags=re.IGNORECASE | re.MULTILINE)
    cleaned_text = re.sub(r'(\w)(\d+)([.,]?\s)', r'\1\3', cleaned_text)
    cleaned_text = re.sub(r'([a-zA-Z]{2,}) ([a-zA-Z]{1,3})(\b)', r'\1\2\3', cleaned_text)
    suffixes = ['di', 'ke', 'm', 'nya', 'pun']
    for s in suffixes:
        pattern = r'(\w+)(' + s + r')(\b)'
        replacement = r'\1 \2\3'
        cleaned_text = re.sub(pattern, replacement, cleaned_text, flags=re.IGNORECASE)
    cleaned_text = re.sub(r'(\b)(Undang|hak)\2(\b)', r'\1\2 \2\3', cleaned_text, flags=re.IGNORECASE)
    cleaned_text = re.sub(r'(\w+) -(\n)(\w+)', r'\1\3', cleaned_text)
    cleaned_text = re.sub(r' +', ' ', cleaned_text)
    cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text)
    
    # Hapus juga metadata awal
    cleaned_text = re.sub(r'^.*?Keywords :[^\n]+\n', '', cleaned_text, flags=re.DOTALL | re.IGNORECASE)
    cleaned_text = re.sub(r'\\', '', cleaned_text)
    
    return cleaned_text.strip()

# --- FUNGSI BARU KITA (AI CLEANER) ---
def clean_text_with_ai(text_content: str) -> str:
    """Membersihkan sisa typo kontekstual menggunakan Gemini AI."""
    print("   > Memanggil AI (Gemini) untuk pembersihan akhir (langkah 2/2)...")
    
    # Konfigurasi model
    # 'gemini-1.5-flash' cepat dan murah, cocok untuk tugas ini.
    model = genai.GenerativeModel('gemini-2.5-flash-preview-09-2025')
    
    # Prompt adalah KUNCI. Kita beritahu AI tugas spesifiknya.
    system_prompt = (
        "Anda adalah editor teks yang sangat teliti. Tugas Anda adalah memperbaiki "
        "typo dan kesalahan format pada teks berikut. Teks ini sudah 90% bersih, "
        "fokus Anda adalah memperbaiki sisa kesalahan kontekstual."
        "\n\nATURAN KETAT:"
        "\n1. PERBAIKI TYPO: Perbaiki kesalahan ejaan seperti 'Huku m' menjadi 'hukum' "
        "   atau 'marakdi' menjadi 'marak di'. Perbaiki kata berulang "
        "   seperti 'hakhak' menjadi 'hak-hak' atau 'Undangundang' menjadi 'Undang-Undang'."
        "\n2. JANGAN MENGUBAH MAKNA: Dilarang keras meringkas, menambah, atau "
        "   mengubah kata-kata yang sudah benar."
        "\n3. OUTPUT: Hanya kembalikan teks yang sudah bersih. Jangan berikan "
        "   komentar, pengantar, atau penutup."
        "\n\nTeks untuk dibersihkan:\n\n"
    )
    
    try:
        response = model.generate_content(system_prompt + text_content)
        return response.text.strip()
    except Exception as e:
        print(f"   !!! Error saat memanggil AI: {e}")
        return text_content # Kembalikan teks asli jika AI gagal

# --- SCRIPT UTAMA UNTUK MENJALANKAN ---
if __name__ == "__main__":
    # 1. Muat API Key dari file .env
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY tidak ditemukan.")
        print("Pastikan Anda sudah membuat file .env dan mengisinya.")
    else:
        genai.configure(api_key=api_key)

    # 2. Tentukan file
    input_file = r"F:\aitf\Tim-1\ub-tim-1\Cleaning Data\PRD-Sumber1-JudiOnline_CLEANED (2).txt"
    output_file = "CPT_Ready_Data_AI_v2_Final.txt"

    try:
        # 3. Baca file kotor
        print(f"Membaca file: {input_file}...")
        with open(input_file, 'r', encoding='utf-8') as f:
            raw_text = f.read()

        # 4. JALANKAN PROSES HIBRIDA
        print("Memulai proses pembersihan hibrida...")
        # Langkah 1: Bersihkan dengan Regex
        regex_cleaned_text = clean_text_with_regex_v2(raw_text)
        
        # Langkah 2: Poles dengan AI
        final_cleaned_text = clean_text_with_ai(regex_cleaned_text)

        # 5. Tulis file bersih
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_cleaned_text)
            
        print(f"✅ Pembersihan selesai! Hasil disimpan di: {output_file}")

    except FileNotFoundError:
        print(f"Error: File tidak ditemukan di '{input_file}'")
    except Exception as e:
        print(f"Terjadi error: {e}")