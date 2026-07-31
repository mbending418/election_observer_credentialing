from pydantic import BaseModel
from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.datatypes.record_defintions import (
    AppointmentRecord,
    SignatureRecord,
    ObserverRecord,
)


class ObserverNoticeRecord(BaseModel):
    signature_option: SIGN_OPTIONS
    appointment: AppointmentRecord
    signatures: SignatureRecord
    observers: list[ObserverRecord]
