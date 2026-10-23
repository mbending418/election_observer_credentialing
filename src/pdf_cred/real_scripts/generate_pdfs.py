"""
generate_pdfs.py

generate PDFs based on the entries in 'data'
"""

import os
import json
import click
import shutil
import typing
import pandas as pd
from datetime import datetime

from pdf_cred.datatypes.config_specs import ObserverCSVSpec, FormLineLengthSpec
from pdf_cred.datatypes.field_locations import (
    ObserverFormALocations,
    ObserverFormBLocations,
)
from pdf_cred.datatypes.email import CountyEmailRecordCollection
from pdf_cred.datatypes.record_definitions import (
    CentralCommitteeSignaturesRecord,
    SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.compound_records import FormRecord
from pdf_cred.datatypes.lbj_records import LBJObserverRecord
from pdf_cred.datatypes.typing import FORM_OPTIONS
from pdf_cred.form_signers import FormASigner, FormBSigner
from pdf_cred.data_preprocessing import (
    observer_form_record_generator,
    certificate_record_generator,
    notice_record_generator,
)
from pdf_cred.utils.logging import log_summary
from pdf_cred.utils.path import path_utils
from pdf_cred.utils.form_configs import get_form_config


def sign_forms_using_spec(
    data: str,
    config: str = "default.json",
    form: FORM_OPTIONS = "214-a",
    date: datetime = datetime.today(),
    output_folder: str = ".",
    signature_folder: str = ".",
    email_record: None | str = None,
    skip_unamended_forms: bool = False,
):
    """
    Load a CSV and then Create a bunch of PDFs automatically using an observer_form_record_generator

    :param data: the CSV of observers the CSV of observers in the 'data' folder
    :param config: the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder (default: default.json)
    :param form: which FORM to use. e.g. "214-a" (default: 214-a)
    :param date: The date you want for 'today's date' on the form (default: today's date)
    :param output_folder: the folder in 'output' to save the output (default='.')
    :param signature_folder: the subfolder of "signatures" where the signatures live (default=".")
    :param email_record: the email record file in the 'email_records' directory (default=None)
    :param skip_unamended_forms: set this to True to skip making forms that don't have any "Amended" boxes checked
    :return:
    """

    output_config_folder = os.path.join(
        path_utils.get_output_folder(), output_folder, "configs"
    )
    os.makedirs(output_config_folder, exist_ok=True)

    observer_df = pd.read_csv(path_utils.get_data_file(data))
    shutil.copyfile(
        path_utils.get_data_file(data), os.path.join(output_config_folder, "data.csv")
    )

    with open(path_utils.get_csv_config(config), "r") as jf:
        csv_spec = ObserverCSVSpec(**json.load(jf))
    shutil.copyfile(
        path_utils.get_csv_config(config),
        os.path.join(output_config_folder, "csv_spec.json"),
    )
    observer_form_generator = observer_form_record_generator(
        df=observer_df, csv_spec=csv_spec
    )

    sign_forms(
        observer_form_generator,
        form=form,
        date=date,
        output_folder=output_folder,
        signature_folder=signature_folder,
        email_record=email_record,
        skip_unamended_forms=skip_unamended_forms,
    )


def sign_forms_using_lbj_export(
    lbj_data: str,
    form: FORM_OPTIONS = "214-a",
    date: datetime = datetime.today(),
    output_folder: str = ".",
    signature_folder: str = ".",
    email_record: None | str = None,
    skip_unamended_forms: bool = False,
):
    """
    Load an LBJ Export and then Create a bunch of PDFs automatically using an observer_form_record_generator

    :param lbj_data:  The LBJ export augmented with "Credential Authority", and "Amended"
    :param form: which FORM to use. e.g. "214-a" (default: 214-a)
    :param date: The date you want for 'today's date' on the form (default: today's date)
    :param output_folder: the folder in 'output' to save the output (default='.')
    :param signature_folder: the subfolder of "signatures" where the signatures live (default=".")
    :param email_record: the email record file in the 'email_records' directory (default=None)
    :param skip_unamended_forms: set this to True to skip making forms that don't have any "Amended" boxes checked
    :return:
    """

    output_config_folder = os.path.join(
        path_utils.get_output_folder(), output_folder, "configs"
    )
    os.makedirs(output_config_folder, exist_ok=True)

    shutil.copyfile(
        path_utils.get_data_file(lbj_data),
        os.path.join(output_config_folder, "lbj_data.csv"),
    )

    observer_form_generator = LBJObserverRecord.form_generator_from_csv(
        csv_file=path_utils.get_data_file(lbj_data), signatures_folder=signature_folder
    )

    sign_forms(
        observer_form_generator=observer_form_generator,
        form=form,
        date=date,
        output_folder=output_folder,
        signature_folder=signature_folder,
        email_record=email_record,
        skip_unamended_forms=skip_unamended_forms,
    )


def sign_forms(
    observer_form_generator: typing.Generator[FormRecord, None, None],
    form: FORM_OPTIONS = "214-a",
    date: datetime = datetime.today(),
    output_folder: str = ".",
    signature_folder: str = ".",
    email_record: None | str = None,
    skip_unamended_forms: bool = False,
):
    """
    Create a bunch of PDFs automatically using an observer_form_record_generator

    :param observer_form_generator: a generator yielding the FormRecords to use to create the Form
    :param form: which FORM to use. e.g. "214-a" (default: 214-a)
    :param date: The date you want for 'today's date' on the form (default: today's date)
    :param output_folder: the folder in 'output' to save the output (default='.')
    :param signature_folder: the subfolder of "signatures" where the signatures live (default=".")
    :param email_record: the email record file in the 'email_records' directory (default=None)
    :param skip_unamended_forms: set this to True to skip making forms that don't have any "Amended" boxes checked
    :return:
    """
    line_length_config = "default.json"  # TODO this could be configurable in the future

    log_summary.set_log(
        os.path.join(path_utils.get_output_folder(), output_folder, f"log.txt")
    )

    form_locations = get_form_config(form)

    if email_record is not None:
        with open(path_utils.get_email_record_file(email_record), "r") as jf:
            county_emails = CountyEmailRecordCollection(**json.load(jf))
    else:
        county_emails = CountyEmailRecordCollection(email_records=[])

    if isinstance(form_locations, ObserverFormALocations):
        for notice_record in notice_record_generator(observer_form_generator):
            name = (
                f"{notice_record.appointment.county}_{notice_record.signature_option}"
            )
            if notice_record.signature_option == "central_committee":
                if not isinstance(
                    notice_record.signatures, CentralCommitteeSignaturesRecord
                ):
                    raise TypeError(
                        f"ERROR: 'CentralCommitteeSignatureRecord' is required not '{type(notice_record.signatures)}'"
                    )
                name += f"_{notice_record.signatures.county_or_state_name}"
                if form_locations.central_committee_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'central_committee_signature_field'. Cannot use option 'central_committee'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif notice_record.signature_option == "candidates":
                if form_locations.candidate_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'candidate_signature_field'. Cannot use option 'candidates'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif notice_record.signature_option == "ballot_committee":
                if form_locations.ballot_committee_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'ballot_committee_signature_field'. Cannot use option 'ballot_committee'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif notice_record.signature_option == "single_candidate":
                if not isinstance(
                    notice_record.signatures, SingleCandidateSignatureRecord
                ):
                    raise TypeError(
                        f"ERROR: 'SingleCandidateSignatureRecord' is required not '{type(notice_record.signatures)}'"
                    )
                name += f"_{notice_record.signatures.candidate_name}"
                if form_locations.single_candidate_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'single_candidate_signature_field'. Cannot use option 'single_candidate'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            else:
                raise TypeError(
                    f"unknown 'signature_option' detected: {notice_record.signature_option}"
                )
            if skip_unamended_forms and not is_amended(notice_record):
                msg = f"WARNING: No Amended Checkboxes Checked. Skipping '{name}'"
                print(msg)
                log_summary.log(msg=msg)
                continue

            output_file = os.path.join(
                path_utils.get_output_folder(), output_folder, f"{name}_{form}.pdf"
            )
            index = 1
            while os.path.isfile(output_file):
                index += 1
                output_file = os.path.join(
                    path_utils.get_output_folder(),
                    output_folder,
                    f"{name}_{form}_{index}.pdf",
                )

            form_signer_a = FormASigner(
                form_locations=form_locations,
                form_record=notice_record,
                signature_folder=signature_folder,
                email=county_emails.get_county_email(
                    county=notice_record.appointment.county
                ),
                line_length_config=line_length_config,
            )
            form_signer_a.sign_form(
                date_today=date.date().strftime("%m/%d/%Y"), output_file=output_file
            )
    elif isinstance(form_locations, ObserverFormBLocations):
        with open(
            os.path.join(path_utils.get_line_length_config(line_length_config)), "r"
        ) as jf:
            spec = FormLineLengthSpec(**json.load(jf))
        precinct_line_length = spec.form215B_precinct_line

        for observer_record in certificate_record_generator(
            observer_form_generator,
            form_name=form_locations.form_name,
            precinct_line_length=precinct_line_length,
        ):
            name = observer_record.observers[0].name.replace('"', " ").replace("'", " ")
            if observer_record.signature_option == "central_committee":
                if not isinstance(
                    observer_record.signatures, CentralCommitteeSignaturesRecord
                ):
                    raise TypeError(
                        f"ERROR: 'CentralCommitteeSignatureRecord' is required not '{type(observer_record.signatures)}'"
                    )
                if form_locations.central_committee_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'central_committee_signature_field'. Cannot use option 'central_committee'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif observer_record.signature_option == "candidates":
                if form_locations.candidate_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'candidate_signature_field'. Cannot use option 'candidates'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif observer_record.signature_option == "ballot_committee":
                if form_locations.ballot_committee_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'ballot_committee_signature_field'. Cannot use option 'ballot_committee'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            elif observer_record.signature_option == "single_candidate":
                if not isinstance(
                    observer_record.signatures, SingleCandidateSignatureRecord
                ):
                    raise TypeError(
                        f"ERROR: 'SingleCandidateSignatureRecord' is required not '{type(observer_record.signatures)}'"
                    )
                if form_locations.single_candidate_signature_field is None:
                    msg = f"WARNING: '{form_locations.form_name}' has no field 'single_candidate_signature_field'. Cannot use option 'single_candidate'. Skipping '{name}'"
                    print(msg)
                    log_summary.log(msg=msg)
                    continue
            else:
                raise TypeError(
                    f"unknown 'signature_option' detected: {observer_record.signature_option}"
                )
            output_file = os.path.join(
                path_utils.get_output_folder(), output_folder, f"{name}_{form}.pdf"
            )
            index = 1
            while os.path.isfile(output_file):
                index += 1
                output_file = os.path.join(
                    path_utils.get_output_folder(),
                    output_folder,
                    f"{name}_{form}_{index}.pdf",
                )
            if skip_unamended_forms and not is_amended(observer_record):
                msg = f"WARNING: Observer is not Amended. Skipping '{name}'"
                print(msg)
                log_summary.log(msg=msg)
                continue
            form_signer_b = FormBSigner(
                form_locations=form_locations,
                form_record=observer_record,
                signature_folder=signature_folder,
            )
            form_signer_b.sign_form(
                date_today=date.date().strftime("%m/%d/%Y"), output_file=output_file
            )
    else:
        raise TypeError(f"Unknown Form Type: {form}")


def is_amended(form_record: FormRecord) -> bool:
    """
    return True if any of the observers have "amended" checked
    :param form_record: the FormRecord
    :return: whether this form has any "amended" checkboxes checked
    """
    for observer_record in form_record.observers:
        if observer_record.amended:
            return True
    return False


@click.command()
@click.option(
    "--data",
    "-d",
    "data",
    type=str,
    help="the CSV of observers in the 'data' folder",
    required=True,
)
@click.option(
    "--config",
    "-c",
    "config",
    type=str,
    help="the JSON representing the 'ObserverCSVSpec' in the 'csv_configs' folder (default= default.json)",
    default="default.json",
)
@click.option(
    "--form",
    "-f",
    "form",
    type=str,
    help="which FORM to use. e.g. 214-a",
    default="214-a",
)
@click.option(
    "--today_date",
    "-t",
    "date",
    type=click.DateTime(formats=["%m/%d/%Y"]),
    default=datetime.today(),
    help="What you want on the 'Today's Date' Line (default=today's date)",
)
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=str,
    default=".",
    help="the folder in 'output' to save the output (default='.')",
)
@click.option(
    "--signatures",
    "-s",
    "signature_folder",
    type=str,
    default=".",
    help='the subfolder of "signatures" where the signatures live (default=".")',
)
@click.option(
    "--email_record",
    "-e",
    "email_record",
    type=str,
    default=None,
    help="the email record file (who to send PDFs to) in the 'email_records' directory (default=None)",
)
@click.option(
    "--skip_unamended_forms",
    "-a",
    "skip_unamended_forms",
    type=bool,
    default=False,
    help="set this flag to skip making forms that don't have any 'Amended' boxes checked",
    is_flag=True,
)
def run_sign_forms_using_spec(
    data: str,
    config: str,
    form: str,
    date: datetime,
    output_folder: str,
    signature_folder: str,
    email_record: None | str,
    skip_unamended_forms: bool,
):
    """
    click command line utility to sign the form
    """
    os.makedirs(
        os.path.join(path_utils.get_output_folder(), output_folder), exist_ok=True
    )
    if form in typing.get_args(FORM_OPTIONS):
        form = typing.cast(FORM_OPTIONS, form)
        sign_forms_using_spec(
            data=data,
            config=config,
            form=form,
            date=date,
            output_folder=output_folder,
            signature_folder=signature_folder,
            email_record=email_record,
            skip_unamended_forms=skip_unamended_forms,
        )
    else:
        raise TypeError(f"Unknown Form Type: {form}")


@click.command()
@click.option(
    "--lbj_data",
    "-d",
    "lbj_data",
    type=str,
    help='The LBJ export in the "data" folder augmented with "Credential Authority", and "Amended"',
    required=True,
)
@click.option(
    "--form",
    "-f",
    "form",
    type=str,
    help="which FORM to use. e.g. 214-a",
    default="214-a",
)
@click.option(
    "--today_date",
    "-t",
    "date",
    type=click.DateTime(formats=["%m/%d/%Y"]),
    default=datetime.today(),
    help="What you want on the 'Today's Date' Line (default=today's date)",
)
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=str,
    default=".",
    help="the folder in 'output' to save the output (default='.')",
)
@click.option(
    "--signatures",
    "-s",
    "signature_folder",
    type=str,
    default=".",
    help='the subfolder of "signatures" where the signatures live (default=".")',
)
@click.option(
    "--email_record",
    "-e",
    "email_record",
    type=str,
    default=None,
    help="the email record file (who to send PDFs to) in the 'email_records' directory (default=None)",
)
@click.option(
    "--skip_unamended_forms",
    "-a",
    "skip_unamended_forms",
    type=bool,
    default=False,
    help="set this flag to skip making forms that don't have any 'Amended' boxes checked or observers without the 'Amended' Flag",
    is_flag=True,
)
def run_sign_forms_using_lbj(
    lbj_data: str,
    form: str,
    date: datetime,
    output_folder: str,
    signature_folder: str,
    email_record: None | str,
    skip_unamended_forms: bool,
):
    """
    click command line utility to sign the form using LBJ export

    The LBJ Export needs to be augmented with "Credential Authority", and "Amended"
    """
    os.makedirs(
        os.path.join(path_utils.get_output_folder(), output_folder), exist_ok=True
    )
    if form in typing.get_args(FORM_OPTIONS):
        form = typing.cast(FORM_OPTIONS, form)
        sign_forms_using_lbj_export(
            lbj_data=lbj_data,
            form=form,
            date=date,
            output_folder=output_folder,
            signature_folder=signature_folder,
            email_record=email_record,
            skip_unamended_forms=skip_unamended_forms,
        )
    else:
        raise TypeError(f"Unknown Form Type: {form}")
