"""
generate_214A_pdfs.py

generate 214A PDFs based on the entries in 'data'
"""

import os
import json
import click
import pandas as pd

from pdf_cred.datatypes.config_specs import ObserverCSVSpec
from pdf_cred.datatypes.field_locations import (
    ObserverFormALocations,
)
from pdf_cred.datatypes.record_definitions import CentralCommitteeSignaturesRecord
from pdf_cred.form_signers import FormASigner
from pdf_cred.data_preprocessing import (
    observer_form_record_generator,
    notice_record_generator,
)
from pdf_cred.utils.logging import log_summary
from pdf_cred.utils.path import path_utils

with open(path_utils.get_form_config("214-a.json"), "r") as json_file:
    form214A_dict = json.load(json_file)
form214A: ObserverFormALocations = ObserverFormALocations(**form214A_dict)


def sign_forms(
    data: str, config: str, output_folder: str = ".", signature_folder: str = "."
):
    """
    Load a CSV and then use the notice_form_record_generator data generator
    to generate a bunch of Form 214A PDFs automatically

    :param data: the CSV of observers
    :param config: the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder
    :param output_folder: the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder
    :param signature_folder: the subfolder of "signatures" where the signatures live
    :return:
    """
    log_summary.set_log(
        os.path.join(path_utils.get_output_folder(), output_folder, f"log.txt")
    )

    observer_df = pd.read_csv(path_utils.get_data_file(data))
    with open(path_utils.get_csv_config(config), "r") as jf:
        csv_spec = ObserverCSVSpec(**json.load(jf))
    observer_form_generator = observer_form_record_generator(
        df=observer_df, csv_spec=csv_spec
    )
    for notice_record in notice_record_generator(observer_form_generator):
        if not isinstance(notice_record.signatures, CentralCommitteeSignaturesRecord):
            raise TypeError(
                f"ERROR: 'CentralCommitteeSignatureRecord' is required not '{type(notice_record.signatures)}'"
            )
        name = notice_record.appointment.county
        output_file = os.path.join(
            path_utils.get_output_folder(), output_folder, f"{name}_214A.pdf"
        )

        # form 214A
        form_signer = FormASigner(
            form_locations=form214A,
            form_record=notice_record,
            signature_folder=signature_folder,
        )
        form_signer.sign_form(date_today="09/14/2026", output_file=output_file)


@click.command()
@click.option("--data", "-d", "data", type=str, help="the CSV of observers")
@click.option(
    "--config",
    "-c",
    "config",
    type=str,
    help="the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder",
)
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=str,
    default=".",
    help="the folder in 'output' to save the output",
)
@click.option(
    "--signatures",
    "-s",
    "signature_folder",
    type=str,
    default=".",
    help='the subfolder of "signatures" where the signatures live',
)
def run_sign_forms(data: str, config: str, output_folder: str, signature_folder: str):
    """
    click command line utility to sign the form
    :param data: the CSV of observers
    :param config: the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder
    :param output_folder: the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder
    :param signature_folder: the subfolder of "signatures" where the signatures live
    :return:
    """
    os.makedirs(
        os.path.join(path_utils.get_output_folder(), output_folder), exist_ok=True
    )
    sign_forms(
        data=data,
        config=config,
        output_folder=output_folder,
        signature_folder=signature_folder,
    )
