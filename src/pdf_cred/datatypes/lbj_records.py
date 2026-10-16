import os
import json
from pydantic import BaseModel, Field
from typing import Self, Literal, Generator
from typing import Self, Literal, Generator
import pandas as pd
import datetime

from pdf_cred.utils.path import path_utils
from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.datatypes.record_definitions import (
    ObserverPrecinctRecord,
    ObserverRecord,
    AppointmentRecord,
    SignatureRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
    BallotCommitteeSignatureRecord,
    SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.compound_records import FormRecord


def get_precinct_code(precinct_string: str) -> str:
    return precinct_string.split("(")[1].split(")")[0]


class LBJObserverRecord(BaseModel):
    van_id: None | int = Field(default=None)
    first_name: str
    last_name: str
    address: str
    assignment_county: str
    precincts: None | list[str] = Field(default=None)
    date_field: datetime.date | None = Field(default=None)
    date_field_end: datetime.date | None = Field(default=None)
    email: None | str = Field(default=None)
    cred_auth: SIGN_OPTIONS | Literal["state_party"]
    amended: bool = Field(default=False)
    name_of_contest: None | str = Field(default=None)
    signature_config: None | str = Field(default=None)

    def create_form_record(self) -> FormRecord:
        signature_option: SIGN_OPTIONS = (
            "central_committee" if self.cred_auth == "state_party" else self.cred_auth
        )
        if self.cred_auth == "state_party":
            signatures: SignatureRecord = CentralCommitteeSignaturesRecord(
                signatures=["State/State.chair.png", "State/State.secretary.png"],
                county_or_state_name="Ohio",
                party_name="Democratic",
            )
        elif self.cred_auth == "central_committee":
            signatures = CentralCommitteeSignaturesRecord(
                signatures=[
                    f"{self.assignment_county}/{self.assignment_county}.chair.png",
                    f"{self.assignment_county}/{self.assignment_county}.secretary.png",
                ],
                county_or_state_name=self.assignment_county,
                party_name="Democratic",
            )
        elif self.cred_auth == "candidates":
            if self.signature_config is None:
                raise ValueError(
                    f"'signature_config' is required for cred_auth='{self.cred_auth}'"
                )
            with open(self.signature_config, "r") as jf:
                signatures = CandidateSignatureRecord(**json.load(jf))
        elif self.cred_auth == "ballot_committee":
            if self.signature_config is None:
                raise ValueError(
                    f"'signature_config' is required for cred_auth='{self.cred_auth}'"
                )
            with open(self.signature_config, "r") as jf:
                signatures = BallotCommitteeSignatureRecord(**json.load(jf))
        elif self.cred_auth == "single_candidate":
            if self.signature_config is None:
                raise ValueError(
                    f"'signature_config' is required for cred_auth='{self.cred_auth}'"
                )
            with open(self.signature_config, "r") as jf:
                signatures = SingleCandidateSignatureRecord(**json.load(jf))
        else:
            raise ValueError(f"Unknown Credential Authority: {self.cred_auth}")

        appointment = AppointmentRecord(
            county=self.assignment_county, name_of_contest=self.name_of_contest
        )
        if self.precincts is None:
            precincts = []
        else:
            precincts = [
                "all" if p == "all" else get_precinct_code(p) for p in self.precincts
            ]
        precinct = ObserverPrecinctRecord(city="", precincts=precincts)
        if self.date_field is None:
            date_observation: None | str | tuple[str, str] = None
        elif self.date_field_end is None:
            date_observation = self.date_field.strftime("%m/%d/%Y")
        else:
            date_observation = self.date_field.strftime(
                "%m/%d/%Y"
            ), self.date_field_end.strftime("%m/%d/%Y")
        observer = ObserverRecord(
            name=f"{self.first_name} {self.last_name}",
            address=self.address,
            precinct_records=[precinct],
            date_observation=date_observation,
            amended=self.amended,
            email=self.email,
        )
        form_record = FormRecord(
            signature_option=signature_option,
            appointment=appointment,
            signatures=signatures,
            observers=[observer],
        )
        return form_record

    @classmethod
    def load_lbj_export(cls, csv_file: str, signatures_folder: str) -> list[Self]:
        df = pd.read_csv(csv_file)
        records: list[Self] = []
        for _, row in df.iterrows():
            row = row.replace({float("NaN"): None})  # type: ignore
            cred_auth = row["Credential Authority"]
            if cred_auth == "candidates":
                signature_config = path_utils.get_signature_file(
                    os.path.join(signatures_folder, "candidates.json")
                )
                if not os.path.isfile(signature_config):
                    raise FileNotFoundError(
                        f"Credential Authority = 'candidates' requires a 'candidates.json' file. File not found at: {signature_config}"
                    )
            elif cred_auth == "ballot_committee":
                signature_config = path_utils.get_signature_file(
                    os.path.join(signatures_folder, "ballot_committee.json")
                )
                if not os.path.isfile(signature_config):
                    raise FileNotFoundError(
                        f"Credential Authority = 'ballot_committee' requires a 'ballot_committee.json' file. File not found at: {signature_config}"
                    )
            elif cred_auth == "single_candidate":
                signature_config = path_utils.get_signature_file(
                    os.path.join(signatures_folder, "single_candidate.json")
                )
                if not os.path.isfile(signature_config):
                    raise FileNotFoundError(
                        f"Credential Authority = 'single_candidate' requires a 'single_candidate.json' file. File not found at: {signature_config}"
                    )
            else:
                signature_config = None
            if row.get("Date") is None:
                date_field = None
            else:
                date_field = datetime.datetime.strptime(row["Date"], "%m/%d/%Y").date()
            if row.get("Date End") is None:
                date_field_end = None
            else:
                date_field_end = datetime.datetime.strptime(
                    row["Date End"], "%m/%d/%Y"
                ).date()
            record = cls(
                van_id=row.get("VAN ID"),
                first_name=row["First Name"],
                last_name=row["Last Name"],
                address=row["Address"],
                assignment_county=row["Assignment County"],
                precincts=(
                    None if row.get("Precinct") is None else row["Precinct"].split(",")
                ),
                date_field=date_field,
                date_field_end=date_field_end,
                email=row.get("Email"),
                cred_auth=cred_auth,
                amended=False if row.get("Amended") is None else row["Amended"],
                name_of_contest=(row.get("Name of Contest")),
                signature_config=signature_config,
            )
            records.append(record)
        return records

    @classmethod
    def form_generator_from_csv(
        cls, csv_file: str, signatures_folder: str
    ) -> Generator[FormRecord, None, None]:
        for record in cls.load_lbj_export(csv_file, signatures_folder):
            yield record.create_form_record()
