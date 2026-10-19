"""
send_emails.py

Script for sending out PDFs generated previously as Email Attachments
"""

import os
import json
import click
import shutil
from smtplib import SMTP_SSL
from pdf_cred.utils.path import path_utils
from pdf_cred.utils.logging import log_summary, log_error
from pdf_cred.datatypes.email import EmailLogin, EmailBuilder, EmailMessageTemplate
from pdf_cred.datatypes.compound_records import FormManifest

TEST_FILE = "test.json"


def send_emails(
    output_folder: str,
    email_login_file: str,
    email_message_template: str,
    actually_send_emails: bool = False,
):
    """
    Sends emails with attachments based off the manifests (.json files) found in the output folder
    :param output_folder: the output folder with the manifests
    :param email_login_file: the email login config file (reads a JSON file as an "EmailLogin" object
    :param email_message_template: the email message template to be sent in the 'email_records' folder (as an EmailMessageTemplate JSON blob)"
    :param actually_send_emails:  set flag to True to actually send the emails.
                                  False/Default will be a dry run
    :return:
    """

    # log into email server
    with open(path_utils.get_email_record_file(email_login_file), "r") as jf:
        email_login = EmailLogin(**json.load(jf))
    server = SMTP_SSL("smtp.gmail.com", 465)
    server.ehlo()

    print("Logging in to email server...")
    print(f"email: {email_login.email}")
    server.login(email_login.email, email_login.password)

    # acquire the email message template
    with open(path_utils.get_email_record_file(email_message_template), "r") as jf:
        message_template = EmailMessageTemplate(**json.load(jf))

    # create output logs directory
    output_folder = os.path.join(path_utils.get_output_folder(), output_folder)
    log_folder = os.path.join(output_folder, "logs")
    os.makedirs(log_folder, exist_ok=True)

    # create output logs
    log_summary.set_log(os.path.join(log_folder, "email_sending_logs.txt"))

    # create output error logs
    log_error.set_log(os.path.join(log_folder, "email_sending_errors.log"))
    log_error.log("FAILURES:")

    # grab the manifests that indicate which emails to send
    manifests = [f for f in os.listdir(output_folder) if f.endswith(".json")]

    # send a test email if "test.json" is present
    if TEST_FILE in manifests:
        with open(os.path.join(output_folder, TEST_FILE), "r") as jf:
            manifest = FormManifest(**json.load(jf))
        print("\n=============================================")
        print(f"Found '{TEST_FILE}' running email test...")
        if manifest.email is None:
            print(f"Test manifest in '{TEST_FILE}' has no email. exiting...'")
            return
        message = EmailBuilder(
            login=email_login,
            recipient=manifest.email,
            subject=message_template.subject,
            msg=message_template.message,
            file=manifest.pdf_location,
        )
        # save a record of the message
        with open(
            os.path.join(log_folder, TEST_FILE.replace(".json", "_message.json")), "w"
        ) as jf:
            json.dump(message.model_dump(), jf, indent=4)

        # send email
        print(f"Preparing to sent test email to: {manifest.email}")
        result = input("\nDo you want to actually send the email? Enter 'Y' for yes: ")
        if result == "Y":
            print(f"Sending test email to : {manifest.email}")
            server.sendmail(
                from_addr=message.login.email,
                to_addrs=message.recipient,
                msg=message.get_message(),
            )
            print(
                "\nTest Email Sent. Please check to make sure the email was received and looks alright."
            )
            result = input("\nDid the email successfully send? Enter 'Y' for yes: ")
            if result != "Y":
                print("User input indicates email didn't send... exiting")
                return
        else:
            print("\nSkipping Sending Email.")

    manifests = [f for f in manifests if f != TEST_FILE]
    print("\n=============================================")
    print("Found the following manifests: ")
    [print(f) for f in manifests]
    print(f"\nTotal Manifests Found: {len(manifests)}")

    log_summary.log("=========================================================")
    log_summary.log("MANIFEST LOGS")
    log_summary.log("=========================================================")

    skipped = 0
    email_builders: list[EmailBuilder] = []
    print("\n=============================================")
    print("Building Email Collections...")
    for file in manifests:
        log_summary.log("=========================================================")
        log_summary.log(f"Found Manifest for: '{file}'")
        with open(os.path.join(output_folder, file), "r") as jf:
            manifest = FormManifest(**json.load(jf))

        log_summary.log(f"PDF Located at: {manifest.pdf_location}")
        log_summary.log(f"Email Address: {manifest.email}")
        if manifest.email is None:
            log_summary.log(f"No Email Address... Skipping")
            skipped += 1
        else:
            found_builder = None
            for builder in email_builders:
                if builder.recipient == manifest.email:
                    if isinstance(manifest.pdf_location, list):
                        for pdf in manifest.pdf_location:
                            builder.add_attachment(pdf)
                    else:
                        builder.add_attachment(manifest.pdf_location)
                    found_builder = builder
                    break
            if found_builder is None:
                new_builder = EmailBuilder(
                    login=email_login,
                    recipient=manifest.email,
                    subject=message_template.subject,
                    msg=message_template.message,
                    file=manifest.pdf_location,
                )
                email_builders.append(new_builder)

    total_emails = len(email_builders)
    if actually_send_emails:
        print(f"\nBuilt '{total_emails}' Emails to send.")
        print(f"\nAre you prepared to send up to '{total_emails}' emails? ")
        result = input(f"Enter 'Y' for yes: ")
        if result != "Y":
            print("Exiting...")
            return

    print("")
    print("Email Collections:")
    for email_builder in email_builders:
        print("")
        print(f"Email To: {email_builder.recipient}")
        print(f"Attachments: {email_builder.file}")

    print("\n=============================================")
    log_summary.log("=========================================================")
    log_summary.log("EMAIL LOGS")
    log_summary.log("=========================================================")

    errors = 0
    error_pdfs = 0
    for index, email_builder in enumerate(email_builders):
        try:
            # save a record of the message
            print("=============================================")
            print("Saving Email Record...")
            print(os.path.join(log_folder, f"{email_builder.recipient}_message.json"))
            with open(
                os.path.join(log_folder, f"{email_builder.recipient}_message.json"), "w"
            ) as jf:
                json.dump(email_builder.model_dump(), jf, indent=4)

            if actually_send_emails:
                print(f"Sending Email '{index+1} of {total_emails}'")
                print(f"Sending Email to: {email_builder.recipient}")
                print(f"With the following Attachments: {email_builder.file}")
                log_summary.log(
                    "========================================================="
                )
                log_summary.log(f"Sending Email to: {email_builder.recipient}")
                log_summary.log(f"Sending Files: {email_builder.file}")
                server.sendmail(
                    from_addr=email_builder.login.email,
                    to_addrs=email_builder.recipient,
                    msg=email_builder.get_message(),
                )
                print("Email Sent!")
            else:
                log_summary.log(f"FROM: {email_builder.login.email}")
                log_summary.log(f"TO: {email_builder.recipient}")
        except Exception as e:
            print(
                f"\nERROR: Failed to Send Email:\n\trecipient='{email_builder.recipient}'\n\tfile(s)='{email_builder.file}'"
            )
            log_summary.log(
                f"ERROR: {e}\nFailed to Send Email: \n\trecipient='{email_builder.recipient}'\n\tfile(s)='{email_builder.file}'"
            )
            log_error.log(
                f"\nFailed to Send Email:\n\trecipient='{email_builder.recipient}'\n\tfile(s)='{email_builder.file}'"
            )
            errors += 1
            failed_emails_folder = os.path.join(output_folder, "failed_emails")
            os.makedirs(failed_emails_folder, exist_ok=True)
            if email_builder.file is None:
                pass
            elif isinstance(email_builder.file, str):
                error_pdfs += 1
                pdf_file = email_builder.file
                json_file = email_builder.file.replace(".pdf", ".json")
                pdf_dest_file = os.path.join(
                    failed_emails_folder, os.path.split(pdf_file)[1]
                )
                json_dest_file = os.path.join(
                    failed_emails_folder, os.path.split(json_file)[1]
                )

                # copy over PDF
                shutil.copy(pdf_file, pdf_dest_file)

                # load the old manifest, and then save a new manifest with the new PDF
                with open(json_file, "r") as jf:
                    form_manifest_dict = json.load(jf)
                form_manifest_dict["pdf_location"] = pdf_dest_file
                with open(json_dest_file, "w") as jf:
                    json.dump(form_manifest_dict, jf, indent=4)
            else:
                error_pdfs += len(email_builder.file)
                for file in email_builder.file:
                    pdf_file = file
                    json_file = file.replace(".pdf", ".json")
                    pdf_dest_file = os.path.join(
                        failed_emails_folder, os.path.split(pdf_file)[1]
                    )
                    json_dest_file = os.path.join(
                        failed_emails_folder, os.path.split(json_file)[1]
                    )

                    # copy over PDF
                    shutil.copy(pdf_file, pdf_dest_file)

                    # load the old manifest, and then save a new manifest with the new PDF
                    with open(json_file, "r") as jf:
                        form_manifest_dict = json.load(jf)
                    form_manifest_dict["pdf_location"] = pdf_dest_file
                    with open(json_dest_file, "w") as jf:
                        json.dump(form_manifest_dict, jf, indent=4)

    log_summary.log("=========================================================")
    log_summary.log("SUMMARY")
    log_summary.log("=========================================================")

    if actually_send_emails:
        log_summary.log("=========================================================")
        log_summary.log(
            f"Sent '{len(manifests)-(skipped+error_pdfs)}' out of '{len(manifests)}' PDFs"
        )
        log_summary.log(f"Got '{errors}' errors")
        print("=============================================")
        print(
            f"Sent '{len(manifests)-(skipped+error_pdfs)}' out of '{len(manifests)}' PDFs"
        )
        print(f"Got '{errors}' errors")
        print("=============================================")
    else:
        print(
            f"\nDone! Found '{len(manifests)-skipped}' out of '{len(manifests)}' Emails to Send PDFs to"
        )


@click.command()
@click.option(
    "--output",
    "-o",
    "output_folder",
    type=str,
    help="the folder in 'output' to save the output",
    required=True,
)
@click.option(
    "--email_login",
    "-l",
    "email_login",
    type=str,
    help="the login information in the 'email_records' folder (as a EmailLogin JSON blob)",
    required=True,
)
@click.option(
    "--email_message_template",
    "-t",
    "email_message_template",
    type=str,
    help="the email message template to be sent in the 'email_records' folder (as an EmailMessageTemplate JSON blob)",
    required=True,
)
@click.option(
    "--actually_send",
    "-a",
    "actually_send_emails",
    type=bool,
    default=False,
    help="set to true to actually send the emails (default=False)",
    is_flag=True,
)
def run_send_emails(
    output_folder: str,
    email_login: str,
    email_message_template: str,
    actually_send_emails: bool = False,
):
    send_emails(
        output_folder, email_login, email_message_template, actually_send_emails
    )
