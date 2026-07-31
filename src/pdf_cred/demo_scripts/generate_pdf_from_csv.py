"""
generate_pdf_from_csv.py

demonstrates using the form signers in form_signers.py and
data generators in data_preprocessing.py to create PDFs from CSV files

csv_form_runner_form_a() will create some example Form A PDFs
csv_form_runner_form_b() will create some example From B PDFs
"""

import os
import json
import click
import pandas as pd

from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.datatypes.record_defintions import CentralCommitteeSignaturesRecord
from pdf_cred.form_signers import FormBSigner, FormASigner
from pdf_cred.data_preprocessing import (
    observer_form_record_generator,
    notice_record_generator,
)
from pdf_cred.utils.path import CONFIG_PATH, OUTPUT_PATH, DATA_PATH

with open(os.path.join(CONFIG_PATH, "215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(os.path.join(CONFIG_PATH, "215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)


def csv_form_runner_form_a():
    """
    Load a CSV and then use the notice_form_record_generator data generator
    to generate a bunch of Form A PDFs automatically
    :return:
    """
    observer_df = pd.read_csv(os.path.join(DATA_PATH, "poll_watchers_test_form_a.csv"))
    observer_form_generator = observer_form_record_generator(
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

    for notice_record in notice_record_generator(observer_form_generator):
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
    """
    Load a CSV and then use the observer_form_generator data generator
    to generate a bunch of Form B PDFs automatically
    :return:
    """
    observer_df = pd.read_csv(os.path.join(DATA_PATH, "poll_watchers_test_form_b.csv"))
    data_generator = observer_form_record_generator(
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
    """
    click command line utility to run both the Form A and Form B runner
    :return:
    """
    csv_form_runner_form_a()
    csv_form_runner_form_b()
