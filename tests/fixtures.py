import pytest
import pandas as pd

from pdf_cred.datatypes.record_definitions import ObserverRecord, ObserverPrecinctRecord, AppointmentRecord, \
    CentralCommitteeSignaturesRecord, CandidateSignatureRecord, BallotCommitteeSignatureRecord
from pdf_cred.datatypes.compound_records import FormRecord
from pdf_cred.datatypes.config_specs import ObserverCSVSpec


cuyahoga_signatures = CentralCommitteeSignaturesRecord(
    signatures=["resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg",],
    county_or_state_name="Cuyahoga",
    party_name="Democratic"
)
ohio_signatures = CentralCommitteeSignaturesRecord(
    signatures=["resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg", ],
    county_or_state_name="Ohio",
    party_name="Democratic"
)
candidate_signatures = CandidateSignatureRecord(
    signatures=["resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg",
                "resources/signatures/TestSignature.jpg"],
)

cuyahoga_appointment = AppointmentRecord(county="Cuyahoga",
                                         date_election="11/03/2026")
franklin_appointment = AppointmentRecord(county="Franklin",
                                         date_election="11/03/2026")
wayne_appointment = AppointmentRecord(county="Wayne",
                                         date_election="11/03/2026",
                                         name_of_contest="US House 7th")

cleveland2A = ObserverPrecinctRecord(city="Cleveland", precincts=["2A"])
cleveland3A = ObserverPrecinctRecord(city="Cleveland", precincts=["3A"])
columbus1A = ObserverPrecinctRecord(city="Columbus", precincts=["1A"])
columbus3B = ObserverPrecinctRecord(city="Columbus", precincts=["3B"])

john_smith = ObserverRecord(name="John Smith",
                            address="1234 Place Ave, Columbus, OH 43085",
                            precinct_records=[cleveland2A])
record_js = FormRecord(signature_option="central_committee",
                       appointment=cuyahoga_appointment,
                       signatures=cuyahoga_signatures,
                       observers=[john_smith])

mike_johnson = ObserverRecord(name="Mike Johnson",
                              address="1234 Avenue Plc, Columbus, OH 43085",
                              precinct_records=[cleveland3A])
record_mj = FormRecord(signature_option="central_committee",
                       appointment=cuyahoga_appointment,
                       signatures=cuyahoga_signatures,
                       observers=[mike_johnson])

matt_peterson = ObserverRecord(name="Matt Peterson",
                               address="1111 Drive Rd, Wooster, OH 44691",
                               date_observation=("11/04/2026", "11/08/2026"))
record_mp = FormRecord(signature_option="candidates",
                       appointment=wayne_appointment,
                       signatures=candidate_signatures,
                       observers=[matt_peterson])

bryan_larson = ObserverRecord(name="Bryan Larson",
                              address="2222 Road Dr, Wooster, OH 44691",
                              date_observation=("11/04/2026", "11/08/2026"),
                              amended=True)
record_bl = FormRecord(signature_option="candidates",
                       appointment=wayne_appointment,
                       signatures=candidate_signatures,
                       observers=[bryan_larson])

bob_samson = ObserverRecord(name="Bob Samson",
                            address="4567 Street Cir, Columbus, OH 44123",
                            precinct_records=[columbus1A])
record_bs = FormRecord(signature_option="central_committee",
                       appointment=franklin_appointment,
                       signatures=ohio_signatures,
                       observers=[bob_samson])

andy_parker = ObserverRecord(name="Andy Parker",
                            address="7654 Circle St, Columbus, OH 44123",
                            precinct_records=[columbus3B])
record_ap = FormRecord(signature_option="central_committee",
                       appointment=franklin_appointment,
                       signatures=ohio_signatures,
                       observers=[andy_parker])

COLUMN_HEADERS = ObserverCSVSpec(
    signature_option_key="Signature Block",
    observer_name_key="Observer Name",
    observer_address_key="Observer Address",
    county_name_key="County Name",

    precinct_city_key="Precinct City",
    precinct_name_key="Precinct Name",
    date_observation_key="Date Observation",
    date_observation_end_key="Date Observation End",
    amended_key="Amended",
    name_of_contest_key="Name of Contest",

    central_committee_signature_keys=("Chair Signature", "Secretary Signature"),
    county_or_state_key="County",
    party_name_key="Party",

    candidate_signature_keys=["Signature1",
                              "Signature2",
                              "Signature3",
                              "Signature4",
                              "Signature5"]
)

case_1 = [record_js, record_mj]
case_2 = [record_mp, record_bl]
case_3 = [record_bs, record_ap]

@pytest.fixture(params=[case_1, case_2, case_3])
def parameter_records(request) -> list[FormRecord]:
    """
    fixture representing a list of FormRecords
    """
    return request.param

@pytest.fixture
def parameter_dataframe(parameter_records) -> pd.DataFrame:
    """
    fixture taking in list of FormRecords and returning those form records stored in a dataframe
    the dataframe is similarly structure to the CSV records we expect to read in and parse into PDFs

    :param parameter_records: FormRecords to turn into a DataFrame to represent them in tabular form
    :return:
    """
    used_keys = COLUMN_HEADERS.get_used_keys()
    param_dict : dict[str, list[str | bool | None]] = {key:[] for key in used_keys}
    for record in parameter_records:
        # required keys
        param_dict[COLUMN_HEADERS.signature_option_key].append(record.signature_option)
        param_dict[COLUMN_HEADERS.observer_name_key].append(record.observers[0].name)
        param_dict[COLUMN_HEADERS.observer_address_key].append(record.observers[0].address)
        param_dict[COLUMN_HEADERS.county_name_key].append(record.appointment.county)

        # optional keys
        if COLUMN_HEADERS.precinct_city_key in used_keys:
            if record.observers[0].precinct_records is None:
                param_dict[COLUMN_HEADERS.precinct_city_key].append(None)
            else:
                param_dict[COLUMN_HEADERS.precinct_city_key].append(record.observers[0].precinct_records[0].city)
        if COLUMN_HEADERS.precinct_name_key in used_keys:
            if record.observers[0].precinct_records is None:
                param_dict[COLUMN_HEADERS.precinct_name_key].append(None)
            else:
                param_dict[COLUMN_HEADERS.precinct_name_key].append(record.observers[0].precinct_records[0].precincts[0])
        if COLUMN_HEADERS.date_observation_key in used_keys:
            if COLUMN_HEADERS.date_observation_end_key in used_keys:
                if record.observers[0].date_observation is None:
                    param_dict[COLUMN_HEADERS.date_observation_key].append(None)
                    param_dict[COLUMN_HEADERS.date_observation_end_key].append(None)
                else:
                    param_dict[COLUMN_HEADERS.date_observation_key].append(record.observers[0].date_observation[0])
                    param_dict[COLUMN_HEADERS.date_observation_end_key].append(record.observers[0].date_observation[1])
            else:
                if record.observers[0].date_observation is None:
                    param_dict[COLUMN_HEADERS.date_observation_key].append(None)
                else:
                    param_dict[COLUMN_HEADERS.date_observation_key].append(record.observers[0].date_observation)
        if COLUMN_HEADERS.amended_key in used_keys:
            param_dict[COLUMN_HEADERS.amended_key].append(record.observers[0].amended)
        if COLUMN_HEADERS.name_of_contest_key in used_keys:
            param_dict[COLUMN_HEADERS.name_of_contest_key].append(record.appointment.name_of_contest)

        # central_committee_block
        if COLUMN_HEADERS.central_committee_signature_keys is not None:
            if isinstance(record.signatures, CentralCommitteeSignaturesRecord):
                if COLUMN_HEADERS.central_committee_signature_keys[0] in used_keys:
                    param_dict[COLUMN_HEADERS.central_committee_signature_keys[0]].append(record.signatures.signatures[0])
                if COLUMN_HEADERS.central_committee_signature_keys[1] in used_keys:
                    param_dict[COLUMN_HEADERS.central_committee_signature_keys[1]].append(record.signatures.signatures[1])
                if COLUMN_HEADERS.county_or_state_key in used_keys:
                    param_dict[COLUMN_HEADERS.county_or_state_key].append(record.signatures.county_or_state_name)
                if COLUMN_HEADERS.party_name_key in used_keys:
                    param_dict[COLUMN_HEADERS.party_name_key].append(record.signatures.party_name)
            else:
                if COLUMN_HEADERS.central_committee_signature_keys[0] in used_keys:
                    param_dict[COLUMN_HEADERS.central_committee_signature_keys[0]].append(None)
                if COLUMN_HEADERS.central_committee_signature_keys[1] in used_keys:
                    param_dict[COLUMN_HEADERS.central_committee_signature_keys[1]].append(None)
                if COLUMN_HEADERS.county_or_state_key in used_keys:
                    param_dict[COLUMN_HEADERS.county_or_state_key].append(None)
                if COLUMN_HEADERS.party_name_key in used_keys:
                    param_dict[COLUMN_HEADERS.party_name_key].append(None)
        # candidates_block
        if COLUMN_HEADERS.candidate_signature_keys is not None:
            for index, signature_key in enumerate(COLUMN_HEADERS.candidate_signature_keys):
                if isinstance(record.signatures, CandidateSignatureRecord):
                    if signature_key in used_keys:
                        param_dict[signature_key].append(record.signatures.signatures[index])
                else:
                    if signature_key in used_keys:
                        param_dict[signature_key].append(None)

        # ballot_committee_block
        if COLUMN_HEADERS.ballot_committee_signature_keys is not None:
            if isinstance(record.signatures, BallotCommitteeSignatureRecord):
                for index, signature_key in enumerate(COLUMN_HEADERS.ballot_committee_signature_keys):
                    if signature_key in used_keys:
                        param_dict[signature_key].append(record.signatures.signatures[index])
                if COLUMN_HEADERS.stance_key in used_keys:
                    param_dict[COLUMN_HEADERS.stance_key].append(record.signatures.stance)
                if COLUMN_HEADERS.issue_key in used_keys:
                    param_dict[COLUMN_HEADERS.issue_key].append(record.signatures.issue)
                if COLUMN_HEADERS.committee_key in used_keys:
                    param_dict[COLUMN_HEADERS.committee_key].append(record.signatures.committee)
            else:
                for index, signature_key in enumerate(COLUMN_HEADERS.ballot_committee_signature_keys):
                    if signature_key in used_keys:
                        param_dict[signature_key].append(None)
                if COLUMN_HEADERS.stance_key in used_keys:
                    param_dict[COLUMN_HEADERS.stance_key].append(None)
                if COLUMN_HEADERS.issue_key in used_keys:
                    param_dict[COLUMN_HEADERS.issue_key].append(None)
                if COLUMN_HEADERS.committee_key in used_keys:
                    param_dict[COLUMN_HEADERS.committee_key].append(None)
    return pd.DataFrame.from_dict(param_dict)