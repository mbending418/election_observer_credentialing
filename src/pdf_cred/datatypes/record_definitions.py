"""
record_definitions.py

This file contains Pydantic Data Models Representing the Data that should be put into Forms
or the manifest logs
"""

from typing import Literal

from pydantic import BaseModel, Field

DATE_OF_ELECTION_DEFAULT = "11/03/2026"


class ObserverPrecinctRecord(BaseModel):
    """
    ObserverPrecinctRecord
    Attributes:
        city: (str) the city the precinct(s) are in
        precincts: (list[str]) list of precincts in that city the observer will be observing at
    """

    city: str
    precincts: list[str]


class ObserverRecord(BaseModel):
    """
    ObserverRecord
    Attributes:
        name: (str) name of observer
        address: (None | str | tuple[str, str]) optional address of observer
        precinct_records: (None | list[ObserverPrecinctRecord]) optional precinct records detailing which cities/precincts the observer will be observing at
        date_observation: (None | str | tuple[str, str]) optionally which day/days the observer will be observing on just a string indicates one day a tuple of strings indicates start and stop dates
        amended: (None | bool) optionally whether to check the Substitution/Amendment checkbox
        email: (None | str) optionally the email address of the observer
    """

    name: str
    address: None | str | tuple[str, str] = Field(default=None)
    precinct_records: None | list[ObserverPrecinctRecord] = Field(default=None)
    date_observation: None | str | tuple[str, str] = Field(default=None)
    amended: None | bool = Field(default=None)
    email: None | str = Field(default=None)


class AppointmentRecord(BaseModel):
    """
    AppointmentRecord
    Attributes:
        county: (str) name of county to appoint the observer(s) to
        date_election: (str) date of the election (MM/DD/YYYY) [default = 11/03/2026]
        name_of_contest: (None | str) optional name of contest
    """

    county: str
    date_election: None | str = DATE_OF_ELECTION_DEFAULT
    name_of_contest: None | str = Field(default=None)


class SignatureRecord(BaseModel):
    """
    SignatureRecord
    Baseclass containing Signatures for the Signature Block
    Attributes:
        signatures: (list[str]): signatures for the Signature Block
    """

    signatures: list[str]


class CentralCommitteeSignaturesRecord(SignatureRecord):
    """
    CentralCommitteeSignaturesRecord
    Attributes:
        signatures: (list[str]) signatures for the President and Secretary of the party
        county_or_state_name: (str) name of appointing county or state
        party_name: (str) name of appointing party (e.g. Democratic)
    """

    county_or_state_name: str
    party_name: str


class CandidateSignatureRecord(SignatureRecord):
    """
    CandidateSignatureRecord
    Attributes:
        signatures: (list[str]) signatures of the candidates (at least 5)
    """

    pass


class BallotCommitteeSignatureRecord(SignatureRecord):
    """
    BallotCommitteeSignatureRecord
    Attributes:
        signatures: (list[str]) signatures of the ballot committee
        stance: (Literal["Supporting","Opposing"]) whether they support oppose the measure
        issue: (str) name of ballot issue
        committee: (None | str) name of committee (if applicable)
        chair_signature: (None | str) chair of committee (if needed)
    """

    stance: Literal["Supporting", "Opposing"]
    issue: str
    committee: None | str = Field(default=None)
    chair_signature: None | str = Field(default=None)  # only used for 218A


class SingleCandidateSignatureRecord(SignatureRecord):
    """
    SingleCandidateSignatureRecord
    Attributes:
        signatures: (list[str]) signature of the candidate (exactly 1)
        candidate_name: (str) name of candidate
    """

    candidate_name: str
