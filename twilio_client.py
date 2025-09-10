from twilio.rest import Client
from config import settings

TPL_SID_DEFAULT = 'YOUR_TEMPLATE_SID'  # set to your approved Content SID

class TwilioHelper:
    def __init__(self) -> None:
        self.client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

    def send_arrival_template(self, to_e164: str, supplier_name: str, date_str: str, show_time: str, event_id: str) -> str:
        # WhatsApp Template with variables {1..4}
        # Example Hebrew template:
        # "היי {1}, מתי תיכנסו להקמות? המופע ב‑{2} בשעה {3}. (מס׳ אירוע {4})"
        msg = self.client.messages.create(
            to=f'whatsapp:{to_e164.replace("whatsapp:", "")}',
            from_=settings.TWILIO_WHATSAPP_NUMBER,
            content_sid=TPL_SID_DEFAULT,
            content_variables={
                "1": supplier_name,
                "2": date_str,
                "3": show_time,
                "4": event_id,
            }
        )
        return msg.sid
