import sys
import re
import os
import numpy as np  # Anda mungkin perlu: pip install numpy
from transformers import AutoTokenizer

# --- 1. Konfigurasi ---
TOKENIZER_PATH = r"F:\aitf\qwen-0.6B-model" 
FILE_TO_ANALYZE = "cpt_data_all_roles.txt" # 
# FILE_TO_ANALYZE = "cpt_data.txt" # Gunakan file yang benar

print(f"--- Memulai Analisis Panjang Token ---")
print(f"File Target: {FILE_TO_ANALYZE}")
print(f"Model Tokenizer: {TOKENIZER_PATH}\n")

try:
    # --- 2. Memuat Tokenizer ---
    print(f"Memuat tokenizer dari path lokal: {TOKENIZER_PATH}...")
    tokenizer = AutoTokenizer.from_pretrained(
        TOKENIZER_PATH,
        trust_remote_code=True,
        use_fast=True
    )
    print("✓ Tokenizer loaded.")

    # --- 3. Membaca File & Menghitung Panjang ---
    print(f"\nMembaca file {FILE_TO_ANALYZE} dan menghitung panjang...")
    token_lengths = []

    with open(FILE_TO_ANALYZE, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f.readlines() if line.strip()] 

    if not lines:
        print(f"ERROR: File {FILE_TO_ANALYZE} kosong.", file=sys.stderr)
        sys.exit(1)

    # Menghitung panjang token untuk setiap baris
    for line in lines:
        # Gunakan .encode() tanpa padding/truncation untuk mendapatkan panjang asli
        token_ids = tokenizer.encode(line)
        token_lengths.append(len(token_ids))

    print(f"Selesai menganalisis {len(token_lengths):,} baris.")

    # --- 4. Menampilkan Hasil Analisis ---
    if token_lengths:
        # Menggunakan NumPy untuk statistik
        lengths_array = np.array(token_lengths)
        
        # Hitung persentil
        p50 = np.percentile(lengths_array, 50)  # Median
        p90 = np.percentile(lengths_array, 90)
        p95 = np.percentile(lengths_array, 95)
        p98 = np.percentile(lengths_array, 98)
        p99 = np.percentile(lengths_array, 99)
        max_len = lengths_array.max()

        print("\n" + "="*35)
        print("  ✅ HASIL ANALISIS DISTRIBUSI ✅")
        print("="*35)
        print(f"Total Sampel: {len(lengths_array):,}")
        print(f"Panjang Rata-rata: {lengths_array.mean():.2f} token")
        print(f"Panjang Maksimum (100%): {max_len} token")
        print("-" * 35)
        print("--- Distribusi Persentil ---")
        print(f"50% data (Median) <= {p50:.0f} token")
        print(f"90% data         <= {p90:.0f} token")
        print(f"95% data         <= {p95:.0f} token")
        print(f"98% data         <= {p98:.0f} token")
        print(f"99% data         <= {p99:.0f} token")
        print("="*35)
        
        print("\n--- REKOMENDASI ---")
        print(f"Lihat nilai '95% data' atau '98% data' di atas.")
        print(f"Jika nilainya (misal) 110, Anda bisa atur max_length ke 128.")
        print(f"Jika nilainya 210, Anda bisa atur max_length ke 256.")
        print("Mengatur max_length ke 512 aman, tapi tidak efisien.")

except FileNotFoundError:
    print(f"ERROR: File '{FILE_TO_ANALYZE}' tidak ditemukan.", file=sys.stderr)
except OSError:
    print(f"ERROR: Path tokenizer '{TOKENIZER_PATH}' tidak ditemukan.", file=sys.stderr)
except ImportError:
    print("ERROR: Library 'numpy' atau 'transformers' belum terinstal.", file=sys.stderr)
except Exception as e:
    print(f"Terjadi error: {e}", file=sys.stderr)