import os
import json
import click
import pandas as pd

from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.form_signers import FormBSigner
from pdf_cred.data_preprocessing import observer_data_generator
from pdf_cred.utils.path import CONFIG_PATH, OUTPUT_PATH, DATA_PATH

with open(os.path.join(CONFIG_PATH, "215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(os.path.join(CONFIG_PATH, "214-b.json"), "r") as json_file:
    form214B_dict = json.load(json_file)
form214B: ObserverFormBLocations = ObserverFormBLocations(**form214B_dict)

with open(os.path.join(CONFIG_PATH, "215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)


def csv_form_runner():

    observer_df = pd.read_csv(os.path.join(DATA_PATH, "poll_watchers_test.csv"))
    data_generator = observer_data_generator(
        df=observer_df,
        signature_option="central_committee",
        observer_name_key="Observer Name",
        observer_address_key="Observer Address",
        county_name_key="County",
        signature_keys=["Chair Signature", "Secretary Signature"],
        precinct_city_key="Precinct City",
        precinct_name_key="Precinct Name",
        county_or_state_key="County",
        party_name_key="Party",
    )

    for observer, appointment, signatures in data_generator:
        name = observer.name.replace(" ", "_")
        # form 215B
        # sign for central committee
        form_signer = FormBSigner(
            form_locations=form215B,
            observers=[observer],
            appointment=appointment,
            signatures=signatures,
        )

        form_signer.sign_form(
            date_today="07/23/2026",
            signature_option="central_committee",
            output_file=os.path.join(
                OUTPUT_PATH, f"test_central_committee_form_215B_{name}.pdf"
            ),
        )


@click.command()
def run_csv_sign():
    csv_form_runner()
