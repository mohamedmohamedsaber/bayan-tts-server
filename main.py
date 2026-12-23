from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
import edge_tts

app = FastAPI()

@app.get("/")
async def health():
    return {"status": "ok", "engine": "edge-tts-7.4.2"}

@app.post("/tts")
async def generate_tts(data: dict):
    text = (data.get("text") or "").strip()
    voice = data.get("voice") or "ar-EG-ShakirNeural"
    rate = data.get("rate") or "+0%"
    if not text:
        raise HTTPException(status_code=400, detail="Text is empty")

    communicate = edge_tts.Communicate(text, voice, rate=rate)
    audio = bytearray()
    async for chunk in communicate.stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])

    if not audio:
        raise HTTPException(status_code=502, detail="No audio received")

    return Response(content=bytes(audio), media_type="audio/mpeg")
