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

import os
import sys
import pymupdf
from typing import Generator, IO
from functools import cached_property
from pydantic import BaseModel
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
    ObserverPrecinctRecord, SingleCandidateSignatureRecord,
)
from pdf_cred.datatypes.compound_records import FormRecord
from pdf_cred.utils.path import FORMS_PATH
from pdf_cred.datatypes.typing import SIGN_OPTIONS


# TODO: add logic to try and figure out if we are trying to put too much text in a form section
class FormSignerBase(BaseModel):
    """
    FormSignerBase
    Base Signer for signing Election Observer PDFs

    Attributes:
        form_locations: (ObserverFormBase) data model storing locations of different form locations
        form_record: (FormRecord) data model storing the information to include on the form
    """

    form_locations: ObserverFormBase
    form_record: FormRecord

    @cached_property
    def font(self) -> pymupdf.Font:
        return pymupdf.Font("Helvetica")

    @cached_property
    def text_color(self) -> tuple[int, int, int]:
        return 0, 0, 0  # (0,0,0) means the color of the text is black

    @cached_property
    def pdf_document(self) -> pymupdf.Document:
        blank_form = os.path.join(FORMS_PATH, self.form_locations.form_name + ".pdf")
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
            raise TypeError(
                f"unknown signature option detected: {signature_option}"
            )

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
            filename=self.form_record.signatures.signatures[0],
        )
        # add signature for "Secretary"
        page.insert_image(
            central_committee_signature_field.secretary_signature,
            filename=self.form_record.signatures.signatures[1],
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
            raise  ValueError(
                f"More Signatures found ({len(self.form_record.signatures.signatures)}) than there are slots in the Candidate Signatures Block: ({len(self.form_locations.candidate_signature_field.candidate_signatures)})"
            )

        # add signatures for each candidate slot
        for index, candidate_signature in enumerate(
            self.form_record.signatures.signatures
        ):
            page.insert_image(
                candidate_signature_field.candidate_signatures[index],
                filename=candidate_signature,
            )

    def add_single_candidate_text(self):
        """
        Fill out text for the Signature Block in the "Single Candidate" Block

        Fills in the Following Fields::

            "Check Box"
            "Candidate Name"

        :return:
        """
        if not isinstance(
            self.form_record.signatures, SingleCandidateSignatureRecord
        ):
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
            filename=self.form_record.signatures.signatures[0],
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
    """

    form_locations: ObserverFormALocations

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

        If an observer has more than 5 precincts the generator will automatically break those up
        in groups of 5 so that the precincts don't run off the edge of the line
        :return: ObserverRecord representing a record of information for One Observer
        """
        for observer_record in self.form_record.observers:
            if observer_record.precinct_records is None:
                yield observer_record
            else:
                for precinct_record in observer_record.precinct_records:
                    k = 5  # how big each grouping is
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
        text_writer.append(
            pos=self.form_locations.observer_appointees[0].address_line,
            text=self.form_record.observers[0].address,
            font=self.font,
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
            text_writer.append(
                pos=observer_appointee_field.address_line,
                text=observer.address,
                font=self.font,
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
                    pos=observer_appointee_field.precinct_or_date_line_1,
                    text=observer.precinct_records[0].city,
                    font=self.font,
                )
                text_writer.append(
                    pos=observer_appointee_field.precinct_or_date_line_2,
                    text=", ".join(observer.precinct_records[0].precincts),
                    font=self.font,
                )
            if self.form_locations.form_name in ["214-a", "216-a"]:
                # Add text for "Date(s)"
                if observer.date_observation is None:
                    raise ValueError(
                        f"Form {self.form_locations.form_name} requires 'date of election' but isn't present for observer record for '{observer.name}'"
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
            self,
            date_today: str,
            output_file: str,
            log_error: None | IO = sys.stdout,
            log_summary: None | IO = open(os.devnull, "w")
    ):
        """
        Run this method to actually produce the Signed Form B PDF

        :param date_today: The date to include in the "Today's Date" Field
        :param output_file: where to save the PDF
        :param log_error: A FileLike Object for logging error messages
        :param log_summary:  A FileLike Object for logging a summary of this function
        :return:
        """
        try:
            self._validate_options(self.form_record.signature_option)

            self.add_date_text(date_today)
            self.add_appointment_text()
            if self.form_locations.form_name in ["214-a", "215-a", "216-a"]:
                self.add_observers_text_multipage()
            elif self.form_locations.form_name in ["217-a", "218-a", "219-a"]:
                self.add_observers_text_single_page()
            else:
                raise Exception(
                    f"Form name not recognized: {self.form_locations.form_name}"
                )
            if self.form_record.signature_option == "central_committee":
                self.add_central_committee_signature_text()
                self.add_central_committee_signatures()
            elif self.form_record.signature_option == "candidates":
                self.add_candidate_text()
                self.add_candidate_signatures()
            elif self.form_record.signature_option == "ballot_committee":
                raise NotImplementedError(
                    "'ballot_committee' option not implemented"
                )
            elif self.form_record.signature_option == "single_candidate":
                self.add_single_candidate_text()
                self.add_single_candidate_signatures()
            else:
                raise TypeError(
                    f"unknown signature option detected: {self.form_record.signature_option}"
                )
            self.pdf_document.save(output_file)
            print("=================================", file=log_summary)
            print(f"Created '{self.form_locations.form_name}' PDF at '{output_file}'", file=log_summary)
            print(f"County of Appointment: {self.form_record.appointment.county}", file=log_summary)
            print(f"Observers Appointed:", file=log_summary)
            for observer in self.form_record.observers:
                print(f"- {observer.name}", file=log_summary)
            print("=================================", file=log_summary)
        except TypeError as e:
            print(f"OPTION ERROR | {e}", file=log_error)
        except ValueError as e:
            print(f"DATA ERROR | {e}", file=log_error)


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
            if (
                len(self.form_record.observers[0].precinct_records) > 1
                or len(self.form_record.observers[0].precinct_records[0].precincts) > 1
            ):
                raise ValueError(
                    f"Form {self.form_locations.form_name} requires ONE 'precinct' but multiple were found for: {self.form_record.observers[0].name}"
                )
            text_writer.append(
                pos=self.form_locations.observer_authorization.precinct,
                text=f"{self.form_record.observers[0].precinct_records[0].city} {self.form_record.observers[0].precinct_records[0].precincts[0]}",
                font=self.font,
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
        self,
        date_today: str,
        output_file: str,
        log_error: None | IO = sys.stdout,
        log_summary: None | IO = open(os.devnull, "w")
    ):
        """
        Run this method to actually produce the Signed Form B PDF

        :param date_today: The date to include in the "Today's Date" Field
        :param output_file: where to save the PDF
        :param log_error: A FileLike Object for logging error messages
        :param log_summary:  A FileLike Object for logging a summary of this function
        :return:
        """
        try:
            self._validate_options(self.form_record.signature_option)
            if len(self.form_record.observers) != 1:
                raise ValueError(
                    f"Form B Requires one observer. Got: {len(self.form_record.observers)}"
                )

            self.add_date_text(date_today)
            self.add_authorization_text()
            if self.form_record.signature_option == "central_committee":
                self.add_central_committee_signature_text()
                self.add_central_committee_signatures()
            elif self.form_record.signature_option == "candidates":
                self.add_candidate_text()
                self.add_candidate_signatures()
            elif self.form_record.signature_option == "ballot_committee":
                raise NotImplementedError(
                    "'ballot_committee' option not implemented"
                )
            elif self.form_record.signature_option == "single_candidate":
                self.add_single_candidate_text()
                self.add_single_candidate_signatures()
            else:
                raise TypeError(
                    f"unknown signature option detected: {self.form_record.signature_option}"
                )
            self.pdf_document.save(output_file)
            print("=================================", file=log_summary)
            print(f"Created '{self.form_locations.form_name}' PDF for '{self.form_record.observers[0].name}' at '{output_file}'", file=log_summary)
            print("=================================", file=log_summary)
        except TypeError as e:
            print(f"OPTION ERROR | {e}", file=log_error)
        except ValueError as e:
            print(f"DATA ERROR | {e}", file=log_error)
