"""
compound_records.py

File for Pydantic Data Models that contain one or more Records
Typically these records are from "pdf_cred/datatypes/record_definitions"

These are essentially just a collection of records
"""

from pydantic import BaseModel
from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.datatypes.record_defintions import (
    AppointmentRecord,
    SignatureRecord,
    ObserverRecord,
)


class FormRecord(BaseModel):
    """
    FormRecord
    This is an object storing all the information for a
    single Notice (Form A) or Certificate (Form B) Form
    can also be used to store all the info for a particular observer
    so that information can be collected and put into the appropriate FormRecord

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
