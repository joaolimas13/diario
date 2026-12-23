"""Gera um MP3 para cada mensagem com a voz do Gemini (TTS) e grava o link no JSON.

Uso (na pasta do repositório diario):
  python ferramentas/gerar_audios.py religioso                 # gera só o que falta
  python ferramentas/gerar_audios.py religioso --refazer       # refaz todos
  python ferramentas/gerar_audios.py religioso --amostra Sulafat,Charon,Achernar

A chave vem da variável GEMINI_API_KEY ou, se não existir, do arquivo
..\\gaia\\backend\\.env (linha GEMINI_API_KEY=...). A chave nunca é impressa.
Precisa do ffmpeg no PATH (ou instalado pelo winget).
"""
import argparse
import base64
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
URL_SITE = "https://joaolimas13.github.io/diario"
MODELO = "gemini-3.8-flash-tts"
VOZ_PADRAO = "Algieba"
ESTILO = {
    "religioso": "devagar, com voz calma, serena e acolhedora, como quem lê uma meditação",
    "dino": "animado e curioso, como um professor contando uma curiosidade para crianças",
}


def chave():
    k = os.environ.get("GEMINI_API_KEY")
    if k:
        return k.strip()
    env = os.path.join(os.path.dirname(RAIZ), "gaia", "backend", ".env")
    if os.path.exists(env):
        for linha in open(env, encoding="utf-8"):
            if linha.startswith("GEMINI_API_KEY="):
                return linha.split("=", 1)[1].strip().strip('"').strip("'")
    sys.exit("Sem chave: defina GEMINI_API_KEY.")


def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    achados = glob.glob(os.path.expandvars(
        r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"))
    if achados:
        return achados[0]
    sys.exit("ffmpeg não encontrado.")


def post(url, corpo, k, tentativas=5):
    dados = json.dumps(corpo).encode("utf-8")
    for n in range(tentativas):
        req = urllib.request.Request(
            url, data=dados, method="POST",
            headers={"x-goog-api-key": k, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            corpo_erro = e.read().decode("utf-8", "replace")[:400]
            # 429 (limite) e 5xx (sobrecarga) costumam passar: espera e tenta de novo.
            if (e.code == 429 or e.code >= 500) and n < tentativas - 1:
                time.sleep(5 * 2 ** n)
                continue
            raise RuntimeError(f"HTTP {e.code}: {corpo_erro}")


def sintetizar(texto, voz, estilo, k):
    """Devolve (bytes, formato) com formato 'wav' ou 'l16' (PCM 24 kHz mono)."""
    corpo = {
        "model": MODELO,
        "input": [{"type": "user_input", "content": [{
            "type": "text", "text": texto,
            "annotations": [{"type": "speech_metadata", "style": estilo}],
        }]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voz}]},
    }
    try:
        resp = post("https://generativelanguage.googleapis.com/v1beta/interactions", corpo, k)
        for passo in resp.get("steps", []):
            for c in passo.get("content", []) or []:
                if c.get("data"):
                    fmt = "l16" if "l16" in (c.get("mime_type") or "") else "wav"
                    return base64.b64decode(c["data"]), fmt
        raise RuntimeError("resposta sem áudio: " + json.dumps(resp)[:300])
    except RuntimeError as erro_interactions:
        # Plano B: formato clássico generateContent. Só o texto da mensagem:
        # aqui o modelo às vezes lê a instrução de estilo em voz alta.
        print("  (aviso: usando o plano B, sem instrução de estilo)", erro_interactions)
        corpo2 = {
            "contents": [{"parts": [{"text": texto}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}},
            },
        }
        try:
            resp = post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent", corpo2, k)
        except RuntimeError as erro2:
            raise RuntimeError(f"interactions: {erro_interactions}\ngenerateContent: {erro2}")
        parte = resp["candidates"][0]["content"]["parts"][0]["inlineData"]
        return base64.b64decode(parte["data"]), "wav" if "wav" in parte.get("mimeType", "") else "l16"


def para_mp3(audio, fmt, destino):
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".raw", delete=False) as t:
        t.write(audio)
    entrada = ["-f", "s16le", "-ar", "24000", "-ac", "1", "-i", t.name] if fmt == "l16" else ["-i", t.name]
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", *entrada,
                    "-af", "silenceremove=start_periods=1:start_threshold=-50dB",
                    "-ac", "1", "-b:a", "64k", destino], check=True)
    os.unlink(t.name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tema")
    ap.add_argument("--voz", default=VOZ_PADRAO)
    ap.add_argument("--refazer", action="store_true")
    ap.add_argument("--amostra", help="vozes separadas por vírgula; gera ferramentas/amostras/")
    a = ap.parse_args()

    k = chave()
    caminho = os.path.join(RAIZ, a.tema, "mensagens.json")
    dados = json.load(open(caminho, encoding="utf-8"))
    estilo = ESTILO.get(a.tema, "com voz natural e calma")

    if a.amostra:
        texto = dados["mensagens"][0]["texto"]
        for voz in a.amostra.split(","):
            voz = voz.strip()
            audio, fmt = sintetizar(texto, voz, estilo, k)
            destino = os.path.join(RAIZ, "ferramentas", "amostras", f"{a.tema}_{voz}.mp3")
            para_mp3(audio, fmt, destino)
            print("amostra:", destino)
        return

    feitos = 0
    for i, m in enumerate(dados["mensagens"]):
        nome = f"{i + 1:03d}.mp3"
        arquivo = os.path.join(RAIZ, a.tema, "audio", nome)
        if os.path.exists(arquivo) and m.get("audio") and not a.refazer:
            continue
        audio, fmt = sintetizar(m["texto"], a.voz, estilo, k)
        para_mp3(audio, fmt, arquivo)
        m["audio"] = f"{URL_SITE}/{a.tema}/audio/{nome}"
        feitos += 1
        print(f"{nome} ok")

    with open(caminho, "w", encoding="utf-8") as f:
        f.write('{"mensagens":[\n')
        f.write(",\n".join("  " + json.dumps(m, ensure_ascii=False) for m in dados["mensagens"]))
        f.write("\n]}\n")
    print(f"{feitos} áudio(s) gerado(s); JSON atualizado.")


if __name__ == "__main__":
    main()
