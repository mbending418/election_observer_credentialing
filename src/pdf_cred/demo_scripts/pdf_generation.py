"""
pdf_generation.py

demonstrates using the form signers in form_signers.py
and programmatically defined dummy data to create PDFs

sign_form_runner() will create all the different PDFs
"""

import os
import json
import click
from pdf_cred.datatypes.record_definitions import (
    ObserverRecord,
    ObserverPrecinctRecord,
    AppointmentRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
    SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.field_locations import (
    ObserverFormBLocations,
    ObserverFormALocations,
)
from pdf_cred.datatypes.compound_records import FormRecord
from pdf_cred.form_signers import FormBSigner, FormASigner
from pdf_cred.utils.path import path_utils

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

observer3 = ObserverRecord(
    name="Max Maximum",
    address="4321 Drive Road PlaceCity , OH 44118",
    date_observation=("10/28/2026", "11/01/2026"),
    amended=True,
)

appointment = AppointmentRecord(county="Cuyahoga", date_election="11/03/2026")

appointment2 = AppointmentRecord(
    county="Cuyahoga", date_election="11/03/2026", name_of_contest="Governor"
)

committee_signatures = CentralCommitteeSignaturesRecord(
    county_or_state_name="Cuyahoga",
    party_name="Democratic",
    signatures=[
        path_utils.get_signature_file("TestSignature.jpg"),
        path_utils.get_signature_file("TestSignature.jpg"),
    ],
)

candidate_signatures = CandidateSignatureRecord(
    signatures=[
        path_utils.get_signature_file("TestSignature.jpg"),
        path_utils.get_signature_file("TestSignature.jpg"),
        path_utils.get_signature_file("TestSignature.jpg"),
        path_utils.get_signature_file("TestSignature.jpg"),
        path_utils.get_signature_file("TestSignature.jpg"),
    ]
)

single_candidate_signature = SingleCandidateSignatureRecord(
    signatures=[path_utils.get_signature_file("TestSignature.jpg")],
    candidate_name="Test Signature",
)

with open(path_utils.get_form_config("215-b.json"), "r") as json_file:
    form215B_dict = json.load(json_file)
    form215B: ObserverFormBLocations = ObserverFormBLocations(**form215B_dict)

with open(path_utils.get_form_config("214-b.json"), "r") as json_file:
    form214B_dict = json.load(json_file)
form214B: ObserverFormBLocations = ObserverFormBLocations(**form214B_dict)

with open(path_utils.get_form_config("215-a.json"), "r") as json_file:
    form215A_dict = json.load(json_file)
form215A: ObserverFormALocations = ObserverFormALocations(**form215A_dict)

with open(path_utils.get_form_config("214-a.json"), "r") as json_file:
    form214A_dict = json.load(json_file)
form214A: ObserverFormALocations = ObserverFormALocations(**form214A_dict)

with open(path_utils.get_form_config("216-a.json"), "r") as json_file:
    form216A_dict = json.load(json_file)
form216A: ObserverFormALocations = ObserverFormALocations(**form216A_dict)

with open(path_utils.get_form_config("216-b.json"), "r") as json_file:
    form216B_dict = json.load(json_file)
form216B: ObserverFormBLocations = ObserverFormBLocations(**form216B_dict)

with open(path_utils.get_form_config("217-a.json"), "r") as json_file:
    form217A_dict = json.load(json_file)
form217A: ObserverFormALocations = ObserverFormALocations(**form217A_dict)

with open(path_utils.get_form_config("217-b.json"), "r") as json_file:
    form217B_dict = json.load(json_file)
form217B: ObserverFormBLocations = ObserverFormBLocations(**form217B_dict)

with open(path_utils.get_form_config("218-a.json"), "r") as json_file:
    form218A_dict = json.load(json_file)
form218A: ObserverFormALocations = ObserverFormALocations(**form218A_dict)

with open(path_utils.get_form_config("218-b.json"), "r") as json_file:
    form218B_dict = json.load(json_file)
form218B: ObserverFormBLocations = ObserverFormBLocations(**form218B_dict)

with open(path_utils.get_form_config("219-a.json"), "r") as json_file:
    form219A_dict = json.load(json_file)
form219A: ObserverFormALocations = ObserverFormALocations(**form219A_dict)

with open(path_utils.get_form_config("219-b.json"), "r") as json_file:
    form219B_dict = json.load(json_file)
form219B: ObserverFormBLocations = ObserverFormBLocations(**form219B_dict)


def sign_form_runner():
    """
    Use dummy data to generate:

        a Form 214B PDF authorized by a Central Committee

        a Form 215B PDF authorized by a Central Committee

        a Form 215B PDF authorized by a Candidate Committee

        a Form 215A PDF authorized by a Central Committee

        a Form 214A PDF authorized by a Central Committee

        a Form 216A PDF authorized by a Central Committee

        a Form 216A PDF authorized by a Candidate Committee

        a Form 216B PDF authorized by a Central Committee

        a Form 216B PDF authorized by a Candidate Committee

        a Form 217A PDF authorized by a Central Committee

        a Form 217A PDF authorized by a Candidate Committee

        a Form 217B PDF authorized by a Central Committee

        a Form 217B PDF authorized by a Candidate Committee

        a Form 218A PDF authorized by a Single Candidate

        a Form 218B PDF authorized by a Single Candidate

        a Form 219A PDF authorized by a Central Committee

        a Form 219A PDF authorized by a Candidate Committee

        a Form 219B PDF authorized by a Central Committee

        a Form 219B PDF authorized by a Candidate Committee
    :return:
    """
    # form 214B
    # sign for central committee
    form214b_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3],
    )

    form_signer = FormBSigner(form_locations=form214B, form_record=form214b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_214B.pdf"
        ),
    )

    # form 215B
    # sign for central committee
    form_215b_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer],
    )

    form_signer = FormBSigner(form_locations=form215B, form_record=form_215b_record)

    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_215B.pdf"
        ),
    )

    # form 215B
    # sign for candidates
    form_215b_record2 = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer],
    )
    form_signer = FormBSigner(form_locations=form215B, form_record=form_215b_record2)

    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_215B.pdf"
        ),
    )

    # form 215A
    # sign for central committee
    form_215a_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer2] * 20,
    )
    form_a_signer = FormASigner(form_locations=form215A, form_record=form_215a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_215A.pdf"
        ),
    )

    # form 214A
    # sign for central committee
    form_214a_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3] * 20,
    )
    form_a_signer = FormASigner(form_locations=form214A, form_record=form_214a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_214A.pdf"
        ),
    )

    # form 216A
    # sign for central committee
    form_216a_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3] * 20,
    )
    form_a_signer = FormASigner(form_locations=form216A, form_record=form_216a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_216A.pdf"
        ),
    )

    # form 216B
    # sign for candidates
    form_216a_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer3] * 20,
    )
    form_a_signer = FormASigner(form_locations=form216A, form_record=form_216a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_216A.pdf"
        ),
    )

    # form 216B
    # sign for central committee
    form216b_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer],
    )

    form_signer = FormBSigner(form_locations=form216B, form_record=form216b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_216B.pdf"
        ),
    )

    # form 216B
    # sign for candidates
    form216b_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer],
    )

    form_signer = FormBSigner(form_locations=form216B, form_record=form216b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidates_form_216B.pdf"
        ),
    )

    # form 217A
    # sign for central committee
    form_217a_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3],
    )
    form_a_signer = FormASigner(form_locations=form217A, form_record=form_217a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_217A.pdf"
        ),
    )

    # form 217A
    # sign for candidates
    form_217a_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer3],
    )
    form_a_signer = FormASigner(form_locations=form217A, form_record=form_217a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_217A.pdf"
        ),
    )

    # form 217B
    # sign for central committee
    form217b_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3],
    )

    form_signer = FormBSigner(form_locations=form217B, form_record=form217b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_217B.pdf"
        ),
    )

    # form 217B
    # sign for candidates
    form217b_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer3],
    )

    form_signer = FormBSigner(form_locations=form217B, form_record=form217b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidates_form_217B.pdf"
        ),
    )

    # form 218A
    # sign for candidates
    form_218a_record = FormRecord(
        signature_option="single_candidate",
        appointment=appointment2,
        signatures=single_candidate_signature,
        observers=[observer3],
    )
    form_a_signer = FormASigner(form_locations=form218A, form_record=form_218a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_218A.pdf"
        ),
    )

    # form 218B
    # sign for candidates
    form_218b_record = FormRecord(
        signature_option="single_candidate",
        appointment=appointment2,
        signatures=single_candidate_signature,
        observers=[observer3],
    )
    form_b_signer = FormBSigner(form_locations=form218B, form_record=form_218b_record)
    form_b_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_218B.pdf"
        ),
    )

    # form 219A
    # sign for central committee
    form_219a_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3],
    )
    form_a_signer = FormASigner(form_locations=form219A, form_record=form_219a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_219A.pdf"
        ),
        log_summary=None,
    )

    # form 219A
    # sign for candidates
    form_219a_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer3],
    )
    form_a_signer = FormASigner(form_locations=form219A, form_record=form_219a_record)
    form_a_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidate_form_219A.pdf"
        ),
        log_summary=None,
    )

    # form 219B
    # sign for central committee
    form219b_record = FormRecord(
        signature_option="central_committee",
        appointment=appointment,
        signatures=committee_signatures,
        observers=[observer3],
    )

    form_signer = FormBSigner(form_locations=form219B, form_record=form219b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_central_committee_form_219B.pdf"
        ),
        log_summary=None,
    )

    # form 219B
    # sign for candidates
    form219b_record = FormRecord(
        signature_option="candidates",
        appointment=appointment,
        signatures=candidate_signatures,
        observers=[observer3],
    )

    form_signer = FormBSigner(form_locations=form219B, form_record=form219b_record)
    form_signer.sign_form(
        date_today="07/23/2026",
        output_file=os.path.join(
            path_utils.get_output_folder(), "test_candidates_form_219B.pdf"
        ),
        log_summary=None,
    )


@click.command()
def run_sign_pdf():
    """
    click command line utility to run the PDF signer runner
    :return:
    """
    sign_form_runner()
