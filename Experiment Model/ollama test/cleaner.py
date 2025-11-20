import requests
import json

# --- Konfigurasi ---
# Ganti nama file ini sesuai kebutuhan Anda
input_file_name = r"PRD-Sumber1-JudiOnline_Kotor.txt"
output_file_name = "output_response.txt"

# Model Ollama yang ingin Anda gunakan
model_name = "qwen-cleaner:latest"

# Alamat server Ollama
url = "http://localhost:11434/api/generate"
# ---------------------

try:
    # 1. Membaca prompt dari file input
    print(f"Membaca prompt dari '{input_file_name}'...")
    with open(input_file_name, 'r', encoding='utf-8') as f:
        prompt_text = f.read()

    # 2. Menyiapkan payload dengan prompt dari file
    payload = {
        "model": model_name,
        "prompt": prompt_text,
        "stream": False  # Tetap False untuk respons sekaligus
    }

    # 3. Mengirim request POST dengan data JSON
    print(f"Mengirim request ke Ollama (model: {model_name})...")
    response = requests.post(url, json=payload)
    
    # 4. Memeriksa apakah request sukses (status code 200)
    if response.status_code == 200:
        print("Berhasil mendapat respons dari Ollama.")
        data = response.json()
        
        # Ambil teks respons
        response_text = data.get('response', 'Error: Kunci "response" tidak ditemukan di JSON.')

        # 5. Menulis respons ke file output
        try:
            with open(output_file_name, 'w', encoding='utf-8') as f_out:
                f_out.write(response_text)
            
            print(f"\n--- Respons Selesai ---")
            print(f"Output telah berhasil disimpan ke '{output_file_name}'")
            print("-------------------------")
            
            # Info tambahan
            eval_duration = data.get('eval_duration', 0)
            print(f"Waktu evaluasi: {eval_duration / 1e9} detik")

        except Exception as e_write:
            print(f"Error: Gagal menulis ke file output '{output_file_name}'.")
            print(f"Detail: {e_write}")
            
    else:
        print(f"Error: Gagal mendapat respons. Status: {response.status_code}")
        print(f"Detail: {response.text}")

except FileNotFoundError:
    print(f"Error: File input '{input_file_name}' tidak ditemukan.")
    print("Pastikan file tersebut ada di folder yang sama dengan script Python ini.")
except requests.exceptions.ConnectionError:
    print("Error: Tidak bisa terhubung ke server Ollama.")
    print("Pastikan Ollama sudah berjalan di http://localhost:11434")
except Exception as e:
    print(f"Terjadi error lain: {e}")
