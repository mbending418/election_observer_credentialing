"""
field_locations.py

This file contains Pydantic Data Models Representing the Locations of different Fields on Forms.
Specifically these forms are generally for sending notice and credentialing for "Official Poll Observers"

We are in particular using the 210 series of forms can be found on the Ohio SOS website here:
    https://www.ohiosos.gov/elections/elections-administration/forms-and-petitions

How to use:
Each form should have its own configs present in: /resources/form_configs

To load a config just load the JSON file and use the ** operator to initialize the Data Model:
    with open("/resources/form_configs/215-b.json") as jf:
        json_data = json.load(jf)
        Form215B = ObserverFormBLocations(**json_data)

Specifying New Form Configs:
If you have a new form you want to add configs for, copy a similar form and fill out the appropriate fields.
The object definitions below are the official specifications for what should be in the configs

More Details:

The Models ending in *Field represent sections of the Form

The Models ending in *Form represent the full Form

Since all the Form A forms (214-A, 215-A, etc.) are fairly similar (as are all the Form B forms);
A single object 'ObserverFormALocations' is used for all Form As, and
A single object 'ObserverFormBLocations' is used for all Form Bs

Each Form Data Model has a special Attribute "form_name" which specifies the name of the form

Each other Attribute represents where on the page a particular Field is located

    Text Locations are represented by a 'tuple' containing a pair of 'ints'

    Image Locations are represented by a 'tuple' containing four 'ints' representing the corners of the image

    A 'list' of tuples represents an indeterminate number of locations specified by that forms config file
"""

from pydantic import BaseModel, Field


# signature fields
class CentralCommitteeSignaturesField(BaseModel):
    """
    CentralCommitteeSignaturesField:
    Dataclass for locations of the Signature Block for Central Committee Chairperson/Secretary

    Attributes:
        check_box: (tuple[int, int]) Location of the checkbox indicating to use this block
        county_or_state_name: (tuple[int, int]) Location of the blank for "Name of County or State"
        party_name: (tuple[int, int]) Location of the blank for "Name of Political Party"
        chairperson_signature: (tuple[int, int, int, int]) Location of the blank for "Chairperson"
        secretary_signature: (tuple[int, int, int, int]) Location of the blank for "Secretary"
    """

    check_box: tuple[int, int]
    county_or_state_name: tuple[int, int]
    party_name: tuple[int, int]
    chairperson_signature: tuple[int, int, int, int]
    secretary_signature: tuple[int, int, int, int]


class CandidateSignaturesField(BaseModel):
    """
    CandidateSignatureField:
    Dataclass for locations of the Signature Block for Candidates

    Attributes:
        check_box: (tuple[int, int]) Location of the checkbox indicating to use this block
        candidate_signatures: (list[tuple[int, int, int, int]]) Location of the blanks for the Candidates' signatures
    """

    check_box: tuple[int, int]
    candidate_signatures: list[tuple[int, int, int, int]]


class BallotCommitteeSignaturesField(BaseModel):
    """
    BallotCommitteeSignaturesField:
    Dataclass for locations of the Signature Block for Ballot Committee

    Include EXACTLY one of:
        committee_signatures
        chair_signature

    Attributes:
        check_box: (tuple[int, int]) Location of the checkbox indicating to use this block
        committee_stance: (tuple[int, int]) Location of the blank for "Supporting" or "Opposing"
        committee_issue: (tuple[int, int]) Location of the blank for "Name of Ballot Issue"
        committee_name: (tuple[int, int]) Location of the blank for "Name of Committee if Applicable"
        committee_signatures: (None | list[tuple[int, int, int, int]]) Location of the blanks for the Committee Member signatures
        chair_signature: (None | tuple[int, int, int, int]) Location of the blank for "Chair Person" if applicable
    """

    check_box: tuple[int, int]
    committee_stance: tuple[int, int]
    committee_issue: tuple[int, int]
    committee_name: tuple[int, int]
    committee_signatures: None | list[tuple[int, int, int, int]] = Field(default=None)
    chair_signature: None | tuple[int, int, int, int] = Field(
        default=None
    )  # used only for 218A


class SingleCandidateSignatureField(BaseModel):
    """
    SingleCandidateSignatureField:
    Dataclass for locations of the Signature Block for a Single Candidate

    Attributes:
        check_box: (tuple[int, int]) Location of the checkbox indicating this block
        candidate_name: (tuple[int, int]) Location of the blank for the Candidate Name
        candidate_signature: (tuple[int, int, int, int]) Location of the blank for the Candidate Signature
    """

    check_box: tuple[int, int]
    candidate_name: tuple[int, int]
    candidate_signature: tuple[int, int, int, int]


# appointment fields for A Forms
class SpecifyAppointmentField(BaseModel):
    """
    SpecifyAppointmentField:
    (Form A)
    Dataclass for locations of the "Specify Appointment" Field

    Attributes:
        county: (tuple[int, int]) Location of the blank "Name of County"
        date_election: (tuple[int, int]) Location of the blank "Date of Election"
        name_of_contest: (None | tuple[int, int]) Location of the blank "Name of Contest"
    """

    county: tuple[int, int]
    date_election: tuple[int, int]
    name_of_contest: None | tuple[int, int] = Field(default=None)


class ObserverAppointeeField(BaseModel):
    """
    ObserverAppointeeField:
    (Form A)
    Dataclass for locations of the block with the information for an individual observer

    Attributes:
        name: (tuple[int, int]) Location of the blank "Name" (of observer)
        address_line_1: (tuple[int, int]) Location of the first blank "Address" (of observer)
        address_line_2: (tuple[int, int]) Location of the second blank "Address" (of observer)
        precinct_or_date_line_1: (None | tuple[int, int]) Location of the first blank for "Precinct(s)" or "Date(s)"
        precinct_or_date_line_2: (None | tuple[int, int]) Location of the second blank for "Precinct(s)" or "Date(s)"
        amendment_check_box: (None | tuple[int, int]) Location of the checkbox indicating "Substitution/Amendment"
    """

    name: tuple[int, int]
    address_line_1: tuple[int, int]
    address_line_2: tuple[int, int]
    precinct_or_date_line_1: None | tuple[int, int] = Field(default=None)
    precinct_or_date_line_2: None | tuple[int, int] = Field(default=None)
    amendment_check_box: None | tuple[int, int] = Field(default=None)


# authorization field for B Forms
class ObserverAuthorizationField(BaseModel):
    """
    ObserverAuthorizationField:
    (Form B)
    Dataclass for locations of the Fields authorizing the observer

    Attributes:
        name: (tuple[int, int]) Location of the blank "Name(s) of Observer(s)"
        county: (tuple[int, int]) Location of the blank "Name of County"
        precinct: (None | tuple[int, int]) Location of the blank "Name of Precinct"
        date_election: (tuple[int, int]) Location of the blank "Date of Election"
        name_of_contest: (None | tuple[int, int]) Location of the blank "Name of Contest"
    """

    name: tuple[int, int]
    county: tuple[int, int]
    precinct: None | tuple[int, int] = Field(default=None)
    date_election: tuple[int, int]
    name_of_contest: None | tuple[int, int] = Field(default=None)


# The Data Models for the different Forms:
class ObserverFormBase(BaseModel):
    """
    ObserverFormBase:
    Baseclass containing Fields common to all Forms

    Attributes:
        form_name: (str) name of form 'e.g. 215-b'. This should match the name of the PDF file.
        date_today: (tuple[int, int]) Location of the blank "Today's Date"
        central_committee_signature_field: (None | CentralCommitteeSignaturesField) The CentralCommitteeSignaturesField which indicates where the signatures in that block go
        candidate_signature_field: (None | CandidateSignaturesField) The CandidateSignaturesField which indicates where the signatures in that block go
        ballot_committee_signature_field: (None | BallotCommitteeSignaturesField) The BallotCommitteeSignaturesField which indicates where the signatures in that block go
    """

    form_name: str
    date_today: tuple[int, int]

    central_committee_signature_field: None | CentralCommitteeSignaturesField = Field(
        default=None
    )
    candidate_signature_field: None | CandidateSignaturesField = Field(default=None)
    ballot_committee_signature_field: None | BallotCommitteeSignaturesField = Field(
        default=None
    )
    single_candidate_signature_field: None | SingleCandidateSignatureField = Field(
        default=None
    )


# Form A
class ObserverFormALocations(ObserverFormBase):
    """
    ObserverFormALocations:
    Data Class for Locations on Type A Forms

    Attributes:
        form_name: (str) name of form 'e.g. 215-b'. This should match the name of the PDF file.
        date_today: (tuple[int, int]) Location of the blank "Today's Date"
        central_committee_signature_field: (None | CentralCommitteeSignaturesField) The CentralCommitteeSignaturesField which indicates where the signatures in that block go
        candidate_signature_field: (None | CandidateSignaturesField) The CandidateSignaturesField which indicates where the signatures in that block go
        ballot_committee_signature_field: (None | BallotCommitteeSignaturesField) The BallotCommitteeSignaturesField which indicates where the signatures in that block go
        specify_appointment: (SpecifyAppointment) Locations of the text for the Specify Appointment Field
        observer_appointees: (list[ObserverAppointeeField]): Locations of the text info for the individual Observers
    """

    specify_appointment: SpecifyAppointmentField
    observer_appointees: list[ObserverAppointeeField]


# Form B
class ObserverFormBLocations(ObserverFormBase):
    """
    ObserverFormBLocations:
    Data Class for Locations on Type B Forms

    Attributes:
        form_name: (str) name of form 'e.g. 215-b'. This should match the name of the PDF file.
        date_today: (tuple[int, int]) Location of the blank "Today's Date"
        central_committee_signature_field: (None | CentralCommitteeSignaturesField) The CentralCommitteeSignaturesField which indicates where the signatures in that block go
        candidate_signature_field: (None | CandidateSignaturesField) The CandidateSignaturesField which indicates where the signatures in that block go
        ballot_committee_signature_field: (None | BallotCommitteeSignaturesField): The BallotCommitteeSignaturesField which indicates where the signatures in that block go
        observer_authorization: (ObserverAuthorizationField): Locations of the text info for the Authorization Field
    """

    observer_authorization: ObserverAuthorizationField
