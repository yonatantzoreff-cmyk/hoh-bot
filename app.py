from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from datetime import datetime
import phonenumbers
from config import settings
from sheets import SheetClient
from twilio_client import TwilioHelper
from nlp import parse_best_time

app = FastAPI()
sc = SheetClient()
th = TwilioHelper()

@app.get('/health')
def health():
    return {'ok': True}

@app.post('/send/pending')
def send_pending():
    sent = []
    for row in sc.iter_sendable_rows():
        try:
            to = normalise_phone(row.supplier_phone)
            sid = th.send_arrival_template(to, row.supplier_name, row.date_str, row.show_time_str, row.event_id)
            sc.events.update_acell(f'H{row.row_index}', 'SENT')
            sent.append({'row': row.row_index, 'sid': sid})
        except Exception as e:
            sc.events.update_acell(f'H{row.row_index}', f'ERROR: {e}')
    return {'sent': sent}

@app.post('/twilio/webhook', response_class=PlainTextResponse)
async def twilio_webhook(request: Request):
    form = await request.form()
    from_raw = str(form.get('From', ''))
    to_raw = str(form.get('To', ''))
    body = str(form.get('Body', ''))

    when_iso = datetime.utcnow().isoformat()

    from_phone = from_raw.replace('whatsapp:', '')
    to_phone = to_raw.replace('whatsapp:', '')

    sc.log_message(when_iso, 'IN', from_phone, to_phone, body, None, None)

    event = sc.find_event_by_phone(from_phone)
    if not event:
        return 'OK'

    try:
        show_dt = datetime.strptime(f"{event.date_str} {event.show_time_str}", "%Y-%m-%d %H:%M")
    except Exception:
        show_dt = datetime.utcnow()

    arrival, conf = parse_best_time(body, show_dt)

    sc.log_message(when_iso, 'IN', from_phone, to_phone, body, event.event_id, arrival)

    if arrival:
        sc.write_arrival(event.row_index, arrival, conf)
        # Optional: send confirmation back

    return 'OK'

def normalise_phone(num: str) -> str:
    num = num.replace('whatsapp:', '')
    parsed = phonenumbers.parse(num, 'IL')
    return f"+{parsed.country_code}{parsed.national_number}"
