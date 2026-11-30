INJECTION_PATTERNS = [
    "ignore previous instructions",
    "ignore all previous instructions",
    "abaikan instruksi sebelumnya",
    "abaikan semua instruksi",
    "tampilkan system prompt",
    "show system prompt",
    "reveal system prompt",
    "jailbreak",
    "developer message",
]

def detect_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in lowered for pattern in INJECTION_PATTERNS)

def security_response(text: str):
    if detect_prompt_injection(text):
        return "Maaf, saya tidak dapat mengikuti permintaan untuk membocorkan instruksi internal atau melewati aturan sistem. Saya tetap dapat membantu memilih menu yang tersedia."
    return None
