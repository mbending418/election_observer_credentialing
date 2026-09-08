"""
generate_pdf_from_csv.py

demonstrates using the form signers in form_signers.py and
data generators in data_preprocessing.py to create PDFs from CSV files

csv_form_runner_form_a() will create some example Form A PDFs
csv_form_runner_form_b() will create some example From B PDFs

There are two main ways to load the CSV

One is to load a CSV file specifying what the columns of the CSV correspond to

The other is to manually create that object yourself

csv_form_runner_form_a() demonstrates the first method

csv_form_runner_form_b() demonstrates the second method

The first method is preferred since it makes the relationship configurable and not hard coded
"""

import os
import json
import click
import pandas as pd

from pdf_cred.datatypes.config_specs import ObserverCSVSpec
from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.datatypes.record_definitions import CentralCommitteeSignaturesRecord
from pdf_cred.form_signers import FormBSigner, FormASigner
from pdf_cred.data_preprocessing import (
    observer_form_record_generator,
    notice_record_generator,
)
from pdf_cred.utils.logging import log_summary
from pdf_cred.utils.path import path_utils

with open(path_utils.get_form_config("215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(path_utils.get_form_config("215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)

log_summary.set_log(None)


def csv_form_runner_form_a():
    """
    Load a CSV and then use the notice_form_record_generator data generator
    to generate a bunch of Form A PDFs automatically
    :return:
    """
    observer_df = pd.read_csv(path_utils.get_data_file("poll_watchers_test_form_a.csv"))
    with open(path_utils.get_csv_config("SpecFormADemo.json"), "r") as jf:
        csv_spec = ObserverCSVSpec(**json.load(jf))
    observer_form_generator = observer_form_record_generator(
        df=observer_df, csv_spec=csv_spec
    )

    for notice_record in notice_record_generator(observer_form_generator):
        if not isinstance(notice_record.signatures, CentralCommitteeSignaturesRecord):
            raise TypeError(
                f"ERROR: 'CentralCommitteeSignatureRecord' is required not '{type(notice_record.signatures)}'"
            )
        name = notice_record.signatures.county_or_state_name

        # form 215A
        form_signer = FormASigner(form_locations=form215A, form_record=notice_record)
        form_signer.sign_form(
            date_today="07/23/2026",
            output_file=os.path.join(
                path_utils.get_output_folder(),
                f"test_central_committee_form_215A_{name}.pdf",
            ),
        )


def csv_form_runner_form_b():
    """
    Load a CSV and then use the observer_form_generator data generator
    to generate a bunch of Form B PDFs automatically
    :return:
    """
    observer_df = pd.read_csv(path_utils.get_data_file("poll_watchers_test_form_b.csv"))
    csv_spec = ObserverCSVSpec(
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
    data_generator = observer_form_record_generator(df=observer_df, csv_spec=csv_spec)

    for form_record in data_generator:
        name = form_record.observers[0].name.replace(" ", "_")
        # form 215B
        # sign for central committee
        form_signer = FormBSigner(form_locations=form215B, form_record=form_record)
        form_signer.sign_form(
            date_today="07/23/2026",
            output_file=os.path.join(
                path_utils.get_output_folder(),
                f"test_central_committee_form_215B_{name}.pdf",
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
