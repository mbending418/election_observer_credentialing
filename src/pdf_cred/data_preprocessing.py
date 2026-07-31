"""
data_preprocessing.py

functions and generators for parsing CSV files into data structures
and for otherwise presenting data in a useful format to the signing code
"""
import pandas as pd
from typing import Generator
from pdf_cred.datatypes.compound_records import FullFormRecord
from pdf_cred.datatypes.record_defintions import (
    ObserverRecord,
    ObserverPrecinctRecord,
    AppointmentRecord,
    SignatureRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
    BallotCommitteeSignatureRecord,
)

DATE_OF_ELECTION_DEFAULT = "11/03/2026"


def observer_data_generator(
    df: pd.DataFrame,
    signature_option_key: str,
    observer_name_key: str,
    observer_address_key: str,
    county_name_key: str,
    date_of_election: str = DATE_OF_ELECTION_DEFAULT,
    precinct_city_key: None | str = None,
    precinct_name_key: None | str = None,
    date_observation_key: None | str = None,
    date_observation_end_key: None | str = None,
    amended_key: None | str = None,
    name_of_contest_key: None | str = None,
    central_committee_signature_keys: None | tuple[str, str] = None,
    county_or_state_key: None | str = None,
    party_name_key: None | str = None,
    candidate_signature_keys: None | list[str] = None,
    ballot_committee_signature_keys: None | list[str] = None,
    stance_key: None | str = None,
    issue_key: None | str = None,
    committee_key: None | str = None,
) -> Generator[FullFormRecord, None, None]:
    """
    Parses a DataFrame representing observer data (usually loaded from CSV) and
    returns a generator that yields each row as an SignatureOption, ObserverRecord, AppointmentRecord and SignatureRecord

    Not every key will be used for everything. Any optional key left as None will not be used to build records.

    :param df: the DataFrame representing the observer data
    :param signature_option_key: the column name signifying which signature block to use
    :param observer_name_key: the column name for the name of the observer
    :param observer_address_key: the column name for the address of the observer
    :param county_name_key: the column name for the county the observer will be appointed to
    :param date_of_election: the date of the election (default: 11/03/2026)
    :param precinct_city_key: (optional) the column name for the city the precinct is in
    :param precinct_name_key: (optional) the column name for the name of the precinct
    :param date_observation_key: (optional) the column name for the date of the observation
    :param date_observation_end_key: (optional) the column name for the end date of the observation
        only include if date_observation_key is present
    :param amended_key: (optional) the column name for whether the fill the "Substitution/Amendment"
    :param name_of_contest_key: (optional) the column name for the name of the contest
    :param central_committee_signature_keys: the column names for location of the signature files
        first entry should be the party chair, second entry should be the secretary
    :param county_or_state_key: (required only if signature_option='central_committee')
        the column name for county or state of the appointing party
    :param party_name_key: (required only if signature_option='central_committee')
        the column name for the party name (presumably Democratic)
    :param candidate_signature_keys: the column names for location of the signature files
        for the candidates
    :param ballot_committee_signature_keys: the column names for location of the signature files
        for the members of the ballot committee
    :param stance_key: (required only if signature_option='ballot_committee')
        the column name for the stace of the ballot committee ("Supporting" or "Opposing")
    :param issue_key: (required only if signature_option='ballot_committee')
        the column name for the name of the Ballot Issue
    :param committee_key: (optional) the column name for the Name of the Ballot Committee
    :return:
    """

    for _, row in df.iterrows():

        # add precinct as precinct record if keys are present
        if precinct_city_key is not None and precinct_name_key is not None:
            precinct_record = ObserverPrecinctRecord(
                city=row[precinct_city_key], precincts=[row[precinct_name_key]]
            )
        else:
            precinct_record = None

        # date_observation should be None | str representing the date | Tuple[str,str] representing (start date,end date)
        if date_observation_key is not None and date_observation_end_key is not None:
            date_observation = (
                row[date_observation_key],
                row[date_observation_end_key],
            )
        elif date_observation_key is not None:
            date_observation = row[date_observation_key]
        else:
            date_observation = None

        # Create the Record for the Observer
        observer = ObserverRecord(
            name=row[observer_name_key],
            address=row[observer_address_key],
            precinct_records=None if precinct_record is None else [precinct_record],
            date_observation=date_observation,
            amended=None if amended_key is None else row[amended_key],
        )

        # Create the Record for the Appointment
        appointment = AppointmentRecord(
            county=row[county_name_key],
            date_election=date_of_election,
            name_of_contest=(
                None if name_of_contest_key is None else row[name_of_contest_key]
            ),
        )

        # Create the Record for the Signature Block
        signature_option = row[signature_option_key]
        if signature_option == "central_committee":
            if county_or_state_key is None:
                raise ValueError(
                    "ERROR: signature option 'central_committee' requires column 'county_or_state'"
                )
            if party_name_key is None:
                raise ValueError(
                    "ERROR: signature option 'central_committee' requires column 'party_name'"
                )
            if central_committee_signature_keys is None:
                raise ValueError(
                    "ERROR: signature option 'central_committee' requires column 'central_committee_signature_keys'"
                )
            signatures: SignatureRecord = CentralCommitteeSignaturesRecord(
                signatures=[
                    row[signature_key]
                    for signature_key in central_committee_signature_keys
                ],
                county_or_state_name=row[county_or_state_key],
                party_name=row[party_name_key],
            )
        elif signature_option == "candidates":
            if candidate_signature_keys is None:
                raise ValueError(
                    "ERROR: signature option 'candidates' requires column 'candidate_signature_keys'"
                )
            signatures = CandidateSignatureRecord(
                signatures=[
                    row[signature_key] for signature_key in candidate_signature_keys
                ]
            )
        elif signature_option == "ballot_committee":
            if stance_key is None:
                raise ValueError(
                    "ERROR: signature option 'ballot_committee' requires column 'stance'"
                )
            if issue_key is None:
                raise ValueError(
                    "ERROR: signature option 'ballot_committee' requires column 'issue'"
                )
            if ballot_committee_signature_keys is None:
                raise ValueError(
                    "ERROR: signature option 'ballot_committee' requires column 'ballot_committee_signature_keys'"
                )
            signatures = BallotCommitteeSignatureRecord(
                signatures=[
                    row[signature_key]
                    for signature_key in ballot_committee_signature_keys
                ],
                stance=row[stance_key],
                issue=row[issue_key],
                committee=None if committee_key is None else row[committee_key],
            )
        else:
            raise ValueError(
                f"ERROR: unknown signature option detected: {signature_option}"
            )
        record = FullFormRecord(
            signature_option=signature_option,
            appointment=appointment,
            signatures=signatures,
            observers=[observer]
        )
        yield record
