# HOH Bot – MVP v0.6 (Render + Twilio + Google Sheets)

Goal (today):
1) Send WhatsApp template populated from Google Sheets.
2) Receive vendor replies, extract arrival time (Heb/Eng), disambiguate 02:00 vs 14:00.
3) Write the final arrival time back to `Events!F:G` and log every message in `Messages`.

## Google Sheets
Create a spreadsheet with two tabs and exact headers:

**Tab: `Events`**
```
EventID | Date(YYYY-MM-DD) | ShowTime(HH:MM) | SupplierName | SupplierPhone | ArrivalTime | ArrivalConfidence | Status
```

**Tab: `Messages`**
```
WhenISO | Direction | From | To | Body | MatchedEventID | ParsedArrival
```

## Environment (Render)
Set env vars:
```
TWILIO_ACCOUNT_SID=...
TWILIO_AUTH_TOKEN=...
TWILIO_WHATSAPP_NUMBER=whatsapp:+1XXXXXXXXXX
GOOGLE_SERVICE_ACCOUNT_JSON=<full JSON of your service account>
GSHEET_NAME=HOH Events
OPENAI_API_KEY=<optional>
BASE_URL=https://<your-render-app>.onrender.com
```

## Twilio
1. Approve a WhatsApp **Template** with variables {1..4} like:
   `היי {1}, מתי תיכנסו להקמות? המופע ב‑{2} בשעה {3}. (מס׳ אירוע {4})`
2. Put its **Content SID** into `twilio_client.py -> TPL_SID_DEFAULT`.
3. Webhook (WhatsApp sandbox/number): `POST https://<BASE_URL>/twilio/webhook`

## Deploy on Render
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn app:app --host 0.0.0.0 --port $PORT`
- Health: `GET /health`

## Using it
- Fill `Events` rows; set `Status=PENDING_SEND`.
- `POST /send/pending` will send the template.
- Incoming WhatsApp replies are parsed and written back to `ArrivalTime`.
