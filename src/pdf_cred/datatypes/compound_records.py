"""
compound_records.py

File for Pydantic Data Models that contain one or more Records
Typically these records crom from pdf_cred/datatypes/record_definitions

These are essentially just a collection of records
"""

from pydantic import BaseModel
from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.datatypes.record_defintions import (
    AppointmentRecord,
    SignatureRecord,
    ObserverRecord,
)


class ObserverNoticeRecord(BaseModel):
    """
    ObserverNoticeRecord
    This is an object storing all the information for a
    single "Notice of Appointment" Form (one of the Form A series)

    signature_options (SIGN_OPTIONS): which type of signature block to use
    appointment (APPOINTMENT_RECORDS): The record of the Appointment
    signatures (SIGNATURE_RECORDS): The record of which Signatures to use and if applicable
                                    information about the appointing authority
    observers (list[ObserverRecord]): list of records of the different observers for the form
    """
    signature_option: SIGN_OPTIONS
    appointment: AppointmentRecord
    signatures: SignatureRecord
    observers: list[ObserverRecord]
