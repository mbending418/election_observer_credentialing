"""
data_preprocessing.py

functions and generators for parsing CSV files into data structures
and for otherwise presenting data in a useful format to the signing code
"""

import traceback

import pandas as pd
from typing import Generator
from pydantic import ValidationError
from pdf_cred.utils.logging import log_error
from pdf_cred.datatypes.compound_records import FormRecord
from pdf_cred.datatypes.config_specs import ObserverCSVSpec
from pdf_cred.datatypes.record_definitions import (
    ObserverRecord,
    ObserverPrecinctRecord,
    AppointmentRecord,
    SignatureRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
    BallotCommitteeSignatureRecord,
    SingleCandidateSignatureRecord,
)


def observer_form_record_generator(
    df: pd.DataFrame,
    csv_spec: ObserverCSVSpec,
) -> Generator[FormRecord, None, None]:
    """
    Parses a DataFrame representing observer data (usually loaded from CSV) and
    returns a generator that yields each row as a FormRecord

    Not every key will be used for everything. Any optional key left as None will not be used to build records.

    :param df: the DataFrame representing the observer data
    :param csv_spec: the specification for how to parse the Observer CSV
    :return: FormRecord representing the Form information for One Observer
             (A Form of input to notice_record_generator())
    """

    for index, row in df.iterrows():
        try:
            row = row.replace({float("NaN"): None})  # type: ignore
            # add precinct as precinct record if keys are present
            if (
                csv_spec.precinct_city_key is not None
                and csv_spec.precinct_name_key is not None
                and row.get(csv_spec.precinct_city_key) is not None
                and row.get(csv_spec.precinct_name_key) is not None
            ):
                precinct_record = ObserverPrecinctRecord(
                    city=row[csv_spec.precinct_city_key],
                    precincts=[row[csv_spec.precinct_name_key]],
                )
            else:
                precinct_record = None

            # date_observation should be None | str representing the date | Tuple[str,str] representing (start date,end date)
            if (
                csv_spec.date_observation_key is not None
                and csv_spec.date_observation_end_key is not None
                and row.get(csv_spec.date_observation_key) is not None
                and row.get(csv_spec.date_observation_end_key) is not None
            ):
                date_observation = (
                    row[csv_spec.date_observation_key],
                    row[csv_spec.date_observation_end_key],
                )
            elif (
                csv_spec.date_observation_key is not None
                and row.get(csv_spec.date_observation_key) is not None
            ):
                date_observation = row[csv_spec.date_observation_key]
            else:
                date_observation = None

            # Create the Record for the Observer
            if isinstance(csv_spec.observer_address_key, str):
                observer = ObserverRecord(
                    name=row[csv_spec.observer_name_key],
                    address=row[csv_spec.observer_address_key],
                    precinct_records=(
                        None if precinct_record is None else [precinct_record]
                    ),
                    date_observation=date_observation,
                    amended=(
                        None
                        if csv_spec.amended_key is None
                        else row.get(csv_spec.amended_key)
                    ),
                    email=(
                        None
                        if csv_spec.email_key is None
                        else row.get(csv_spec.email_key)
                    ),
                )
            elif isinstance(csv_spec.observer_address_key, tuple):
                if (
                    csv_spec.observer_address_key[1] is None
                    or row.get(csv_spec.observer_address_key[1]) is None
                ):
                    address = row[csv_spec.observer_address_key[0]]
                else:
                    address = (
                        row[csv_spec.observer_address_key[0]],
                        row[csv_spec.observer_address_key[1]],
                    )
                observer = ObserverRecord(
                    name=row[csv_spec.observer_name_key],
                    address=address,
                    precinct_records=(
                        None if precinct_record is None else [precinct_record]
                    ),
                    date_observation=date_observation,
                    amended=(
                        None
                        if csv_spec.amended_key is None
                        else row.get(csv_spec.amended_key)
                    ),
                    email=(
                        None
                        if csv_spec.email_key is None
                        else row.get(csv_spec.email_key)
                    ),
                )
            else:
                raise ValueError(
                    f"Unexpected type for ObserverCSVSpec.observer_address_key: {type(csv_spec.observer_address_key)}"
                )

            # Create the Record for the Appointment
            appointment = AppointmentRecord(
                county=row[csv_spec.county_name_key],
                date_election=csv_spec.date_of_election,
                name_of_contest=(
                    None
                    if csv_spec.name_of_contest_key is None
                    else row.get(csv_spec.name_of_contest_key)
                ),
            )

            # Create the Record for the Signature Block
            signature_option = row[csv_spec.signature_option_key]
            if signature_option == "central_committee":
                if csv_spec.county_or_state_key is None:
                    raise ValueError(
                        "signature option 'central_committee' requires column 'county_or_state'"
                    )
                if csv_spec.party_name_key is None:
                    raise ValueError(
                        "signature option 'central_committee' requires column 'party_name'"
                    )
                if csv_spec.central_committee_signature_keys is None:
                    raise ValueError(
                        "signature option 'central_committee' requires column 'central_committee_signature_keys'"
                    )
                signatures: SignatureRecord = CentralCommitteeSignaturesRecord(
                    signatures=[
                        row[signature_key]
                        for signature_key in csv_spec.central_committee_signature_keys
                    ],
                    county_or_state_name=row[csv_spec.county_or_state_key],
                    party_name=row[csv_spec.party_name_key],
                )
            elif signature_option == "candidates":
                if csv_spec.candidate_signature_keys is None:
                    raise ValueError(
                        "signature option 'candidates' requires column 'candidate_signature_keys'"
                    )
                signatures = CandidateSignatureRecord(
                    signatures=[
                        row[signature_key]
                        for signature_key in csv_spec.candidate_signature_keys
                    ]
                )
            elif signature_option == "ballot_committee":
                if csv_spec.stance_key is None:
                    raise ValueError(
                        "signature option 'ballot_committee' requires column 'stance'"
                    )
                if csv_spec.issue_key is None:
                    raise ValueError(
                        "signature option 'ballot_committee' requires column 'issue'"
                    )
                if csv_spec.ballot_committee_signature_keys is not None:
                    signature_keys = csv_spec.ballot_committee_signature_keys
                else:
                    signature_keys = []
                signatures = BallotCommitteeSignatureRecord(
                    chair_signature=row.get(
                        csv_spec.ballot_committee_chair_signature_key
                    ),
                    signatures=[row[signature_key] for signature_key in signature_keys],
                    stance=row[csv_spec.stance_key],
                    issue=row[csv_spec.issue_key],
                    committee=(
                        None
                        if csv_spec.committee_key is None
                        else row.get(csv_spec.committee_key)
                    ),
                )
            elif signature_option == "single_candidate":
                if csv_spec.candidate_name_key is None:
                    raise ValueError(
                        "signature option 'single_candidate' requires column 'candidate_name'"
                    )
                if csv_spec.single_candidate_signature_key is None:
                    raise ValueError(
                        "signature option 'single_candidate' requires column 'single_candidate_signature_key'"
                    )
                signatures = SingleCandidateSignatureRecord(
                    signatures=[row[csv_spec.single_candidate_signature_key]],
                    candidate_name=row[csv_spec.candidate_name_key],
                )
            else:
                raise TypeError(
                    f"unknown 'signature_option' detected: {signature_option}"
                )
            record = FormRecord(
                signature_option=signature_option,
                appointment=appointment,
                signatures=signatures,
                observers=[observer],
            )
            yield record
        except ValidationError as e:
            log_error.log(
                f"PYDANTIC VALIDATION ERROR at row '{index} | {e} \n {traceback.format_exc()}"
            )
        except TypeError as e:
            log_error.log(
                f"OPTION ERROR at row '{index}' | {e} \n {traceback.format_exc()}",
            )
        except ValueError as e:
            log_error.log(
                f"SPEC ERROR at row '{index}' | 'csv_spec' missing required columns | {e} \n {traceback.format_exc()}",
            )


def notice_record_generator(
    individual_observer_data: Generator[FormRecord, None, None],
) -> Generator[FormRecord, None, None]:
    """
    takes in some generator of form data for individual observers
    and collects them by Notice Form to put them all on the proper forms
    Used to Generate Form A Series of Forms where you have multiple observers per form

    :param individual_observer_data: a generator which yields the individual form record for each observer
    :return: FormRecord representing the Form information for One Form (B Form)
    """
    notice_records: list[FormRecord] = []
    for index, form_record in enumerate(individual_observer_data):
        if form_record.observers is None or len(form_record.observers) != 1:
            log_error.log(
                f"RECORD ERROR at row '{index}' | Required to have exactly one observer per FormRecord: {form_record}",
            )
            continue
        try:
            # look to see if there's another notice record that matches
            # the appointment and signatures field for the current form_record
            # if found, then add this observer's info to the old notice_record
            # otherwise make a new notice record
            found_notice_record: None | FormRecord = None
            for notice_record in notice_records:
                if (
                    notice_record.appointment == form_record.appointment
                    and notice_record.signatures == form_record.signatures
                ):
                    found_notice_record = notice_record
                    break  # break when the notice record is found
            if found_notice_record is None:
                # if no other notice records match the info for this observer
                # make a new notice record
                notice_records.append(
                    FormRecord(
                        signature_option=form_record.signature_option,
                        appointment=form_record.appointment,
                        signatures=form_record.signatures,
                        observers=[form_record.observers[0]],
                    )
                )
            else:
                # look to see if the current observer is on the current notice record
                # if found, add his info to that observer information
                # otherwise add a new observer to this notice_record
                found_observer_record: None | ObserverRecord = None
                for observer_record in found_notice_record.observers:
                    if (
                        observer_record.name == form_record.observers[0].name
                        and observer_record.address == form_record.observers[0].address
                        and observer_record.amended == form_record.observers[0].amended
                    ):
                        found_observer_record = observer_record
                        break  # break when the observer is found
                if (
                    found_observer_record is None
                    or found_observer_record.precinct_records is None
                    or form_record.observers[0].precinct_records is None
                ):
                    # if we haven't found this observer on this notice
                    # OR if the observer has no precinct records then
                    # just add them since only precincts can be combined
                    found_notice_record.observers.append(form_record.observers[0])
                else:
                    # for each precinct_record, see if the city matches any
                    # of the precinct_records of the current observer
                    # if so, add their cities/precincts to the current_observer precinct_record
                    # otherwise add the precinct_record wholesale
                    found_precinct_record: None | ObserverPrecinctRecord = None
                    if found_observer_record.precinct_records is not None:
                        for precinct_record in found_observer_record.precinct_records:
                            if (
                                precinct_record.city
                                == form_record.observers[0].precinct_records[0].city
                            ):
                                found_precinct_record = precinct_record
                                break  # break when the precinct_record is found
                    if found_precinct_record is None:
                        found_observer_record.precinct_records += form_record.observers[
                            0
                        ].precinct_records
                    else:
                        found_precinct_record.precincts.append(
                            form_record.observers[0].precinct_records[0].precincts[0]
                        )
        except ValidationError as e:
            log_error.log(
                f"PYDANTIC VALIDATION ERROR at row '{index} | {e} \n {traceback.format_exc()}",
            )

    for notice_record in notice_records:
        yield notice_record


def certificate_record_generator(
    individual_observer_data: Generator[FormRecord, None, None],
    form_name: str | None = None,
    precinct_line_length: int = 31,
) -> Generator[FormRecord, None, None]:
    """
    takes in some generator of form data for individual observers
    and collects them by Certificate Form to put them all on the proper forms
    Used to Generate Form B Series of Forms where each form is all the County info for One observer

    :param individual_observer_data: a generator which yields the individual form record for each observer
    :param form_name: the name of the form for the certificate
    :param precinct_line_length: if you're on Form215B this lets you specify how much space you have on the precinct line.
                                 The generator will split an observer up so there aren't too many precincts on a line
    :return: FormRecord representing the Form information for One Form (B Form)
    """
    certificate_records: list[FormRecord] = []
    for index, form_record in enumerate(individual_observer_data):
        if form_record.observers is None or len(form_record.observers) != 1:
            log_error.log(
                f"RECORD ERROR at row '{index}' | Required to have exactly one observer per FormRecord: {form_record}",
            )
            continue
        try:
            # look to see if there's another certificate record that matches
            # the appointment field and signatures field and has the same observer name/address
            # for the current form_record
            # if found, then add this observer's info to the old notice_record
            # otherwise make a new notice record
            found_certificate_record: None | FormRecord = None
            for certificate_record in certificate_records:
                if (
                    certificate_record.appointment == form_record.appointment
                    and certificate_record.signatures == form_record.signatures
                    and certificate_record.observers[0].name
                    == form_record.observers[0].name
                    and certificate_record.observers[0].address
                    == form_record.observers[0].address
                    and certificate_record.observers[0].amended
                    == form_record.observers[0].amended
                ):
                    found_certificate_record = certificate_record
                    break  # break when the certificate record is found
            if found_certificate_record is None:
                # if no other certificate records match the info for this observer
                # make a new certificate record
                certificate_records.append(
                    FormRecord(
                        signature_option=form_record.signature_option,
                        appointment=form_record.appointment,
                        signatures=form_record.signatures,
                        observers=[form_record.observers[0]],
                    )
                )
            else:
                # for each precinct_record, see if the city matches any
                # of the precinct_records of the current observer
                # if so, add their cities/precincts to the current_observer precinct_record
                # otherwise add the precinct_record wholesale
                found_observer_record: ObserverRecord = (
                    found_certificate_record.observers[0]
                )
                if form_record.observers[0].precinct_records is None:
                    pass  # no need to add this precinct record since it adds no new info
                elif found_observer_record.precinct_records is None:
                    found_observer_record.precinct_records = form_record.observers[
                        0
                    ].precinct_records
                else:
                    found_precinct_record: None | ObserverPrecinctRecord = None
                    if found_observer_record.precinct_records is not None:
                        for precinct_record in found_observer_record.precinct_records:
                            if (
                                precinct_record.city
                                == form_record.observers[0].precinct_records[0].city
                            ):
                                found_precinct_record = precinct_record
                                break  # break when the precinct_record is found

                    if found_precinct_record is None:
                        found_observer_record.precinct_records += form_record.observers[
                            0
                        ].precinct_records
                    else:
                        found_precinct_record.precincts += (
                            form_record.observers[0].precinct_records[0].precincts
                        )
        except ValidationError as e:
            log_error.log(
                f"PYDANTIC VALIDATION ERROR at row '{index} | {e} \n {traceback.format_exc()}",
            )

    for certificate_record in certificate_records:
        if (
            form_name != "215-b"
            or certificate_record.observers[0].precinct_records is None
        ):
            yield certificate_record
        else:
            # For Form 215-B, only about 32 characters can fit on the line for precinct
            # If the length of the precinct field is likely to be longer than this,
            # chop it up so that this person gets multiple certificates
            for precinct_record in certificate_record.observers[0].precinct_records:
                longest_precinct = max(
                    [len(precinct) for precinct in precinct_record.precincts]
                )
                k = max(
                    [
                        (precinct_line_length - len(precinct_record.city))
                        // longest_precinct,
                        1,
                    ]
                )  # how big each grouping is
                for precinct_groups in [
                    precinct_record.precincts[i : i + k]
                    for i in range(0, len(precinct_record.precincts), k)
                ]:
                    individual_precinct_record = ObserverPrecinctRecord(
                        city=precinct_record.city, precincts=precinct_groups
                    )
                    observer_record = ObserverRecord(
                        name=certificate_record.observers[0].name,
                        address=certificate_record.observers[0].address,
                        precinct_records=[individual_precinct_record],
                        date_observation=certificate_record.observers[
                            0
                        ].date_observation,
                        amended=certificate_record.observers[0].amended,
                        email=certificate_record.observers[0].email,
                    )
                    yield FormRecord(
                        signature_option=certificate_record.signature_option,
                        appointment=certificate_record.appointment,
                        signatures=certificate_record.signatures,
                        observers=[observer_record],
                    )
