# AI Customer Assistant — Capstone Project

**Judul:** Pengembangan AI Customer Assistant untuk Rekomendasi Menu Berbasis Generative AI Menggunakan RAG, Prompt Chaining, dan Function Calling

## 1. Masalah nyata
Pelanggan kedai kopi sering kesulitan memilih menu berdasarkan preferensi rasa, harga, dan jenis/suhu minuman. Sistem ini membantu pelanggan memilih menu dengan grounding pada knowledge base menu sehingga AI tidak merekomendasikan menu yang tidak tersedia.

## 2. Teknik yang diintegrasikan
- **M3 — Few-shot Prompting:** contoh respons menjaga pola rekomendasi.
- **M6 — Prompt Templates, Chaining & Modular Design:** alur pemahaman preferensi → grounding → jawaban.
- **M7 — RAG & Vector Retrieval:** mencari menu relevan dari knowledge base lokal sebelum generasi.
- **M9 — Function Calling:** tool `search_menu`, `check_availability`, dan `create_order`.
- **M11 — Evaluation:** benchmark retrieval, relevansi, hallucination dan pengujian skenario.
- **M12 — Security:** prompt-injection detection dan red-team cases.
- **M13 — Responsible AI:** transparency, privacy, bias/fairness, human confirmation.

## 3. Arsitektur
```text
User → Security Filter → RAG Retrieval → Prompt Chain/Few-shot → LLM
                                             ↓
                                      Function Calling
                                             ↓
                                      Menu/Order Tools
                                             ↓
                                       Final Response
```

## 4. Menjalankan aplikasi
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
# isi OPENAI_API_KEY jika ingin mode Generative AI
streamlit run app.py
```

Tanpa API key, aplikasi tetap dapat dijalankan dalam **mode demo offline** untuk menguji UI, retrieval, dan security filter. Untuk klaim Capstone tentang Generative AI, jalankan dengan API key dan dokumentasikan model/API yang digunakan.

## 5. Pengujian
```bash
pytest -q
```

## 6. Data
`data/menu.csv` adalah data contoh/anonim buatan untuk kebutuhan akademik. Ganti dengan data menu nyata yang sudah dianonimkan dan mendapat izin penggunaan.

## 7. Keamanan
Jangan memasukkan API key ke source code atau repository. Gunakan `.env` lokal atau secret manager. Prompt injection tidak boleh dianggap sebagai satu-satunya lapisan keamanan; tool sensitif tetap harus memiliki validasi dan konfirmasi.

## 8. Status implementasi
Prototype ini dirancang agar dapat dijalankan lokal dan mudah dikembangkan ke database/API kedai kopi nyata.
