"""
compound_records.py

File for Pydantic Data Models that contain one or more Records

Typically, these records are from "pdf_cred/datatypes/record_definitions"

These are essentially just a collection of records
"""

import os
import json
from pydantic import BaseModel, Field

from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.datatypes.record_definitions import (
    AppointmentRecord,
    SignatureRecord,
    ObserverRecord,
    CentralCommitteeSignaturesRecord,
    SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.config_specs import FormLineLengthSpec
from pdf_cred.utils.path import path_utils


class LineLengthExceededError(ValueError):
    pass


class FormRecord(BaseModel):
    """
    FormRecord:
    This is an object storing all the information for a
    single Notice (Form A) or Certificate (Form B) Form

    Can also be used to store all the info for a particular observer
    so that information can be collected and put into the appropriate FormRecord

    Attributes:
        signature_option: (SIGN_OPTIONS) which type of signature block to use
        appointment: (AppointmentRecord) The record of the Appointment
        signatures: (SignatureRecord) The record of which Signatures to use and if applicable information about the appointing authority
        observers: (List[ObserverRecord]) list of records of the different observers for the form
    """

    signature_option: SIGN_OPTIONS
    appointment: AppointmentRecord
    signatures: SignatureRecord
    observers: list[ObserverRecord]

    def validate_line_length(self, config: str = "default.json"):
        """
        checks all the fields of the FormRecord to see if any of them are too long
        throws a LineLengthExceededError if a field is too long with a message indicating which field

        :param config: the config file in 'line_length_configs' indicating how long each line is
        :return:
        """
        with open(os.path.join(path_utils.get_line_length_config(config)), "r") as jf:
            spec = FormLineLengthSpec(**json.load(jf))

        # check signature block
        if self.signature_option == "central_committee":
            if not isinstance(self.signatures, CentralCommitteeSignaturesRecord):
                raise TypeError(
                    f"Cannot use option 'central_committee'. signatures field needs to be of type CentralCommitteeSignaturesRecord not: {type(self.signatures)}"
                )
            if len(self.signatures.county_or_state_name) > spec.state_or_county:
                raise LineLengthExceededError(
                    f"county_or_state_name is too long: actual='{self.signatures.county_or_state_name}', expected len<={spec.state_or_county}"
                )
            if len(self.signatures.party_name) > spec.political_party:
                raise LineLengthExceededError(
                    f"party_name is too long: actual='{self.signatures.party_name}', expected len<={spec.political_party}"
                )

        if self.signature_option == "single_candidate":
            if not isinstance(self.signatures, SingleCandidateSignatureRecord):
                raise TypeError(
                    f"Cannot use option 'single_candidate'. signatures field needs to be of type SingleCandidateSignatureRecord not: {type(self.signatures)}"
                )
            if len(self.signatures.candidate_name) > spec.candidate_name:
                raise LineLengthExceededError(
                    f"candidate_name is too long: actual='{self.signatures.candidate_name}', expected len<={spec.candidate_name}"
                )

        # check appointment info
        if len(self.appointment.county) > spec.county:
            raise TypeError(
                f"county is too long: actual='{self.appointment.county}', expected len<={spec.county}"
            )
        if (self.appointment.date_election is not None) and (
            len(self.appointment.date_election) > spec.date_of_election
        ):
            raise LineLengthExceededError(
                f"date_election is too long: actual='{self.appointment.date_election}', expected len<={spec.date_of_election}"
            )
        if (
            0
            if self.appointment.name_of_contest is None
            else len(self.appointment.name_of_contest)
        ) > spec.name_of_contest:
            raise LineLengthExceededError(
                f"name_of_contest is too long: actual='{self.appointment.name_of_contest}', expected len<={spec.name_of_contest}"
            )

        # check observer info
        for observer in self.observers:
            if len(observer.name) > spec.name_of_observer:
                raise LineLengthExceededError(
                    f"observer name is too long: actual='{observer.name}', expected len<={spec.name_of_observer}"
                )
            if observer.address is None:
                pass
            elif isinstance(observer.address, str):
                if len(observer.address) > spec.address_of_observer_line_2:
                    raise LineLengthExceededError(
                        f"observer address for '{observer.name}' is too long: actual='{observer.address}', expected len<={spec.address_of_observer_line_2}"
                    )
            elif isinstance(observer.address, tuple):
                if len(observer.address[0]) > spec.address_of_observer_line_1:
                    raise LineLengthExceededError(
                        f"observer address line 1 for '{observer.name}' is too long: actual='{observer.address[0]}', expected len<={spec.address_of_observer_line_1}"
                    )
                if len(observer.address[1]) > spec.address_of_observer_line_2:
                    raise LineLengthExceededError(
                        f"observer address line 2 for '{observer.name}' is too long: actual='{observer.address[1]}', expected len<={spec.address_of_observer_line_2}"
                    )
            for precinct_record in (
                [] if observer.precinct_records is None else observer.precinct_records
            ):
                if len(precinct_record.city) > spec.precinct_city:
                    raise LineLengthExceededError(
                        f"city name in precinct record for '{observer.name}' is too long: actual='{precinct_record.city}', expected len<={spec.precinct_city}"
                    )
                for precinct in precinct_record.precincts:
                    if len(precinct) > spec.precinct_name:
                        raise LineLengthExceededError(
                            f"precinct code in '{precinct_record.city}' in precinct record for '{observer.name}' is too long: actual='{precinct}', expected len<={spec.precinct_name}"
                        )
            if isinstance(observer.date_observation, str):
                if len(observer.date_observation) > spec.date_of_appointment:
                    raise LineLengthExceededError(
                        f"date observation for '{observer.name}' is too long: actual='{observer.date_observation}', expected len<={spec.date_of_appointment}"
                    )
            if isinstance(observer.date_observation, tuple):
                if len(observer.date_observation[0]) > spec.date_of_appointment:
                    raise LineLengthExceededError(
                        f"start date observation for '{observer.name}' is too long: actual='{observer.date_observation[0]}', expected len<={spec.date_of_appointment}"
                    )
                if len(observer.date_observation[1]) > spec.date_of_appointment:
                    raise LineLengthExceededError(
                        f"end date observation for '{observer.name}' is too long: actual='{observer.date_observation[1]}', expected len<={spec.date_of_appointment}"
                    )


class FormManifest(BaseModel):
    """
    FormManifest
    manifest of the generated PDF Form

    Attributes:
        pdf_location: (str | List[str]) location of the pdf_file or pdf_files
        form_name: (str) name of the form (e.g. "214-a")
        email: (str | list[str]) optionally, the email address(s) to email the form to
        form_record: (FormRecord) the FormRecord used to generate this form
    """

    pdf_location: str | list[str]
    form_name: str
    email: None | str | list[str] = Field(default=None)
    form_record: FormRecord
