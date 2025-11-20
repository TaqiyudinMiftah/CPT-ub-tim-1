import google.generativeai as genai
from google.api_core import exceptions as google_exceptions
import os
import re
from dotenv import load_dotenv
import time
import logging
import concurrent.futures
from pathlib import Path
import threading

# --- KONFIGURASI PROMPT UNTUK AI ---
PROMPT_GABUNGAN_SINGLE_STEP = """
Anda adalah asisten pembersih data dan copy editor yang sangat teliti, Data ini digunakan untuk continued pre-training model LLM.
Tugas Anda adalah melakukan DUA hal secara bersamaan pada teks berikut:
1.  Menghapus SEMUA noise struktural (header, sitasi, nomor halaman).
2.  Memperbaiki SEMUA typo format (kata terpisah atau kata menempel).

ATURAN KETAT (WAJIB DIIKUTI):

== Aturan Penghapusan Noise ==
1.  HAPUS SEMUA: Header bagian (contoh: "3. HASIL DAN PEMBAHASAN", "3.1 Perlindungan...").
2.  HAPUS SEMUA: Nomor halaman yang berdiri sendiri (contoh: "6", "9").
3.  HAPUS SEMUA: Blok sitasi/footnote yang tertanam di tengah teks (contoh: "4 Wahfidz Addiyansyah..." atau "5 Ari Wibowo...").

== Aturan Perbaikan Typo ==
4.  PERBAIKI: Kata yang terpisah (contoh: "Huku m" -> "hukum", "per judian" -> "perjudian", "menda patkan" -> "mendapatkan").
5.  PERBAIKI: Kata yang menempel (contoh: "marakdi" -> "marak di", "anakdi" -> "anak di", "Undangundang" -> "Undang-Undang", "hakhak" -> "hak-hak").

== Aturan Global ==
6.  JANGAN DIUBAH: JANGAN meringkas, menambah, atau mengubah kalimat.
7.  JANGAN DIHAPUS: JANGAN HAPUS angka yang merupakan bagian dari kalimat (contoh: "Tahun 2002", "Pasal 27"). Angka yang dihapus HANYA nomor halaman yang berdiri sendiri (Aturan #2).

Output Anda harus HANYA berisi teks paragraf yang sudah bersih dari noise DAN sudah diperbaiki typonya. Jangan berikan komentar apa pun.
"""

# --- PENGATURAN PELACAK TOKEN ---
TOKEN_TRACKER_FILE = "total_token_usage.txt"
CLEANED_FILES_LOG = "cleaned_files.log" # Definisikan nama file log sukses
token_tracker_lock = threading.Lock()

def get_current_total_usage():
    """Membaca total penggunaan dari file (thread-safe untuk dibaca)."""
    try:
        with open(TOKEN_TRACKER_FILE, "r") as f:
            content = f.read()
            return int(content)
    except FileNotFoundError:
        return 0
    except ValueError:
        return 0

def update_total_usage(tokens_just_used):
    """Menambahkan penggunaan baru ke total dan menyimpannya (thread-safe)."""
    with token_tracker_lock:
        current_total = get_current_total_usage()
        new_total = current_total + tokens_just_used
        try:
            with open(TOKEN_TRACKER_FILE, "w") as f:
                f.write(str(new_total))
            return new_total
        except IOError as e:
            logging.error(f"TOKEN_TRACKER: Gagal menulis ke file: {e}")
            return current_total

# --- FUNGSI BARU UNTUK MEMBACA LOG FILE SUKSES ---
def load_cleaned_files_set() -> set:
    """Membaca CLEANED_FILES_LOG dan mengembalikan set berisi nama file."""
    cleaned_set = set()
    try:
        with open(CLEANED_FILES_LOG, "r", encoding="utf-8") as f:
            for line in f:
                cleaned_set.add(line.strip())
        return cleaned_set
    except FileNotFoundError:
        logging.info(f"File log '{CLEANED_FILES_LOG}' tidak ditemukan. Memulai dari awal.")
        return cleaned_set
    except Exception as e:
        logging.error(f"Error saat membaca {CLEANED_FILES_LOG}: {e}")
        return cleaned_set # Kembalikan set kosong jika ada error

# --- PENGATURAN LOGGING ---
def setup_logging():
    """Mengkonfigurasi dua logger: satu untuk proses, satu untuk daftar sukses."""
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)

    # === LOGGER 1: Untuk Proses di Konsol dan processing.log ===
    process_log_formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [%(threadName)s] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # UBAH mode="w" menjadi mode="a" (append)
    process_file_handler = logging.FileHandler("processing.log", encoding="utf-8", mode="a")
    process_file_handler.setFormatter(process_log_formatter)
    root_logger.addHandler(process_file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(process_log_formatter)
    root_logger.addHandler(console_handler)

    # === LOGGER 2: Untuk Daftar File Sukses di cleaned_files.log ===
    success_log_formatter = logging.Formatter("%(message)s")
    
    # UBAH mode="w" menjadi mode="a" (append)
    success_file_handler = logging.FileHandler(CLEANED_FILES_LOG, encoding="utf-8", mode="a")
    success_file_handler.setFormatter(success_log_formatter)
    
    success_logger = logging.getLogger('cleaned_files')
    success_logger.setLevel(logging.INFO)
    success_logger.addHandler(success_file_handler)
    success_logger.propagate = False

# --- FUNGSI AI CLEANER (Tidak Berubah) ---
def call_ai_cleaner(text_content: str, system_prompt: str, model_name: str) -> (str, str, int):
    """
    Memanggil AI dan menangani error spesifik.
    Mengembalikan tuple (status, result, token_count).
    """
    try:
        model = genai.GenerativeModel(model_name)
        response = model.generate_content(system_prompt + "\n\nTeks untuk diproses:\n\n" + text_content)
        
        if response.text:
            token_count = response.usage_metadata.total_token_count
            return "success", response.text.strip(), token_count
        else:
            logging.warning(f"AI mengembalikan respons kosong. Prompt parts: {response.prompt_feedback}")
            return "error", "AI_EMPTY_RESPONSE", 0

    except google_exceptions.InvalidArgument as e:
        logging.error(f"Error InvalidArgument (input_max?): {e}")
        return "error", f"INVALID_ARGUMENT: {e}", 0
    except google_exceptions.ResourceExhausted as e:
        logging.error(f"Error ResourceExhausted (Quota Habis): {e.message}")
        return "error", f"RESOURCE_EXHAUSTED (Billing/Quota)", 0
    except google_exceptions.PermissionDenied as e:
        logging.error(f"Error PermissionDenied (API Key?): {e}")
        return "error", f"PERMISSION_DENIED (API Key)", 0
    except google_exceptions.InternalServerError as e:
        logging.error(f"Error InternalServerError (Server Google): {e}")
        return "error", f"INTERNAL_SERVER_ERROR", 0
    except Exception as e:
        logging.error(f"Error umum saat memanggil AI: {e}")
        return "error", f"UNKNOWN_ERROR: {e}", 0

# --- FUNGSI WORKER (Tidak Berubah) ---
def process_file_worker(input_path: Path, output_path: Path, model_name: str):
    """
    Fungsi yang dijalankan oleh setiap thread.
    Membaca 1 file, memanggil AI, dan menulis hasilnya.
    """
    file_name = input_path.name
    logging.info(f"Mulai memproses: {file_name}")

    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            raw_text = f.read()
        
        if not raw_text.strip():
            logging.warning(f"File kosong, dilewati: {file_name}")
            return

        status, result, tokens_used = call_ai_cleaner(raw_text, PROMPT_GABUNGAN_SINGLE_STEP, model_name)

        if status == "success":
            final_cleaned_text = re.sub(r'\n{3,}', '\n\n', result)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(final_cleaned_text)
            
            logging.info(f"✅ SUKSES: {file_name} (Tokens: {tokens_used})")
            
            success_logger = logging.getLogger('cleaned_files')
            success_logger.info(file_name) # Ini akan menambah ke file log (mode "a")
            
            update_total_usage(tokens_used)
        
        else:
            logging.error(f"❌ GAGAL: {file_name} | Alasan: {result}")

    except FileNotFoundError:
        logging.error(f"File tidak ditemukan (dihapus saat runtime?): {file_name}")
    except Exception as e:
        logging.error(f"Error tidak terduga saat memproses {file_name}: {e}")

# --- SCRIPT UTAMA UNTUK MENJALANKAN ---
def main():
    script_start_time = time.time()
    setup_logging()
    
    initial_tokens = get_current_total_usage()
    logging.info("=============================================")
    logging.info("====   Advanced Batch Cleaner (v7-Resume) Dimulai   ====")
    logging.info(f"Total token usage (sebelum script ini): {initial_tokens}")

    # 1. Muat API Key
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        logging.critical("Error: GEMINI_API_KEY tidak ditemukan.")
        return
    else:
        genai.configure(api_key=api_key)
        logging.info("API Key ditemukan dan dikonfigurasi.")

    # 2. Tentukan Path dan Model
    input_dir = Path(r"F:\aitf\Tim-1\ub-tim-1\Cleaning Data\Raw Data\Data DTP\Komunikasi digital dan sosial")
    output_dir = Path(r"F:\aitf\Tim-1\ub-tim-1\Cleaning Data\Cleaned_Data_v7") # Ganti versi folder output
    
    MODEL_TO_USE = 'gemini-2.5-flash-preview-09-2025'
    MAX_WORKERS = 40  
    REQUESTS_PER_MINUTE = 40
    SLEEP_TIME = 10.0

    try:
        # 3. Buat folder output
        output_dir.mkdir(parents=True, exist_ok=True)

        # 4. (BARU) Muat daftar file yang sudah bersih
        cleaned_files_set = load_cleaned_files_set()
        logging.info(f"Ditemukan {len(cleaned_files_set)} file yang sudah diproses sebelumnya di '{CLEANED_FILES_LOG}'.")

        # 5. (BARU) Dapatkan semua file .txt dan filter yang sudah ada
        logging.info(f"Memindai file .txt di: {input_dir}")
        all_files_in_dir = list(input_dir.glob("**/*.txt"))
        files_to_process = []
        
        for file_path in all_files_in_dir:
            if file_path.name not in cleaned_files_set:
                files_to_process.append(file_path)
            else:
                # Opsi: nonaktifkan log ini jika terlalu berisik
                logging.info(f"Dilewati (sudah diproses): {file_path.name}") 
        
        if not files_to_process:
            logging.warning(f"Tidak ada file .txt baru untuk diproses.")
            logging.info("============================================")
            logging.info(f"✅ SEMUA PEKERJAAN SELESAI (Tidak ada file baru)")
            logging.info("============================================")
            return

        total_files = len(files_to_process)
        total_all_files = len(all_files_in_dir)
        logging.info(f"Ditemukan {total_all_files} total file, {total_files} file BARU untuk diproses.")
        logging.info(f"Rate limit diatur ke {REQUESTS_PER_MINUTE} file per {SLEEP_TIME} detik.")

        # 6. Inisialisasi ThreadPoolExecutor
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS, thread_name_prefix="CleanerThread") as executor:
            
            for i in range(0, total_files, REQUESTS_PER_MINUTE):
                chunk_files = files_to_process[i:i + REQUESTS_PER_MINUTE]
                chunk_start_time = time.time()
                
                logging.info(f"--- Memulai Chunk {i//REQUESTS_PER_MINUTE + 1}/{(total_files + REQUESTS_PER_MINUTE - 1)//REQUESTS_PER_MINUTE} (memproses {len(chunk_files)} file) ---")
                
                futures = []
                for file_path in chunk_files:
                    relative_path = file_path.relative_to(input_dir)
                    output_path = output_dir / relative_path
                    output_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    futures.append(
                        executor.submit(process_file_worker, file_path, output_path, MODEL_TO_USE)
                    )
                
                concurrent.futures.wait(futures)
                
                chunk_end_time = time.time()
                elapsed = chunk_end_time - chunk_start_time
                logging.info(f"--- Chunk selesai dalam {elapsed:.2f} detik ---")

                if i + REQUESTS_PER_MINUTE < total_files:
                    logging.info(f"Rate limit: Tidur selama {SLEEP_TIME} detik...")
                    time.sleep(SLEEP_TIME)

        script_end_time = time.time()
        
        final_tokens = get_current_total_usage()
        tokens_this_run = final_tokens - initial_tokens

        logging.info("============================================")
        logging.info(f"✅ SEMUA PEKERJAAN SELESAI!")
        logging.info(f"Token digunakan sesi ini: {tokens_this_run}")
        logging.info(f"TOTAL TOKEN (terlacak di file): {final_tokens}")
        logging.info(f"Total waktu eksekusi: {(script_end_time - script_start_time):.2f} detik")
        logging.info(f"Hasil disimpan di: {output_dir}")
        logging.info(f"Log lengkap disimpan di: processing.log")
        logging.info(f"DAFTAR FILE SUKSES disimpan di: {CLEANED_FILES_LOG}")
        logging.info("============================================")

    except FileNotFoundError:
        logging.critical(f"Error: Folder input tidak ditemukan di '{input_dir}'")
    except Exception as e:
        logging.critical(f"Terjadi error fatal di script utama: {e}")

if __name__ == "__main__":
    main()