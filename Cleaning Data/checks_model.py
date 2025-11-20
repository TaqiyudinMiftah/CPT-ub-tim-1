import google.generativeai as genai
import os
from dotenv import load_dotenv

def list_available_models():
    """
    Menghubungi Google API dan mencetak semua model
    yang bisa diakses oleh API key Anda.
    """
    try:
        # 1. Muat API Key dari file .env
        load_dotenv()
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            print("Error: GEMINI_API_KEY tidak ditemukan di .env")
            return
            
        genai.configure(api_key=api_key)

        # 2. Minta daftar model
        print("Mencoba menghubungi Google AI untuk mendapatkan daftar model...")
        
        count = 0
        for m in genai.list_models():
            # Kita hanya tertarik pada model yang bisa 'generateContent'
            if 'generateContent' in m.supported_generation_methods:
                print(f"- Model Name: {m.name}")
                count += 1
        
        if count == 0:
            print("\n!!! Tidak ada model 'generateContent' yang ditemukan.")
            print("Ini bisa berarti API key Anda salah, belum diaktifkan,")
            print("atau ada masalah dengan library Anda.")
        else:
            print(f"\n✅ Selesai. Ditemukan {count} model yang didukung.")

    except Exception as e:
        print(f"\n!!! Terjadi error saat mencoba mendaftar model: {e}")

if __name__ == "__main__":
    list_available_models()
