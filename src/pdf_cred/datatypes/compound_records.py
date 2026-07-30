from pydantic import BaseModel

from pdf_cred.datatypes.record_defintions import (
    AppointmentRecord,
    SignatureRecord,
    ObserverRecord,
)


class ObserverNoticeRecord(BaseModel):
    appointment: AppointmentRecord
    signatures: SignatureRecord
    observers: list[ObserverRecord]
