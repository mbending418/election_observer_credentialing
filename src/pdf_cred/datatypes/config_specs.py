"""
config_specs.py

File for Data Models which load Config Specification Files
"""

from pydantic import BaseModel, Field


class ObserverCSVSpec(BaseModel):
    """
    ObserverCSVSpec:
    A Pydantic model for a Spec indicating how to parse an Observer CSV file
    This object is loadable from JSON from config files found in /resources/csv_configs

    Each field of this object specifies the "key" or "column name" for
    some column of the CSV File that needs to be parsed into a FormRecord

    Not every key will be used for everything
    Any optional key left as None will not eventually be used to build records

    There is a special field "date_of_election" representing the date of the election

    Attributes:
        date_of_election: the date of the election (default: 11/03/2026)
        signature_option_key: the column name signifying which signature block to use
        observer_name_key: the column name for the name of the observer
        observer_address_key: the column name(s) for the address of the observer
        county_name_key: the column name for the county the observer will be appointed to
        precinct_city_key: (optional) the column name for the city the precinct is in
        precinct_name_key: (optional) the column name for the name of the precinct
        date_observation_key: (optional) the column name for the date of the observation
        date_observation_end_key: (optional) the column name for the end date of the observation only include if date_observation_key is present
        amended_key: (optional) the column name for whether the fill the "Substitution/Amendment"
        name_of_contest_key: (optional) the column name for the name of the contest
        central_committee_signature_keys: the column names for location of the signature files first entry should be the party chair, second entry should be the secretary
        county_or_state_key: (required only if signature_option='central_committee') the column name for county or state of the appointing party
        party_name_key: (required only if signature_option='central_committee') the column name for the party name (presumably Democratic)
        candidate_signature_keys: the column names for location of the signature files for the candidates
        ballot_committee_signature_keys: the column names for location of the signature files for the members of the ballot committee
        ballot_committee_chair_signature_key: (required only if signature_option='ballot_committee' for Form 218A) the column name for the Chairperson of the Ballot Committee
        stance_key: (required only if signature_option='ballot_committee') the column name for the stace of the ballot committee ("Supporting" or "Opposing")
        issue_key: (required only if signature_option='ballot_committee') the column name for the name of the Ballot Issue
        committee_key: (optional) the column name for the Name of the Ballot Committee
        single_candidate_signature_key: (required only if signature_option='single_candidate') the column name for the signatures file for the candidate
        candidate_name_key: (required only if signature_option='single_candidate') the column name for the name of the candidate
        email_key: (optional) the column name for the email of the observer
    """

    date_of_election: None | str = Field(default=None)

    signature_option_key: str
    observer_name_key: str
    observer_address_key: str | tuple[str, str]
    county_name_key: str
    precinct_city_key: None | str = Field(default=None)
    precinct_name_key: None | str = Field(default=None)
    date_observation_key: None | str = Field(default=None)
    date_observation_end_key: None | str = Field(default=None)
    amended_key: None | str = Field(default=None)
    name_of_contest_key: None | str = Field(default=None)
    central_committee_signature_keys: None | tuple[str, str] = Field(default=None)
    county_or_state_key: None | str = Field(default=None)
    party_name_key: None | str = Field(default=None)
    candidate_signature_keys: None | list[str] = Field(default=None)
    ballot_committee_signature_keys: None | list[str] = Field(default=None)
    ballot_committee_chair_signature_key: None | str = Field(default=None)
    stance_key: None | str = Field(default=None)
    issue_key: None | str = Field(default=None)
    committee_key: None | str = Field(default=None)
    single_candidate_signature_key: None | str = Field(default=None)
    candidate_name_key: None | str = Field(default=None)
    email_key: None | str = Field(default=None)

    def get_used_keys(self) -> list[str]:
        """
        return a list of which column header keys are used
        :return: list of column header keys
        """
        non_keys = ["date_of_election"]
        values: list[str] = []
        for key in ObserverCSVSpec.model_fields.keys():
            if key in non_keys:
                continue
            value = getattr(self, key)
            if isinstance(value, str):
                values.append(value)
            elif isinstance(value, tuple) or isinstance(value, list):
                for entry in value:
                    values.append(entry)
            elif value is None:
                continue
            else:
                raise TypeError(
                    f"ERROR: Malformed CSV Spec. Fields can be of type 'str' or 'tuple[str, str]' or 'list[str]'. Got: {key}={type(value)}"
                )
        return values


class FormLineLengthSpec(BaseModel):
    """
    FormLineLengthSpec
    A Pydantic model for a Spec specifying the max lengths of various lines on the different forms.
    This object is loadable from JSON from config files found in /resources/line_length_configs

    This config is designed to help figure out if a given
    FormRecord's data will actually fit on the lines

    Attributes:
        state_or_county: length of "Name of County or State"
        political_party: length of "Political Party"
        candidate_name: length of "Candidate"
        county: length of "Name of County"
        date_of_election: length of "Date of Election"
        name_of_contest: length of "Name of Contest"
        name_of_observer: length of "Name"
        address_of_observer_line_1: length of "Address" line 1
        address_of_observer_line_2: length of "Address" line 2 (if present)
        date_of_appointment: length of "Date(s)"
        precinct_city: length of second line of "Precinct(s)"
        precinct_name: length of Precinct code (1A, 2B, e.t.c.)

        form215A_precinct_line: length of the Precinct line on Form215A
        form215B_precinct_line: length of the Precinct line on Form215B

    """

    # central committee signature box
    state_or_county: int
    political_party: int

    # single candidate signature box
    candidate_name: int

    # appointment info
    county: int
    date_of_election: int = Field(default=10)
    name_of_contest: int

    # observer info
    name_of_observer: int
    address_of_observer_line_1: int
    address_of_observer_line_2: int
    date_of_appointment: int = Field(default=10)
    precinct_city: int
    precinct_name: int = Field(default=2)

    # Form 215 specific lengths
    # these are used by the form_runner
    # to decide how many precincts to put on one line
    form215A_precinct_line: int
    form215B_precinct_line: int
