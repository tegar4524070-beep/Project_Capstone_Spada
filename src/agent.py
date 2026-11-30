from __future__ import annotations

import json
import os
import re

import pandas as pd
from dotenv import load_dotenv

# Memuat variabel dari file .env
load_dotenv()

from .rag import MenuRetriever
from .prompts import SYSTEM_PROMPT, build_chain_input
from .security import security_response
from .tools import MenuTools, tool_schemas


class CustomerAssistant:
    """
    AI Customer Assistant untuk rekomendasi menu kedai kopi.

    Fitur:
    - RAG untuk mengambil menu yang relevan
    - Generative AI menggunakan OpenAI
    - Prompt chaining melalui build_chain_input()
    - Function Calling melalui MenuTools
    - Security / prompt injection protection
    - Offline fallback jika API tidak tersedia
    """

    def __init__(self, menu: pd.DataFrame):
        self.menu = menu

        # ==============================
        # RAG
        # ==============================
        self.retriever = MenuRetriever(menu)

        # ==============================
        # Function Calling / Tools
        # ==============================
        self.tools = MenuTools(menu)

        # ==============================
        # Environment / OpenAI
        # ==============================
        api_key = os.getenv("OPENAI_API_KEY")
        self.model = os.getenv("OPENAI_MODEL", "gpt-6.2-sol")

        # API key dianggap aktif jika tersedia
        self.llm_enabled = bool(api_key)

        self.client = None

        # ==============================
        # Inisialisasi OpenAI Client
        # ==============================
        if self.llm_enabled:
            try:
                from openai import OpenAI

                self.client = OpenAI(api_key=api_key)

            except Exception as e:
                # Jika client gagal dibuat,
                # aplikasi kembali ke mode offline.
                self.llm_enabled = False
                self.client = None

                print(
                    "WARNING: OpenAI client tidak dapat diinisialisasi."
                )
                print(f"Detail error: {e}")

    # =========================================================
    # OFFLINE FALLBACK
    # =========================================================

    def _offline_answer(self, query, retrieved):
        """
        Jawaban fallback apabila Generative AI tidak tersedia.

        Fungsi ini tetap menggunakan hasil RAG sehingga
        aplikasi dapat digunakan untuk demo/testing tanpa API.
        """

        q = query.lower()

        # ==========================================
        # Deteksi permintaan pemesanan
        # ==========================================
        if "pesan" in q or "mau 2" in q or "order" in q:

            match = next(
                (
                    x
                    for x in retrieved
                    if x["name"].lower() in q
                ),
                retrieved[0] if retrieved else None,
            )

            if match:
                return (
                    f"Saya menemukan **{match['name']}** "
                    f"seharga **Rp{match['price']:,}**. "
                    "Untuk membuat pesanan, saya perlu "
                    "konfirmasi jumlah dan menu terlebih dahulu."
                )

        # ==========================================
        # Tidak ada hasil RAG
        # ==========================================
        if (
            not retrieved
            or retrieved[0]["score"] <= 0
        ):
            return (
                "Saya belum menemukan menu yang cukup "
                "relevan dari knowledge base. "
                "Bisa jelaskan preferensi rasa, harga, "
                "atau jenis minuman yang Anda inginkan?"
            )

        # ==========================================
        # Ambil maksimal 3 rekomendasi
        # ==========================================
        top = [
            x
            for x in retrieved
            if x["score"] > 0
        ][:3]

        lines = [
            f"**{x['name']}** — "
            f"Rp{x['price']:,}. "
            f"{x['description']}"
            for x in top
        ]

        return (
            "Berdasarkan menu yang tersedia, "
            "saya merekomendasikan:\n\n"
            + "\n\n".join(
                f"- {line}"
                for line in lines
            )
        )

    # =========================================================
    # MAIN ANSWER
    # =========================================================

    def answer(self, query: str):
        """
        Memproses pertanyaan pelanggan.

        Alur:
        1. Security check
        2. RAG retrieval
        3. Jika offline → fallback
        4. Jika online → Generative AI
        5. Function Calling jika diperlukan
        """

        # ==========================================
        # 1. SECURITY CHECK
        # ==========================================

        blocked = security_response(query)

        if blocked:
            return {
                "answer": blocked,
                "retrieved": [],
                "tool_log": [
                    "SECURITY: prompt injection blocked"
                ],
            }

        # ==========================================
        # 2. RAG RETRIEVAL
        # ==========================================

        retrieved = self.retriever.retrieve(
            query,
            k=4,
        )

        tool_log = []

        # ==========================================
        # 3. OFFLINE FALLBACK
        # ==========================================

        if not self.llm_enabled or self.client is None:
            return {
                "answer": self._offline_answer(
                    query,
                    retrieved,
                ),
                "retrieved": retrieved,
                "tool_log": tool_log,
            }

        # ==========================================
        # 4. PROMPT CHAINING
        # ==========================================

        chain_input = build_chain_input(
            query,
            retrieved,
        )

        input_items = [
            {
                "role": "user",
                "content": chain_input,
            }
        ]

        # ==========================================
        # 5. GENERATIVE AI
        # ==========================================

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=SYSTEM_PROMPT,
                input=input_items,
                tools=tool_schemas(),
            )

        except Exception as e:
            # Jika API gagal, aplikasi tidak crash.
            # Kembali menggunakan fallback.
            print(
                "WARNING: OpenAI API request gagal."
            )
            print(f"Detail error: {e}")

            return {
                "answer": self._offline_answer(
                    query,
                    retrieved,
                ),
                "retrieved": retrieved,
                "tool_log": [
                    f"OPENAI ERROR: {str(e)}"
                ],
            }

        # ==========================================
        # 6. FUNCTION CALLING
        # ==========================================

        for _ in range(4):

            calls = [
                item
                for item in response.output
                if getattr(
                    item,
                    "type",
                    None,
                )
                == "function_call"
            ]

            # Tidak ada function call
            if not calls:
                break

            tool_outputs = []

            for call in calls:

                try:
                    # Ambil argument dari model
                    args = json.loads(
                        call.arguments
                    )

                    # Jalankan tool
                    result = self.tools.execute(
                        call.name,
                        args,
                    )

                    # Simpan log function calling
                    tool_log.append(
                        f"{call.name}"
                        f"({json.dumps(args, ensure_ascii=False)})"
                        f" -> "
                        f"{json.dumps(result, ensure_ascii=False)}"
                    )

                    # Kirim hasil tool kembali ke model
                    tool_outputs.append(
                        {
                            "type": "function_call_output",
                            "call_id": call.call_id,
                            "output": json.dumps(
                                result,
                                ensure_ascii=False,
                            ),
                        }
                    )

                except Exception as e:

                    tool_log.append(
                        f"TOOL ERROR: {call.name} -> {str(e)}"
                    )

                    tool_outputs.append(
                        {
                            "type": "function_call_output",
                            "call_id": call.call_id,
                            "output": json.dumps(
                                {
                                    "error": str(e)
                                },
                                ensure_ascii=False,
                            ),
                        }
                    )

            # ======================================
            # Kirim hasil function calling
            # kembali ke model
            # ======================================

            try:

                response = self.client.responses.create(
                    model=self.model,
                    instructions=SYSTEM_PROMPT,
                    input=tool_outputs,
                    tools=tool_schemas(),
                    previous_response_id=response.id,
                )

            except Exception as e:

                print(
                    "WARNING: Gagal melanjutkan "
                    "function calling."
                )
                print(f"Detail error: {e}")

                return {
                    "answer": self._offline_answer(
                        query,
                        retrieved,
                    ),
                    "retrieved": retrieved,
                    "tool_log": tool_log
                    + [
                        f"OPENAI ERROR: {str(e)}"
                    ],
                }

        # ==========================================
        # 7. FINAL RESPONSE
        # ==========================================

        return {
            "answer": response.output_text,
            "retrieved": retrieved,
            "tool_log": tool_log,
        }