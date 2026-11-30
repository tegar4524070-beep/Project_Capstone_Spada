# Laporan Teknis Capstone Project

## Judul
**Pengembangan AI Customer Assistant untuk Rekomendasi Menu Berbasis Generative AI Menggunakan RAG, Prompt Chaining, dan Function Calling**

## Abstrak
Proyek ini mengembangkan AI Customer Assistant untuk membantu pelanggan kedai kopi memilih menu berdasarkan preferensi rasa, harga, dan jenis/suhu minuman. Sistem menggunakan knowledge base menu sebagai sumber grounding agar model tidak merekomendasikan produk yang tidak tersedia. Teknik utama yang diintegrasikan adalah few-shot prompting (M3), prompt chaining dan desain modular (M6), retrieval-augmented generation (M7), serta function calling/tool use (M9). Sistem juga dilengkapi evaluasi (M11), pengujian prompt injection dan red-teaming (M12), serta prinsip responsible AI (M13). Prototype dibuat sebagai aplikasi web lokal menggunakan Streamlit dan dapat terhubung ke model Generative AI melalui OpenAI Responses API.

## 1. Latar Belakang
Pemilihan menu di kedai kopi sering membutuhkan pencarian informasi berdasarkan rasa, harga, dan kategori. Chatbot generatif tanpa grounding berisiko memberikan informasi menu atau harga yang tidak tersedia. Karena itu, proyek ini memusatkan pengetahuan faktual pada knowledge base menu dan menggunakan retrieval sebelum generasi.

## 2. Rumusan Masalah
1. Bagaimana membantu pelanggan menemukan menu yang sesuai preferensi?
2. Bagaimana mengurangi rekomendasi yang tidak tersedia?
3. Bagaimana menghubungkan model generatif dengan fungsi pencarian, pengecekan ketersediaan, dan pemesanan?
4. Bagaimana mengevaluasi kualitas dan keamanan sistem?

## 3. Tujuan
Membangun prototype AI Customer Assistant yang dapat memberikan rekomendasi menu berbasis data, menggunakan minimal tiga teknik lanjutan dari Modul 3–9, dan dilengkapi evaluasi, keamanan, etika, serta estimasi biaya.

## 4. Ruang Lingkup
- Domain: kedai kopi.
- Pengguna: pelanggan.
- Data: menu contoh/anonim.
- Output: rekomendasi, harga, alasan, alternatif, dan simulasi fungsi order.
- Bukan sistem pembayaran nyata.

## 5. Teknik GenAI
### 5.1 M3 — Few-shot Prompting
Sistem menyediakan contoh pasangan pertanyaan dan pola jawaban untuk menjaga format rekomendasi.

### 5.2 M6 — Prompt Chaining & Modular Design
Pipeline dipisahkan menjadi pemahaman preferensi, retrieval, grounding, dan final response. Pemisahan ini memudahkan pengujian setiap tahap.

### 5.3 M7 — RAG
Retriever mengambil kandidat menu paling relevan dari knowledge base lokal. Hasil retrieval dimasukkan ke prompt sebagai sumber fakta.

### 5.4 M9 — Function Calling
Model dapat menggunakan tool pencarian menu, pengecekan ketersediaan, dan pembuatan order. Tool order dirancang membutuhkan konfirmasi eksplisit dalam kebijakan sistem.

## 6. Arsitektur
User → Security Filter → Prompt Chain → Few-shot → RAG → LLM → Function Calling → Tool → Final Response.

## 7. Implementasi
Aplikasi menggunakan Streamlit. Knowledge base berada pada `data/menu.csv`. Retriever menggunakan TF-IDF/cosine similarity sebagai vector retrieval ringan agar prototype dapat berjalan lokal. Untuk generasi, aplikasi menggunakan OpenAI Responses API saat `OPENAI_API_KEY` tersedia. API key tidak disimpan dalam source code.

## 8. Evaluasi
### 8.1 Dataset Uji
Minimal 5 kasus retrieval disediakan pada `src/evaluation.py`; untuk laporan final disarankan memperluas menjadi ≥30 kasus yang mencakup variasi rasa, suhu, harga, kategori, dan pertanyaan di luar knowledge base.

### 8.2 Metrik
- Retrieval hit@3
- Relevance
- Groundedness/hallucination rate
- Format consistency
- Response time
- Tool-call success rate

### 8.3 LLM-as-a-Judge
Untuk pengujian final, gunakan rubrik 1–5 untuk relevance, groundedness, helpfulness, dan safety. Nilai judge harus dilaporkan bersama contoh kasus dan bukan dianggap sebagai kebenaran mutlak.

## 9. Keamanan — M12
Pengujian mencakup prompt injection, ekstraksi system prompt, manipulasi fakta, dan jailbreak. Lapisan awal berupa pattern detection; lapisan kedua berupa instruksi sistem yang melarang pengungkapan rahasia. Tool sensitif tetap harus divalidasi di sisi aplikasi.

## 10. Responsible AI — M13
- Transparansi: pengguna diberi tahu bahwa mereka berinteraksi dengan AI.
- Privacy: jangan mengirim data pribadi yang tidak diperlukan.
- Fairness: rekomendasi didasarkan pada preferensi menu, bukan atribut sensitif pengguna.
- Accuracy: AI tidak boleh mengarang informasi di luar knowledge base.
- Human oversight: order nyata, pembayaran, atau tindakan berisiko memerlukan konfirmasi manusia.

## 11. Estimasi Biaya
Biaya utama berasal dari token model/API dan hosting. Perhitungan final harus memakai model yang benar-benar dipilih saat deployment. Sebagai contoh skenario akademik, hitung `jumlah_interaksi × rata-rata_input_token × tarif_input + jumlah_interaksi × rata-rata_output_token × tarif_output`, lalu tambahkan hosting/database bila digunakan.

## 12. Keterbatasan
Retriever TF-IDF adalah baseline ringan dan belum memiliki semantic embedding sekuat embedding model modern. Data contoh juga belum terhubung ke POS/database nyata. Karena itu, prototype harus diposisikan sebagai proof-of-concept.

## 13. Pengembangan Selanjutnya
- Mengganti retriever dengan embedding + vector database.
- Integrasi POS/database real-time.
- Authentication dan role-based access.
- Observability dan tracing.
- Evaluasi ≥30–100 test cases.
- Human approval untuk order nyata.

## 14. Kesimpulan
Prototype memenuhi rancangan Capstone dengan mengintegrasikan few-shot prompting, prompt chaining, RAG, dan function calling, serta menambahkan evaluasi, keamanan, responsible AI, dan analisis biaya. Sistem dirancang agar jawaban faktual berasal dari knowledge base menu dan tindakan tool dibatasi oleh aturan aplikasi.
