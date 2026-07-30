import os
import json
import click
from pdf_cred.datatypes.record_defintions import (
    ObserverRecord,
    ObserverPrecinctRecord,
    AppointmentRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
)
from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.form_signers import FormBSigner, FormASigner
from pdf_cred.utils.path import CONFIG_PATH, SIGNATURES_PATH, OUTPUT_PATH

precinct_record = ObserverPrecinctRecord(city="CH", precincts=["3D"])
precinct_record2 = ObserverPrecinctRecord(
    city="CH", precincts=["3D", "2D", "1D", "4D", "5D"]
)
precinct_record3 = ObserverPrecinctRecord(city="Cleveland", precincts=["3D"])

observer = ObserverRecord(
    name="John Smith",
    address="1234 Road Drive CityPlace, OH 43210",
    precinct_records=[precinct_record],
)

observer2 = ObserverRecord(
    name="Jane Smith",
    address="1234 Road Drive CityPlace, OH 43210",
    precinct_records=[precinct_record2, precinct_record3],
    amended=True,
)

appointment = AppointmentRecord(county="Cuyahoga", date_election="11/03/2026")

committee_signatures = CentralCommitteeSignaturesRecord(
    county_or_state_name="Cuyahoga",
    party_name="Democratic",
    signatures=[
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
    ],
)

candidate_signatures = CandidateSignatureRecord(
    signatures=[
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
        os.path.join(SIGNATURES_PATH, "TestSignature.jpg"),
    ]
)
with open(os.path.join(CONFIG_PATH, "215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(os.path.join(CONFIG_PATH, "214-b.json"), "r") as json_file:
    form214B_dict = json.load(json_file)
form214B: ObserverFormBLocations = ObserverFormBLocations(**form214B_dict)

with open(os.path.join(CONFIG_PATH, "215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)


def sign_form_runner():

    # form 215B
    # sign for central committee
    form_signer = FormBSigner(
        form_locations=form215B,
        observers=[observer],
        appointment=appointment,
        signatures=committee_signatures,
    )

    form_signer.sign_form(
        date_today="07/23/2026",
        signature_option="central_committee",
        output_file=os.path.join(OUTPUT_PATH, "test_central_committee_form_215B.pdf"),
    )

    # sign for candidates
    form_signer = FormBSigner(
        form_locations=form215B,
        observers=[observer],
        appointment=appointment,
        signatures=candidate_signatures,
    )

    form_signer.sign_form(
        date_today="07/23/2026",
        signature_option="candidates",
        output_file=os.path.join(OUTPUT_PATH, "test_candidate_form_215B.pdf"),
    )
    # form 215A
    form_a_signer = FormASigner(
        form_locations=form215A,
        observers=[observer2 for i in range(20)],
        appointment=appointment,
        signatures=committee_signatures,
    )
    form_a_signer.sign_form(
        date_today="07/23/2026",
        signature_option="central_committee",
        output_file=os.path.join(OUTPUT_PATH, "test_central_committee_form_215A.pdf"),
    )


@click.command()
def run_sign_pdf():
    sign_form_runner()
