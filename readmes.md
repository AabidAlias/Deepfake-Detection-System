cd C:\Users\aabid ali\Downloads\ngrok
ngrok http 8000
```

---

## Every Time — Things You MUST Change

### 🔴 Change 1 — Access Token (expires every 24 hours)

**Where to get new token:**
```
https://developers.facebook.com
→ Your App (DeepfakeDetect)
→ Use Cases
→ Customize (WhatsApp)
→ API Setup
→ Click "Generate access token"
→ Copy it
```

**Where to paste it:**
```
File: backend/app/routes/whatsapp.py
Line: WHATSAPP_TOKEN = "paste_new_token_here"
```

---

### 🔴 Change 2 — ngrok URL (changes every restart)

**Where to get new URL:**
```
After running: ngrok http 8000
Look for this line:
Forwarding  https://XXXXXX.ngrok-free.app → http://localhost:8000
Copy: https://XXXXXX.ngrok-free.app
```

**Where to paste it:**
```
https://developers.facebook.com
→ Your App (DeepfakeDetect)
→ Use Cases
→ Customize (WhatsApp)
→ Configuration
→ Callback URL field
→ Paste: https://XXXXXX.ngrok-free.app/whatsapp/webhook
→ Verify token: deepfakedetect123
→ Click "Verify and save"
```

---

## Things That NEVER Change

| Thing | Value | File |
|---|---|---|
| Phone Number ID | `10381240193817170` | `whatsapp.py` |
| Verify Token | `deepfakedetect123` | `whatsapp.py` |
| Backend Port | `8000` | — |
| Model Path | `models/model.pth` | `.env` |
| CORS Origins | `http://localhost:5173` | `.env` |

---

## Your Credentials (Save This!)
```
Phone Number ID:          10381240193817170
WhatsApp Business ID:     1554177998981580
Test Number (From):       +1 555 180 9905
Your Number (To):         +91 82101 54909
Verify Token:             deepfakedetect123
Meta Developer URL:       https://developers.facebook.com
```

---

## Full Daily Checklist
```
□ 1. Open VS Code
□ 2. Terminal 1 → Start backend
□ 3. Terminal 2 → Start ngrok → copy new URL
□ 4. Go to Meta Dashboard → generate new token
□ 5. Paste new token in whatsapp.py
□ 6. Go to Meta Dashboard → Configuration
□ 7. Paste new ngrok URL + /whatsapp/webhook
□ 8. Click Verify and Save
□ 9. Test on WhatsApp → send image to +1 555 180 9905
□ 10. Check VS Code terminal for results
```

---

## To Avoid Daily Token Change (One Time Setup)

Create a permanent token so it never expires:
```
https://developers.facebook.com
→ DeepfakeDetect App
→ Configuration (left sidebar)
→ Scroll down to "Permanent token"
→ Click "Learn how to create a permanent token"
→ Follow steps to create System User
```

---

## File Locations Quick Reference
```
backend/
├── app/
│   ├── routes/
│   │   └── whatsapp.py     ← 🔴 Update WHATSAPP_TOKEN daily
│   ├── services/
│   │   └── model_service.py
│   └── main.py
├── models/
│   └── model.pth           ← your trained model weights
├── .env                    ← MODEL_PATH setting
└── requirements.txt