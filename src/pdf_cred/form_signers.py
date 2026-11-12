"""
form_signers.py

File containing the signer objects that run the PDF Signing Code

The two main signer objects are:

FormASigner: the signer for the A series of Forms

FormBSigner: the signer for the B series of Forms

src/pdf_cred/demo_scripts/pdf_generation.py shows some quick demos on how these objects are used
generally you will initialize the object then use the .sign_form() method

src/pdf_cred/demo_scripts/generate_pdf_from_csv.py also shows how to use these objects
by loading the data from CSV then signing the PDFS
"""

import traceback
import os
import json
import pymupdf
from typing import Generator
from functools import cached_property
from pydantic import BaseModel, Field
from pdf_cred.datatypes.config_specs import FormLineLengthSpec
from pdf_cred.datatypes.field_locations import (
    ObserverFormBase,
    ObserverFormALocations,
    ObserverFormBLocations,
    ObserverAppointeeField,
)
from pdf_cred.datatypes.record_definitions import (
    ObserverRecord,
    CentralCommitteeSignaturesRecord,
    CandidateSignatureRecord,
    BallotCommitteeSignatureRecord,
    ObserverPrecinctRecord,
    SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.compound_records import (
    FormRecord,
    LineLengthExceededError,
    FormManifest,
)
from pdf_cred.utils.path import path_utils
from pdf_cred.datatypes.typing import SIGN_OPTIONS
from pdf_cred.utils.logging import log_summary, log_error


class FormSignerBase(BaseModel):
    """
    FormSignerBase
    Base Signer for signing Election Observer PDFs

    Attributes:
        form_locations: (ObserverFormBase) data model storing locations of different form locations
        form_record: (FormRecord) data model storing the information to include on the form
        signature_folder: (str) [default='.'] Optional signature folder to indicate what subfolder of "signatures" the files are in
        line_length_config: (str) [default='default.json'] the JSON file in line_length_configs to load the FormLineLengthSpec
    """

    form_locations: ObserverFormBase
    form_record: FormRecord
    signature_folder: str = Field(default=".")
    line_length_config: str = Field(default="default.json")

    @cached_property
    def font(self) -> pymupdf.Font:
        return pymupdf.Font("Helvetica")

    @cached_property
    def text_color(self) -> tuple[int, int, int]:
        return 0, 0, 0  # (0,0,0) means the color of the text is black

    @cached_property
    def pdf_document(self) -> pymupdf.Document:
        blank_form = path_utils.get_sos_form(self.form_locations.form_name + ".pdf")
        return pymupdf.open(blank_form)

    def _validate_options(self, signature_option: SIGN_OPTIONS):
        if signature_option == "central_committee":
            if not isinstance(
                self.form_record.signatures, CentralCommitteeSignaturesRecord
            ):
                raise TypeError(
                    f"Cannot use option 'central_committee'. signatures field needs to be of type CentralCommitteeSignaturesRecord not: {type(self.form_record.signatures)}"
                )
            if self.form_locations.central_committee_signature_field is None:
                raise ValueError(
                    f"Cannot use option 'central_committee'. Form Definition is missing CentralCommitteeSignaturesField: {self.form_locations.form_name}"
                )
        elif signature_option == "candidates":
            if not isinstance(self.form_record.signatures, CandidateSignatureRecord):
                raise TypeError(
                    f"Cannot use option 'candidates'. signatures field needs to be of type CandidateSignaturesRecord not: {type(self.form_record.signatures)}"
                )
            if self.form_locations.candidate_signature_field is None:
                raise ValueError(
                    f"Cannot use option 'candidates'. Form Definition is missing CandidateSignaturesField: {self.form_locations.form_name}"
                )
        elif signature_option == "ballot_committee":
            if not isinstance(
                self.form_record.signatures, BallotCommitteeSignatureRecord
            ):
                raise TypeError(
                    f"Cannot use option 'ballot_committee'. signatures field needs to be of type BallotCommitteeSignaturesRecord not: {type(self.form_record.signatures)}"
                )
            if self.form_locations.ballot_committee_signature_field is None:
                raise ValueError(
                    f"Cannot use option 'ballot_committee'. Form Definition is missing BallotCommitteeSignaturesField: {self.form_locations.form_name}"
                )
        elif signature_option == "single_candidate":
            if not isinstance(
                self.form_record.signatures, SingleCandidateSignatureRecord
            ):
                raise TypeError(
                    f"Cannot use option 'single_candidate'. signatures field needs to be of type SingleCandidateSignatureRecord not: {type(self.form_record.signatures)}"
                )
            if self.form_locations.single_candidate_signature_field is None:
                raise ValueError(
                    f"Cannot use option 'single_candidate'. Form Definition is missing SingleCandidateSignaturesField: {self.form_locations.form_name}"
                )
        else:
            raise TypeError(f"unknown signature option detected: {signature_option}")

    def add_date_text(self, date: str):
        """
        Fill the "Today's Date" Field on the form
        :param date: today's date

        Fills in the Following Fields::

            "Today's Date"

        :return:
        """
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # Add text for "Today's Date"
        text_writer.append(
            pos=self.form_locations.date_today, text=date, font=self.font
        )
        text_writer.write_text(self.pdf_document[0])

    def add_central_committee_signature_text(self):
        """
        Fill out text for the Signature Block in the "Central Committee" Block

        Fills in the Following Fields::

            "Name of County or State"

            "Name of Political Party"

            "Check Box"

        :return:
        """
        if self.form_locations.central_committee_signature_field is None:
            raise ValueError(
                f"Cannot use option 'central_committee'. Form Definition is missing CentralCommitteeSignaturesField: {self.form_locations.form_name}"
            )
        if not isinstance(
            self.form_record.signatures, CentralCommitteeSignaturesRecord
        ):
            raise TypeError(
                f"Cannot use option 'central_committee'. signatures field needs to be of type CentralCommitteeSignaturesRecord not: {type(self.form_record.signatures)}"
            )
        central_committee_signature_field = (
            self.form_locations.central_committee_signature_field
        )
        central_committee_signature_record = self.form_record.signatures
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # add text for "Name of County or State"
        text_writer.append(
            pos=central_committee_signature_field.county_or_state_name,
            text=central_committee_signature_record.county_or_state_name,
            font=self.font,
        )
        # add text for "Name of Political Party"
        text_writer.append(
            pos=central_committee_signature_field.party_name,
            text=central_committee_signature_record.party_name,
            font=self.font,
        )
        # add X for "Check Box" of this section
        text_writer.append(
            pos=central_committee_signature_field.check_box,
            text="X",
            font=self.font,
        )
        text_writer.write_text(self.pdf_document[0])

    def add_central_committee_signatures(self):
        """
        Fill out Signatures to the Signature Block in the "Central Committee" Block

        Fills in the Following Fields::

            "Chairperson"

            "Secretary"

        :return:
        """
        if len(self.form_record.signatures.signatures) != 2:
            raise ValueError(
                f"Expected 2 signatures for Central Committee Block, found {len(self.form_record.signatures.signatures)}"
            )
        if self.form_locations.central_committee_signature_field is None:
            raise ValueError(
                f"Cannot use option 'central_committee'. Form Definition is missing CentralCommitteeSignaturesField: {self.form_locations.form_name}"
            )
        central_committee_signature_field = (
            self.form_locations.central_committee_signature_field
        )
        page = self.pdf_document[0]
        # add signature to "Chairperson"
        page.insert_image(
            central_committee_signature_field.chairperson_signature,
            filename=path_utils.get_signature_file(
                os.path.join(
                    self.signature_folder, self.form_record.signatures.signatures[0]
                )
            ),
        )
        # add signature for "Secretary"
        page.insert_image(
            central_committee_signature_field.secretary_signature,
            filename=path_utils.get_signature_file(
                os.path.join(
                    self.signature_folder, self.form_record.signatures.signatures[1]
                )
            ),
        )

    def add_candidate_text(self):
        """
        Fill out text for the Signature Block in the "Candidates" Block

        Fills in the Following Fields::

            "Check Box"

        :return:
        """
        if self.form_locations.candidate_signature_field is None:
            raise ValueError(
                f"Cannot use option 'candidates'. Form Definition is missing CandidateSignaturesField: {self.form_locations.form_name}"
            )
        candidate_signature_field = self.form_locations.candidate_signature_field
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # add X for "Check Box" of this section
        text_writer.append(
            pos=candidate_signature_field.check_box,
            text="X",
            font=self.font,
        )
        text_writer.write_text(self.pdf_document[0])

    def add_candidate_signatures(self):
        """
        Fill out Signatures to the Signature Block in the "Candidates" Block

        Fills in the Following Fields::

            "Candidate 1"

            "Candidate 2"

            etc.

        :return:
        """
        if self.form_locations.candidate_signature_field is None:
            raise ValueError(
                f"Cannot use option 'candidates'. Form Definition is missing CandidateSignaturesField: {self.form_locations.form_name}"
            )
        candidate_signature_field = self.form_locations.candidate_signature_field
        page = self.pdf_document[0]
        if len(self.form_record.signatures.signatures) < 5:
            raise ValueError(
                f"A minimum of 5 signatures is required for Candidate Signatures Block, found {len(self.form_record.signatures.signatures)}"
            )
        if len(self.form_record.signatures.signatures) > len(
            candidate_signature_field.candidate_signatures
        ):
            raise ValueError(
                f"More Signatures found ({len(self.form_record.signatures.signatures)}) than there are slots in the Candidate Signatures Block: ({len(self.form_locations.candidate_signature_field.candidate_signatures)})"
            )

        # add signatures for each candidate slot
        for index, candidate_signature in enumerate(
            self.form_record.signatures.signatures
        ):
            page.insert_image(
                candidate_signature_field.candidate_signatures[index],
                filename=path_utils.get_signature_file(
                    os.path.join(self.signature_folder, candidate_signature)
                ),
            )

    def add_ballot_committee_text(self):
        """
        Fill out text for the Signature Block in the "Ballot Committee" Block

        Fills in the Following Fields::

            "'Supporting' or 'Opposing'"
            "Name of Ballot Issue"
            "Name of Committee if Applicable"

        :return:
        """
        if not isinstance(self.form_record.signatures, BallotCommitteeSignatureRecord):
            raise TypeError(
                f"Cannot use option 'ballot_committee'. signatures field needs to be of type SingleCandidateSignatureRecord not: {type(self.form_record.signatures)}"
            )
        if self.form_locations.ballot_committee_signature_field is None:
            raise ValueError(
                f"Cannot use option 'single_candidate'. Form Definition is missing SingleCandidateSignatureField: {self.form_locations.form_name}"
            )
        ballot_committee_signature_field = (
            self.form_locations.ballot_committee_signature_field
        )
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # add X for "Check Box" of this section
        text_writer.append(
            pos=ballot_committee_signature_field.check_box,
            text="X",
            font=self.font,
        )

        # add text for "'Supporting' or 'Opposing'"
        text_writer.append(
            pos=ballot_committee_signature_field.committee_stance,
            text=self.form_record.signatures.stance,
            font=self.font,
        )

        # add text for "Name of Ballot Issue"
        text_writer.append(
            pos=ballot_committee_signature_field.committee_issue,
            text=self.form_record.signatures.issue,
            font=self.font,
        )

        # add text for "Name of Committee if Applicable", if present in SignatureRecord
        if self.form_record.signatures.committee is not None:
            text_writer.append(
                pos=ballot_committee_signature_field.committee_name,
                text=self.form_record.signatures.committee,
                font=self.font,
            )
        text_writer.write_text(self.pdf_document[0])

    def add_ballot_committee_signatures(self):
        """
        Fill out Signatures to the Signature Block in the "Ballot Committee" Block

        Fills in the Following Fields::

            "Chairperson"

            OR

            "Committee Member 1"

            "Committee Member 2"

            etc.

        :return:
        """
        if not isinstance(self.form_record.signatures, BallotCommitteeSignatureRecord):
            raise TypeError(
                f"Cannot use option 'ballot_committee'. signatures field needs to be of type BallotCommitteeSignaturesRecord not: {type(self.form_record.signatures)}"
            )
        if self.form_locations.ballot_committee_signature_field is None:
            raise ValueError(
                f"Cannot use option 'ballot_committee'. Form Definition is missing BallotCommitteeSignaturesField: {self.form_locations.form_name}"
            )
        ballot_committee_signature_field = (
            self.form_locations.ballot_committee_signature_field
        )
        page = self.pdf_document[0]

        if (
            ballot_committee_signature_field.committee_signatures is None
            and ballot_committee_signature_field.chair_signature is None
        ):
            raise ValueError(
                f"Form Config '{self.form_locations.form_name}' is Misconfigured. Need to include exactly one of: 'committee_signatures' | 'chair_signatures'"
            )
        elif ballot_committee_signature_field.committee_signatures is not None:
            if (
                self.form_record.signatures.signatures is None
                or len(self.form_record.signatures.signatures) == 0
            ):
                raise ValueError(
                    f"No Signatures found for the Ballot Committee Signatures Block"
                )
            if len(self.form_record.signatures.signatures) > len(
                ballot_committee_signature_field.committee_signatures
            ):
                raise ValueError(
                    f"More Signatures found ({len(self.form_record.signatures.signatures)}) than there are slots in the Ballot Committee Signatures Block: ({len(ballot_committee_signature_field.committee_signatures)})"
                )

            # add signatures for each committee member slot
            for index, ballot_committee_signature in enumerate(
                self.form_record.signatures.signatures
            ):
                page.insert_image(
                    ballot_committee_signature_field.committee_signatures[index],
                    filename=path_utils.get_signature_file(
                        os.path.join(self.signature_folder, ballot_committee_signature)
                    ),
                )
        elif ballot_committee_signature_field.chair_signature is not None:
            if self.form_record.signatures.chair_signature is None:
                raise ValueError(
                    f"Form '{self.form_locations.form_name}' with option 'ballot_committee' missing required field in BallotCommitteeSignatureRecord: 'Chair Signature'"
                )
            # add Chairperson Signature
            page.insert_image(
                ballot_committee_signature_field.chair_signature,
                filename=path_utils.get_signature_file(
                    os.path.join(
                        self.signature_folder,
                        self.form_record.signatures.chair_signature,
                    )
                ),
            )
        else:
            raise ValueError(
                f"Form Config '{self.form_locations.form_name}' is Misconfigured. Need to include exactly one of: 'committee_signatures' | 'chair_signatures'"
            )

    def add_single_candidate_text(self):
        """
        Fill out text for the Signature Block in the "Single Candidate" Block

        Fills in the Following Fields::

            "Check Box"
            "Candidate Name"

        :return:
        """
        if not isinstance(self.form_record.signatures, SingleCandidateSignatureRecord):
            raise TypeError(
                f"Cannot use option 'single_candidate'. signatures field needs to be of type SingleCandidateSignatureRecord not: {type(self.form_record.signatures)}"
            )
        if self.form_locations.single_candidate_signature_field is None:
            raise ValueError(
                f"Cannot use option 'single_candidate'. Form Definition is missing SingleCandidateSignatureField: {self.form_locations.form_name}"
            )
        candidate_signature_field = self.form_locations.single_candidate_signature_field
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # add X for "Check Box" of this section
        text_writer.append(
            pos=candidate_signature_field.check_box,
            text="X",
            font=self.font,
        )

        # add text for "Name of Candidate"
        text_writer.append(
            pos=candidate_signature_field.candidate_name,
            text=self.form_record.signatures.candidate_name,
            font=self.font,
        )
        text_writer.write_text(self.pdf_document[0])

    def add_single_candidate_signatures(self):
        """
        Fill out Signatures to the Signature Block in the "Single Candidate" Block

        Fills in the Following Fields::

            "Candidate"

        :return:
        """
        if self.form_locations.single_candidate_signature_field is None:
            raise ValueError(
                f"Cannot use option 'single_candidate'. Form Definition is missing SingleCandidateSignaturesField: {self.form_locations.form_name}"
            )
        candidate_signature_field = self.form_locations.single_candidate_signature_field
        page = self.pdf_document[0]
        if len(self.form_record.signatures.signatures) != 1:
            raise ValueError(
                f"Exactly 1 signature is required for Single Candidate Signatures Block, found: {len(self.form_record.signatures.signatures)}"
            )

        # add signatures for each candidate slot
        page.insert_image(
            candidate_signature_field.candidate_signature,
            filename=path_utils.get_signature_file(
                os.path.join(
                    self.signature_folder, self.form_record.signatures.signatures[0]
                )
            ),
        )

    def validate_signer(self, exit_on_warning: bool):
        """
        run the methods to check this is a valid signer
        first run ._validate_options to check if the signer is properly configured
        then run .validate_line_length to make sure none of the fields are too big for the form

        :param exit_on_warning: set to True to have the program exit if it runs into a line length warning
        :return:
        """
        self._validate_options(self.form_record.signature_option)
        try:
            self.form_record.validate_line_length(self.line_length_config)
        except LineLengthExceededError as e:
            if exit_on_warning:
                raise e
            else:
                log_error.log(
                    msg=f"LINE LENGTH ERROR | {e} \n {traceback.format_exc()}"
                )

    def add_common_fields(self, date_today: str):
        """
        add the fields that are common to all forms
        specially the fields
            Today's Date
            The Signature Block

        :param date_today: today's date
        :return:
        """
        self.add_date_text(date_today)

        # add signature field
        if self.form_record.signature_option == "central_committee":
            self.add_central_committee_signature_text()
            self.add_central_committee_signatures()
        elif self.form_record.signature_option == "candidates":
            self.add_candidate_text()
            self.add_candidate_signatures()
        elif self.form_record.signature_option == "ballot_committee":
            self.add_ballot_committee_text()
            self.add_ballot_committee_signatures()
        elif self.form_record.signature_option == "single_candidate":
            self.add_single_candidate_text()
            self.add_single_candidate_signatures()
        else:
            raise TypeError(
                f"unknown signature option detected: {self.form_record.signature_option}"
            )


class FormASigner(FormSignerBase):
    """
    FormASigner
    Signer for signing Election Observer Form A PDFs

    Usage:
        Initialize this object then use: ".sign_form(date_today: str, output_file: str)" to generate the PDF

    Attributes:
        form_locations: (ObserverFormALocations) data model storing locations of different form locations
        form_record: (FormRecord) data model storing the information to include on the form
        email: (None | str | list[str]) the optional email address or addresses to indicate where this should be emailed to
    """

    form_locations: ObserverFormALocations
    email: None | str | list[str] = Field(default=None)

    def form_slot_generator(
        self,
    ) -> Generator[tuple[pymupdf.Page, ObserverAppointeeField], None, None]:
        """
        the form_slot_generator automatically figures out the next page and spot on the page
        to put the next observer appointee information

        The Generator yields a pymupdf.Page object and a ObserverAppointeeField object
        the Page object is what Page of the form we are on
        the ObserverAppointeeField object represents which locations on the Form to put info
        :return: Tuple[Page,ObserverAppointeeField] representing the Page and the location on the Page
        """
        for page_number in range(
            1, 1000
        ):  # TODO: come up with better solution than a hard cap (or at least document)
            self.pdf_document.fullcopy_page(pno=page_number)
            for observer_appointee_field in self.form_locations.observer_appointees:
                yield self.pdf_document[page_number], observer_appointee_field

    def observer_generator(self) -> Generator[ObserverRecord, None, None]:
        """
        the observer_generator automatically figures out the next observer record to put on the page

        The Generator will yield an ObserverRecord with the info for the observer

        If an observer has more than 3 precincts the generator will automatically break those up
        in groups of 3 so that the precincts don't run off the edge of the line
        :return: ObserverRecord representing a record of information for One Observer
        """
        with open(
            os.path.join(path_utils.get_line_length_config(self.line_length_config)),
            "r",
        ) as jf:
            spec = FormLineLengthSpec(**json.load(jf))

        for observer_record in self.form_record.observers:
            if (
                observer_record.precinct_records is None
                or self.form_locations.form_name != "215-a"
            ):
                yield observer_record
            else:
                for precinct_record in observer_record.precinct_records:
                    longest_precinct = max(
                        [len(precinct) for precinct in precinct_record.precincts]
                    )
                    k = max(
                        [spec.form215A_precinct_line // longest_precinct, 1]
                    )  # how big each grouping is
                    for precinct_groups in [
                        precinct_record.precincts[i : i + k]
                        for i in range(0, len(precinct_record.precincts), k)
                    ]:
                        individual_precinct_record = ObserverPrecinctRecord(
                            city=precinct_record.city, precincts=precinct_groups
                        )
                        yield ObserverRecord(
                            name=observer_record.name,
                            address=observer_record.address,
                            precinct_records=[individual_precinct_record],
                            date_observation=observer_record.date_observation,
                            amended=observer_record.amended,
                        )

    def add_appointment_text(self):
        """
        Fill out text for the part of the form reading:
        "hereby appoint the following person(s)..."

        Fills in the Following Fields::

            "Name of County"

            "Date of Election"

            "Name of Contest" (if required by form)

        :return:
        """
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # Add text for "County"
        text_writer.append(
            pos=self.form_locations.specify_appointment.county,
            text=self.form_record.appointment.county,
            font=self.font,
        )
        # Add text for "Date of Election"
        text_writer.append(
            pos=self.form_locations.specify_appointment.date_election,
            text=self.form_record.appointment.date_election,
            font=self.font,
        )
        # Add text for "Name of Contest" if required by form
        if self.form_locations.specify_appointment.name_of_contest is not None:
            if self.form_record.appointment.name_of_contest is None:
                raise ValueError(
                    f"Form {self.form_locations.form_name} requires 'name of contest' but isn't present for appointment record for {self.form_record.appointment}"
                )
            text_writer.append(
                pos=self.form_locations.specify_appointment.name_of_contest,
                text=self.form_record.appointment.name_of_contest,
                font=self.font,
            )
        text_writer.write_text(self.pdf_document[0])

    def add_observers_text_single_page(self):
        """
        Fill out the information about the observer for a form with a single observer

        Fills in the Following Fields::

            "Name"

            "Address"

            "Substitution/Amended Checkbox"

        :return:
        """
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # Add text for "Name"
        text_writer.append(
            pos=self.form_locations.observer_appointees[0].name,
            text=self.form_record.observers[0].name,
            font=self.font,
        )
        # Add text for "Address"
        if self.form_record.observers[0].address is None:
            raise ValueError(
                f"Form {self.form_locations.form_name} requires 'address' but isn't present for observer record for {self.form_record.observers[0].name}"
            )
        elif isinstance(self.form_record.observers[0].address, str):
            text_writer.append(
                pos=self.form_locations.observer_appointees[0].address_line_2,
                text=self.form_record.observers[0].address,
                font=self.font,
            )
        elif isinstance(self.form_record.observers[0].address, tuple):
            text_writer.append(
                pos=self.form_locations.observer_appointees[0].address_line_1,
                text=self.form_record.observers[0].address[0],
                font=self.font,
            )
            text_writer.append(
                pos=self.form_locations.observer_appointees[0].address_line_2,
                text=self.form_record.observers[0].address[1],
                font=self.font,
            )
        else:
            raise Exception(
                f"Unexpected datatype for 'address' for '{self.form_record.observers[0].name}'. Expected 'str' or 'tuple[str,str]'. Got: {type(self.form_record.observers[0].address)}"
            )
        # Add X for "Substitution/Amended Checkbox" if required
        if (
            self.form_locations.observer_appointees[0].amendment_check_box is not None
            and self.form_record.observers[0].amended is not None
            and self.form_record.observers[0].amended
        ):
            text_writer.append(
                pos=self.form_locations.observer_appointees[0].amendment_check_box,
                text="X",
                font=self.font,
            )
        text_writer.write_text(self.pdf_document[0])

    def add_observers_text_multipage(self):
        """
        Fill out the information about the observer for a form with a multiple observer

        Fills in the Following Fields::

            "Name"

            "Address"

            "Precinct(s)" (if required by form)

            "Date(s)" (if required by form)

            "Substitution/Amended Checkbox"

        :return:
        """
        form_slot_generator = self.form_slot_generator()
        for observer in self.observer_generator():
            page, observer_appointee_field = next(form_slot_generator)
            text_writer = pymupdf.TextWriter(page.rect, color=self.text_color)
            # Add text for "Name"
            text_writer.append(
                pos=observer_appointee_field.name, text=observer.name, font=self.font
            )
            # Add text for "Address"
            if observer.address is None:
                raise ValueError(
                    f"Form {self.form_locations.form_name} requires 'address' but isn't present for observer record for '{observer.name}'"
                )
            elif isinstance(observer.address, str):
                text_writer.append(
                    pos=observer_appointee_field.address_line_2,
                    text=observer.address,
                    font=self.font,
                )
            elif isinstance(observer.address, tuple):
                text_writer.append(
                    pos=observer_appointee_field.address_line_1,
                    text=observer.address[0],
                    font=self.font,
                )
                text_writer.append(
                    pos=observer_appointee_field.address_line_2,
                    text=observer.address[1],
                    font=self.font,
                )
            else:
                raise Exception(
                    f"Unexpected datatype for 'address' for '{observer.name}'. Expected 'str' or 'tuple[str,str]'. Got: {type(observer.address)}"
                )
            if self.form_locations.form_name == "215-a":
                # Add text for "Precinct(s)"
                if (
                    observer.precinct_records is None
                    or len(observer.precinct_records) == 0
                ):
                    raise ValueError(
                        f"Form {self.form_locations.form_name} requires 'precinct' but isn't present for observer record for '{observer.name}'"
                    )
                text_writer.append(
                    pos=observer_appointee_field.precinct_or_date_line_2,
                    text=", ".join(observer.precinct_records[0].precincts),
                    font=self.font,
                    fontsize=6,
                )
                text_writer.append(
                    pos=observer_appointee_field.precinct_or_date_line_1,
                    text=observer.precinct_records[0].city,
                    font=self.font,
                    fontsize=6,
                )
            if self.form_locations.form_name in ["214-a", "216-a"]:
                # Add text for "Date(s)"
                if observer.date_observation is None:
                    raise ValueError(
                        f"Form {self.form_locations.form_name} requires 'date of observation' but isn't present for observer record for '{observer.name}'"
                    )
                elif isinstance(observer.date_observation, str):
                    text_writer.append(
                        pos=observer_appointee_field.precinct_or_date_line_1,
                        text=observer.date_observation,
                        font=self.font,
                    )
                elif isinstance(observer.date_observation, tuple):
                    text_writer.append(
                        pos=observer_appointee_field.precinct_or_date_line_1,
                        text=f"{observer.date_observation[0]} ->",
                        font=self.font,
                    )
                    text_writer.append(
                        pos=observer_appointee_field.precinct_or_date_line_2,
                        text=observer.date_observation[1],
                        font=self.font,
                    )
                else:
                    raise Exception(
                        f"Unexpected datatype for 'date_observation' for '{observer.name}'. Expected 'str' or 'tuple[str,str]'. Got: {type(observer.date_observation)}"
                    )

            # Add X for "Substitution/Amended Checkbox" if required
            if (
                observer_appointee_field.amendment_check_box is not None
                and observer.amended is not None
                and observer.amended
            ):
                text_writer.append(
                    pos=observer_appointee_field.amendment_check_box,
                    text="X",
                    font=self.font,
                )
            text_writer.write_text(page)

    def sign_form(
        self, date_today: str, output_file: str, exit_on_warning: bool = True
    ):
        """
        Run this method to actually produce the Signed Form A PDF

        :param date_today: The date to include in the "Today's Date" Field
        :param output_file: where to save the PDF
        :param exit_on_warning: set to True to have the program exit if it runs into a line length warning
        :return:
        """
        try:
            os.makedirs(os.path.split(output_file)[0], exist_ok=True)
            self.validate_signer(exit_on_warning=exit_on_warning)
            self.add_common_fields(date_today=date_today)

            self.add_appointment_text()
            if self.form_locations.form_name in ["214-a", "215-a", "216-a"]:
                self.add_observers_text_multipage()
            elif self.form_locations.form_name in ["217-a", "218-a", "219-a"]:
                self.add_observers_text_single_page()
            else:
                raise ValueError(
                    f"Form name not recognized: {self.form_locations.form_name}"
                )

            manifest = FormManifest(
                pdf_location=output_file,
                form_name=self.form_locations.form_name,
                email=self.email,
                form_record=self.form_record,
            )
            manifest_location = output_file.replace(".pdf", ".json")
            with open(manifest_location, "w") as jf:
                jf.write(manifest.model_dump_json(indent=4))
            log_summary.log(
                msg=f"Created '{self.form_locations.form_name}' Manifest at '{manifest_location}'"
            )

            self.pdf_document.save(output_file)
            log_summary.log(msg="=================================")
            log_summary.log(
                msg=f"Created '{self.form_locations.form_name}' PDF at '{output_file}'"
            )
            log_summary.log(
                msg=f"County of Appointment: {self.form_record.appointment.county}"
            )
            log_summary.log(msg=f"Observers Appointed:")
            for observer in self.form_record.observers:
                log_summary.log(msg=f"- {observer.name}")
            log_summary.log(msg="=================================")
        except LineLengthExceededError as e:
            log_error.log(msg=f"LINE LENGTH ERROR | {e} \n {traceback.format_exc()}")
        except TypeError as e:
            log_error.log(msg=f"OPTION ERROR | {e} \n {traceback.format_exc()}")
        except ValueError as e:
            log_error.log(msg=f"DATA ERROR | |{e} \n {traceback.format_exc()}")


class FormBSigner(FormSignerBase):
    """
    FormBSigner
    Signer for signing Election Observer Form B PDFs

    Usage:
        Initialize this object then use: ".sign_form(date_today: str, output_file: str)" to generate the PDF

    Attributes:
        form_locations: (ObserverFormBLocations) data model storing locations of different form locations
        form_record: (FormRecord) data model storing the information to include on the form
    """

    form_locations: ObserverFormBLocations

    def add_authorization_text(self):
        """
        Fill out text for the part of the form reading: "hereby appoint the following person(s)..."

        Fills in the Following Fields::

            "Name(s) of Observer(s)"

            "Name of County"

            "Name of Precinct" (if required by form)

            "Date of Election"

            "Name of Contest" (if required by form)

        :return:
        """
        text_writer = pymupdf.TextWriter(
            self.pdf_document[0].rect, color=self.text_color
        )
        # Add text for "Name(s) of Observer(s)"
        text_writer.append(
            pos=self.form_locations.observer_authorization.name,
            text=self.form_record.observers[0].name,
            font=self.font,
        )
        # Add text for "Name of County"
        text_writer.append(
            pos=self.form_locations.observer_authorization.county,
            text=self.form_record.appointment.county,
            font=self.font,
        )
        # Add text for "Name of Precinct" if required by form
        if self.form_locations.observer_authorization.precinct is not None:
            # add precinct
            if (
                self.form_record.observers[0].precinct_records is None
                or len(self.form_record.observers[0].precinct_records) == 0
                or len(self.form_record.observers[0].precinct_records[0].precincts) == 0
            ):
                raise ValueError(
                    f"Form {self.form_locations.form_name} requires 'precinct' but isn't present for observer: {self.form_record.observers[0].name}"
                )
            if len(self.form_record.observers[0].precinct_records) > 1:
                raise ValueError(
                    f"Form Record for '{self.form_locations.form_name}' requires a single precinct record: {self.form_record.observers[0].precinct_records}'"
                )
            precinct_record_city = (
                self.form_record.observers[0].precinct_records[0].city
            )
            precincts = [
                precinct
                for precinct in self.form_record.observers[0]
                .precinct_records[0]
                .precincts
            ]
            font_size = 6
            split = len(precincts) // 2
            first_precincts = precincts[:split]
            second_precincts = precincts[split:]
            # line 1
            if len(first_precincts) > 0:
                text_writer.append(
                    pos=(
                        self.form_locations.observer_authorization.precinct[0],
                        self.form_locations.observer_authorization.precinct[1]
                        - font_size,
                    ),
                    text=f"{precinct_record_city} {','.join(first_precincts)}",
                    font=self.font,
                    fontsize=font_size,
                )
            # line 2
            if len(second_precincts) > 0:
                text_writer.append(
                    pos=self.form_locations.observer_authorization.precinct,
                    text=f"{precinct_record_city} {','.join(second_precincts)}",
                    font=self.font,
                    fontsize=font_size,
                )
        # Add text for "Date of Election"
        text_writer.append(
            pos=self.form_locations.observer_authorization.date_election,
            text=self.form_record.appointment.date_election,
            font=self.font,
        )
        # Add text for "Name of Contest" if required by form
        if self.form_locations.observer_authorization.name_of_contest is not None:
            if self.form_record.appointment.name_of_contest is None:
                raise ValueError(
                    f"Form {self.form_locations.form_name} requires 'name of contest' but isn't present for appointment record for {self.form_record.appointment}"
                )
            text_writer.append(
                pos=self.form_locations.observer_authorization.name_of_contest,
                text=self.form_record.appointment.name_of_contest,
                font=self.font,
            )
        text_writer.write_text(self.pdf_document[0])

    def sign_form(
        self, date_today: str, output_file: str, exit_on_warning: bool = True
    ):
        """
        Run this method to actually produce the Signed Form B PDF

        :param date_today: The date to include in the "Today's Date" Field
        :param output_file: where to save the PDF
        :param exit_on_warning: set to True to have the program exit if it runs into a line length warning
        :return:
        """
        try:
            os.makedirs(os.path.split(output_file)[0], exist_ok=True)
            if len(self.form_record.observers) != 1:
                raise ValueError(
                    f"Form B Requires one observer. Got: {len(self.form_record.observers)}"
                )
            self.validate_signer(exit_on_warning=exit_on_warning)
            self.add_common_fields(date_today=date_today)

            self.add_authorization_text()

            manifest = FormManifest(
                pdf_location=output_file,
                form_name=self.form_locations.form_name,
                email=self.form_record.observers[0].email,
                form_record=self.form_record,
            )
            manifest_location = output_file.replace(".pdf", ".json")
            with open(manifest_location, "w") as jf:
                jf.write(manifest.model_dump_json(indent=4))
            log_summary.log(
                msg=f"Created '{self.form_locations.form_name}' Manifest at '{manifest_location}'"
            )

            self.pdf_document.save(output_file)
            log_summary.log(msg="=================================")
            log_summary.log(
                msg=f"Created '{self.form_locations.form_name}' PDF for '{self.form_record.observers[0].name}' at '{output_file}'"
            )
            log_summary.log(msg="=================================")
        except LineLengthExceededError as e:
            log_error.log(msg=f"LINE LENGTH ERROR | {e} \n {traceback.format_exc()}")
        except TypeError as e:
            log_error.log(msg=f"OPTION ERROR | {e} \n {traceback.format_exc()}")
        except ValueError as e:
            log_error.log(msg=f"DATA ERROR | {e} \n {traceback.format_exc()}")
