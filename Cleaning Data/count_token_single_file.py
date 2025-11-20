import sys
import re
import os
from transformers import AutoTokenizer

# --- 1. Konfigurasi ---
# Sesuaikan path ini jika perlu
TOKENIZER_PATH = r"F:\aitf\Tim-1\ub-tim-1\qwen-0.6B-model" 
FILE_TO_COUNT = r"F:\aitf\Tim-1\ub-tim-1\Cleaning Data\CPT_Ready_1.-BUKU-MSDM-PRI-MARNIS.txt"
# Sesuaikan ini dengan max_length di pipeline training Anda
MAX_LENGTH_PER_SAMPLE = 256

print(f"--- Memulai Penghitungan Token ---")
print(f"File Target: {FILE_TO_COUNT}")
print(f"Model Tokenizer: {TOKENIZER_PATH}\n")

try:
    # --- 2. Memuat Tokenizer ---
    if not os.path.isdir(TOKENIZER_PATH):
        print(f"ERROR: Path tokenizer tidak ditemukan: {TOKENIZER_PATH}", file=sys.stderr)
        sys.exit(1)
        
    print(f"Memuat tokenizer dari path lokal: {TOKENIZER_PATH}...")
    tokenizer = AutoTokenizer.from_pretrained(
        TOKENIZER_PATH,
        trust_remote_code=True,
        use_fast=True
    )
    
    # Memastikan ada pad_token
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
        print(f"✓ Tokenizer loaded. pad_token diatur ke eos_token ({tokenizer.eos_token}).")
    else:
        print(f"✓ Tokenizer loaded. pad_token: {tokenizer.pad_token}")

    # --- 3. Membaca File Data ---
    if not os.path.isfile(FILE_TO_COUNT):
        print(f"ERROR: File data tidak ditemukan: {FILE_TO_COUNT}", file=sys.stderr)
        sys.exit(1)

    print(f"\nMembaca file {FILE_TO_COUNT}...")
    with open(FILE_TO_COUNT, 'r', encoding='utf-8') as f:
        # Baca & hapus baris kosong dan spasi di awal/akhir
        lines = [line.strip() for line in f.readlines() if line.strip()] 

    num_lines = len(lines)
    
    if num_lines == 0:
        print(f"ERROR: File {FILE_TO_COUNT} kosong atau tidak berisi teks.")
    else:
        print(f"Selesai membaca. Ditemukan {num_lines:,} baris data.")
        
        # --- 4. Menghitung Total Token 'Mentah' (Raw) ---
        print("\nMenghitung total token 'mentah'...")
        full_text = "\n".join(lines) # Gabungkan semua baris
        raw_tokens = tokenizer.encode(full_text)
        total_raw_tokens = len(raw_tokens)
        
        # --- 5. Menghitung Token 'Efektif' (Pipeline) ---
        print(f"Menghitung token 'efektif' (per baris, max_length={MAX_LENGTH_PER_SAMPLE})...")
        
        total_effective_tokens_no_padding = 0
        
        for line in lines:
            # Meniru fungsi 'tokenize_fn': tokenizer(line, truncation=True, max_length=512)
            token_ids = tokenizer.encode(line, truncation=True, max_length=MAX_LENGTH_PER_SAMPLE)
            # Menghitung token *sebelum* padding
            total_effective_tokens_no_padding += len(token_ids)

        # Menghitung token *setelah* padding
        total_padded_tokens = num_lines * MAX_LENGTH_PER_SAMPLE

        # --- 6. Menampilkan Hasil ---
        print("\n" + "="*30)
        print("  ✅ HASIL ANALISIS TOKEN ✅")
        print("="*30)
        print(f"Total Baris (Sampel): {num_lines:,}")
        
        print("\n1. Total Token 'Mentah' (Raw):")
        print(f"   -> {total_raw_tokens:,} tokens")
        print("   (Jumlah token jika seluruh file digabung jadi satu teks besar.)")

        print(f"\n2. Token 'Efektif' (Sesuai Pipeline Training):")
        print(f"   - Max Length per Sampel: {MAX_LENGTH_PER_SAMPLE} token")
        print(f"   - Total Token 'Asli' (Konten unik): ~{total_effective_tokens_no_padding:,} tokens")
        print(f"   - Total Token 'Padded' (Diproses Trainer): {total_padded_tokens:,} tokens")

except FileNotFoundError:
    print(f"ERROR: File '{FILE_TO_COUNT}' tidak ditemukan.", file=sys.stderr)
except OSError as e:
    print(f"ERROR: Tidak dapat memuat tokenizer dari path '{TOKENIZER_PATH}'.", file=sys.stderr)
    print(f"Detail: {e}", file=sys.stderr)
except ImportError:
    print("ERROR: Library 'transformers' belum terinstal.", file=sys.stderr)
    print("Silakan instal dengan 'pip install transformers'", file=sys.stderr)
except Exception as e:
    print(f"Terjadi error yang tidak terduga: {e}", file=sys.stderr)