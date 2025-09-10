import json
import gspread
from dataclasses import dataclass
from datetime import datetime
from typing import Any
from config import settings

@dataclass
class EventRow:
    row_index: int
    event_id: str
    date_str: str
    show_time_str: str
    supplier_name: str
    supplier_phone: str
    arrival_time_str: str | None
    status: str | None

class SheetClient:
    def __init__(self) -> None:
        sa_info = json.loads(settings.GOOGLE_SERVICE_ACCOUNT_JSON)
        gc = gspread.service_account_from_dict(sa_info)
        self.sh = gc.open(settings.GSHEET_NAME)
        self.events = self.sh.worksheet('Events')
        self.messages = self.sh.worksheet('Messages')

    # Schema:
    # Events headers: [EventID, Date(YYYY-MM-DD), ShowTime(HH:MM), SupplierName, SupplierPhone, ArrivalTime, ArrivalConfidence, Status]
    # Messages headers: [WhenISO, Direction, From, To, Body, MatchedEventID, ParsedArrival]

    def find_event_by_phone(self, phone_e164: str) -> EventRow | None:
        data = self.events.get_all_records()
        for i, r in enumerate(data, start=2):  # row 1 = headers
            if str(r.get('SupplierPhone', '')).strip() == phone_e164:
                return EventRow(
                    row_index=i,
                    event_id=str(r.get('EventID', '')).strip(),
                    date_str=str(r.get('Date(YYYY-MM-DD)', '')).strip(),
                    show_time_str=str(r.get('ShowTime(HH:MM)', '')).strip(),
                    supplier_name=str(r.get('SupplierName', '')).strip(),
                    supplier_phone=str(r.get('SupplierPhone', '')).strip(),
                    arrival_time_str=str(r.get('ArrivalTime', '')).strip() or None,
                    status=str(r.get('Status', '')).strip() or None,
                )
        return None

    def write_arrival(self, row_index: int, arrival_time: str, confidence: float, status: str = 'ARRIVAL_CONFIRMED') -> None:
        self.events.update_acell(f'F{row_index}', arrival_time)           # ArrivalTime
        self.events.update_acell(f'G{row_index}', f'{confidence:.2f}')   # ArrivalConfidence
        self.events.update_acell(f'H{row_index}', status)                 # Status

    def log_message(self, when_iso: str, direction: str, from_n: str, to_n: str, body: str, event_id: str | None, parsed: str | None) -> None:
        self.messages.append_row([when_iso, direction, from_n, to_n, body, event_id or '', parsed or ''])

    def iter_sendable_rows(self) -> list[EventRow]:
        data = self.events.get_all_records()
        res: list[EventRow] = []
        for i, r in enumerate(data, start=2):
            if str(r.get('Status', '')).strip() in ('', 'PENDING_SEND'):
                res.append(EventRow(
                    row_index=i,
                    event_id=str(r.get('EventID', '')).strip(),
                    date_str=str(r.get('Date(YYYY-MM-DD)', '')).strip(),
                    show_time_str=str(r.get('ShowTime(HH:MM)', '')).strip(),
                    supplier_name=str(r.get('SupplierName', '')).strip(),
                    supplier_phone=str(r.get('SupplierPhone', '')).strip(),
                    arrival_time_str=str(r.get('ArrivalTime', '')).strip() or None,
                    status=str(r.get('Status', '')).strip() or None,
                ))
        return res
