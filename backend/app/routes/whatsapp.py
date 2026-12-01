"""
WhatsApp webhook route.
Receives messages from WhatsApp Business API,
runs deepfake detection, sends result back to user.
"""

import logging
import requests
from fastapi import APIRouter, Request, Response

from app.services.detection_service import analyse_image, analyse_video

logger = logging.getLogger(__name__)
router = APIRouter()

# ========================
# 🔴 CHANGE THIS
# ========================
# Fill these after you get credentials from Meta Developer Dashboard
WHATSAPP_TOKEN =  "EAAMvEfEjjoMBTLPDbHPfZBx0MwVyLKonrWZC4dCUwfQe5ZBq1oGYZC5XQVZBKYWaK0mckUPZB3YSsrarFPZA7cRdzzKZCsLlpMCaViOJgkbZAFBoBSEULjiNoTDAs1voZBw6Ufe5F0PJFmZC1jMyma03My65I P28wZD"



# "EAAMvEfEjjoMBQ2pS 2Hd9SGEjn6zZCpFDznqvLb7hNlZBx9pzU9bsu2ta4DQ3NZCArzJcwRZCJz5o8ekEhKXLdaerfZB5akCwOAJqc0BfNYrvkFveJtufjZBzBIPZBEZAVNo1MApaXO6yAD4bx8MXgZCCuWZBISGDAZDZD"
WHATSAPP_PHONE_ID = "1435329113002858"
VERIFY_TOKEN = "deepfake_detect_verify_2026"  # you can keep this as is


@router.get("/webhook")
async def verify_webhook(request: Request):
    """
    WhatsApp calls this once to verify your server.
    """
    params = dict(request.query_params)
    mode = params.get("hub.mode")
    token = params.get("hub.verify_token")
    challenge = params.get("hub.challenge")

    if mode == "subscribe" and token == VERIFY_TOKEN:
        logger.info("✅ Webhook verified successfully!")
        return Response(content=challenge, media_type="text/plain")

    logger.warning("❌ Webhook verification failed")
    return Response(content="Forbidden", status_code=403)


@router.post("/webhook")
async def receive_message(request: Request):
    """
    Receives incoming WhatsApp messages.
    If image/video → run detection → send result back.
    """
    body = await request.json()

    try:
        entry = body["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]

        # Skip if no messages
        if "messages" not in value:
            return {"status": "ok"}

        message = value["messages"][0]
        from_number = message["from"]
        msg_type = message["type"]

        logger.info("📩 Message from %s | type: %s", from_number, msg_type)

        if msg_type == "text":
            send_message(
                from_number,
                "👋 *Welcome to DeepfakeDetect!*\n\n"
                "📸 Send me an *image* or 🎥 *video* of a face\n"
                "and I will tell you if it's *REAL or FAKE!*\n\n"
                "🤖 _Powered by Fine-Tuned ResNet18 + Grad-CAM_"
            )

        elif msg_type in ("image", "video"):
            # Tell user we are processing
            send_message(from_number, "⏳ Analysing your media... please wait a moment.")

            # Download the media
            media_id = message[msg_type]["id"]
            file_bytes, mime_type = download_media(media_id)

            # Run deepfake detection
            if msg_type == "image":
                result = await analyse_image(file_bytes)
            else:
                result = await analyse_video(file_bytes)

            # Send result back
            result_text = format_result(result)
            send_message(from_number, result_text)

        else:
            send_message(
                from_number,
                "⚠️ Please send an *image* or *video* file only.\n"
                "Other file types are not supported."
            )

    except Exception as e:
        logger.exception("Error processing message: %s", e)

    # Always return 200 to WhatsApp
    return {"status": "ok"}


def download_media(media_id: str) -> tuple[bytes, str]:
    """
    Download media file from WhatsApp servers.
    """
    headers = {"Authorization": f"Bearer {WHATSAPP_TOKEN}"}

    # Step 1 — Get media URL
    url = f"https://graph.facebook.com/v18.0/{media_id}"
    response = requests.get(url, headers=headers)
    data = response.json()

    media_url = data["url"]
    mime_type = data.get("mime_type", "image/jpeg")

    # Step 2 — Download actual file bytes
    file_response = requests.get(media_url, headers=headers)
    return file_response.content, mime_type


def send_message(to_number: str, message: str):
    """
    Send a text message back to user on WhatsApp.
    """
    url = f"https://graph.facebook.com/v18.0/{WHATSAPP_PHONE_ID}/messages"

    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to_number,
        "type": "text",
        "text": {"body": message}
    }

    response = requests.post(url, headers=headers, json=payload)
    logger.info("📤 Message sent | status: %s", response.status_code)


def format_result(result) -> str:
    """
    Format detection result into a clean WhatsApp message.
    """
    fake_pct = round(result.confidence * 100, 1)
    real_pct = round(result.confidence_real * 100, 1)

    if result.prediction == "FAKE":
        verdict    = "🚨 *DEEPFAKE DETECTED*"
        confidence = f"🔴 Fake Confidence: *{fake_pct}%*"
        bar        = "🟥🟥🟥🟥🟥" if fake_pct > 80 else "🟥🟥🟥⬜⬜"
    else:
        verdict    = "✅ *LOOKS REAL / AUTHENTIC*"
        confidence = f"🟢 Real Confidence: *{real_pct}%*"
        bar        = "🟩🟩🟩🟩🟩" if real_pct > 80 else "🟩🟩🟩⬜⬜"

    frames_line = ""
    if result.media_type == "video":
        frames_line = f"\n🎬 Frames Analysed: *{len(result.frame_results)}*"

    # Top explanation items
    explanation_lines = ""
    if result.prediction == "FAKE" and result.explanation_items:
        explanation_lines = "\n\n⚠️ *Reasons Detected:*\n"
        for item in result.explanation_items[:3]:  # show top 3 only
            explanation_lines += f"• {item.rule}\n"

    return (
        f"{verdict}\n"
        f"{bar}\n\n"
        f"{confidence}\n"
        f"📊 Media Type: *{result.media_type.upper()}*"
        f"{frames_line}"
        f"{explanation_lines}\n\n"
        f"📝 *Analysis:*\n{result.explanation_text}\n\n"
        f"_🤖 Powered by Fine-Tuned ResNet18 + Grad-CAM_"
    )