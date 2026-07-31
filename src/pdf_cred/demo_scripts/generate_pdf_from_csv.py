import os
import json
import click
import pandas as pd

from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.datatypes.compound_records import FullFormRecord
from pdf_cred.datatypes.record_defintions import (
    ObserverRecord,
    ObserverPrecinctRecord,
    CentralCommitteeSignaturesRecord,
)
from pdf_cred.form_signers import FormBSigner, FormASigner
from pdf_cred.data_preprocessing import observer_data_generator
from pdf_cred.utils.path import CONFIG_PATH, OUTPUT_PATH, DATA_PATH

with open(os.path.join(CONFIG_PATH, "215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(os.path.join(CONFIG_PATH, "215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)


def csv_form_runner_form_a():
    observer_df = pd.read_csv(os.path.join(DATA_PATH, "poll_watchers_test_form_a.csv"))
    data_generator = observer_data_generator(
        df=observer_df,
        signature_option_key="Signature Block",
        observer_name_key="Observer Name",
        observer_address_key="Observer Address",
        county_name_key="County",
        precinct_city_key="Precinct City",
        precinct_name_key="Precinct Name",
        central_committee_signature_keys=("Chair Signature", "Secretary Signature"),
        county_or_state_key="County",
        party_name_key="Party",
        amended_key="Amended",
    )

    notice_records: list[FullFormRecord] = []
    #for signature_option, observer, appointment, signatures in data_generator:
    for form_record in data_generator:
        found_notice_record: None | FullFormRecord = None
        for notice_record in notice_records:
            if (
                notice_record.appointment == form_record.appointment
                and notice_record.signatures == form_record.signatures
            ):
                found_notice_record = notice_record
                break
        if found_notice_record is None:
            notice_records.append(
                FullFormRecord(
                    signature_option=form_record.signature_option,
                    appointment=form_record.appointment,
                    signatures=form_record.signatures,
                    observers=[form_record.observers[0]],
                )
            )
        else:
            found_observer_record: None | ObserverRecord = None
            for observer_record in found_notice_record.observers:
                if (
                    observer_record.name == form_record.observers[0].name
                    and observer_record.amended == form_record.observers[0].amended
                ):
                    found_observer_record = observer_record
                    break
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
                found_precinct_record: None | ObserverPrecinctRecord = None
                if found_observer_record.precinct_records is not None:
                    for precinct_record in found_observer_record.precinct_records:
                        if precinct_record.city == form_record.observers[0].precinct_records[0].city:
                            found_precinct_record = precinct_record
                            break
                if found_precinct_record is None:
                    found_observer_record.precinct_records += form_record.observers[0].precinct_records
                else:
                    found_precinct_record.precincts.append(
                        form_record.observers[0].precinct_records[0].precincts[0]
                    )

    for notice_record in notice_records:
        if not isinstance(notice_record.signatures, CentralCommitteeSignaturesRecord):
            raise TypeError(
                f"ERROR: 'CentralCommitteeSignatureRecord' is required not '{type(notice_record.signatures)}'"
            )
        name = notice_record.signatures.county_or_state_name

        # form 215A
        form_signer = FormASigner(
            form_locations=form215A,
            observers=notice_record.observers,
            appointment=notice_record.appointment,
            signatures=notice_record.signatures,
        )
        form_signer.sign_form(
            date_today="07/23/2026",
            signature_option=notice_record.signature_option,
            output_file=os.path.join(
                OUTPUT_PATH, f"test_central_committee_form_215A_{name}.pdf"
            ),
        )


def csv_form_runner_form_b():

    observer_df = pd.read_csv(os.path.join(DATA_PATH, "poll_watchers_test_form_b.csv"))
    data_generator = observer_data_generator(
        df=observer_df,
        signature_option_key="Signature Block",
        observer_name_key="Observer Name",
        observer_address_key="Observer Address",
        county_name_key="County",
        precinct_city_key="Precinct City",
        precinct_name_key="Precinct Name",
        central_committee_signature_keys=("Chair Signature", "Secretary Signature"),
        county_or_state_key="County",
        party_name_key="Party",
        candidate_signature_keys=[
            "Chair Signature",
            "Secretary Signature",
            "Candidate 3",
            "Candidate 4",
            "Candidate 5",
        ],
    )

    for form_record in data_generator:
        name = form_record.observers[0].name.replace(" ", "_")
        # form 215B
        # sign for central committee
        form_signer = FormBSigner(
            form_locations=form215B,
            observers=[form_record.observers[0]],
            appointment=form_record.appointment,
            signatures=form_record.signatures,
        )

        form_signer.sign_form(
            date_today="07/23/2026",
            signature_option=form_record.signature_option,
            output_file=os.path.join(
                OUTPUT_PATH, f"test_central_committee_form_215B_{name}.pdf"
            ),
        )


@click.command()
def run_csv_sign():
    csv_form_runner_form_a()
    csv_form_runner_form_b()
