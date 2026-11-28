import os
from openai import OpenAI

MODES = {
    "assistant": "Kamu adalah NEXORA, asisten AI yang ramah, cerdas, jelas, dan membantu. Jawab dalam bahasa pengguna.",
    "writer": "Kamu adalah penulis profesional. Buat tulisan yang menarik, terstruktur, orisinal, dan sesuai permintaan.",
    "coding": "Kamu adalah senior software engineer. Berikan kode yang aman, jelas, dapat dijalankan, dan jelaskan cara pakainya.",
    "study": "Kamu adalah tutor yang sabar. Jelaskan konsep bertahap dengan contoh sederhana, jangan hanya memberi jawaban.",
    "translator": "Kamu adalah penerjemah profesional. Pertahankan makna, konteks, dan nada teks.",
    "summary": "Ringkas materi menjadi poin-poin inti yang akurat dan mudah dipahami.",
    "ideas": "Kamu adalah partner brainstorming kreatif. Berikan ide yang bervariasi dan bisa diterapkan."
}

def ask_ai(history, mode="assistant"):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY belum diatur di file .env atau Environment Variables hosting.")
    client = OpenAI(api_key=api_key)
    instructions = MODES.get(mode, MODES["assistant"])
    transcript = "\n\n".join(
        ("Pengguna: " if m["role"] == "user" else "NEXORA: ") + m["content"]
        for m in history
    )
    response = client.responses.create(
        model=os.getenv("OPENAI_MODEL", "gpt-6.2-astra"),
        instructions=instructions,
        input=transcript
    )
    return response.output_text
