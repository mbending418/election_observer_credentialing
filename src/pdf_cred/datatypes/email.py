"""
email.py

File for Data Models related to Sending Emails
"""

import os
import mimetypes
from pydantic import BaseModel, Field
from email.message import EmailMessage


class CountyEmailRecord(BaseModel):
    """
    CountyEmailRecord
    Attributes:
        county: (str) name of county
        email: (str | list[str]) email address of the county
    """

    county: str
    email: str | list[str]


class CountyEmailRecordCollection(BaseModel):
    """
    CountyEmailRecordCollection
    Attributes:
        email_records: (List[CountyEmailRecord]) the email records for the counties in the state
    """

    email_records: list[CountyEmailRecord]

    def get_county_email(self, county: str) -> None | str | list[str]:
        """
        Look in the Collection and find the email associated with the input county

        :param county: name of county
        :return: that county's email address. Returns None if no county is found
        """
        for email_record in self.email_records:
            if email_record.county == county:
                return email_record.email

        return None


class EmailLogin(BaseModel):
    """
    EmailLogin
    Attributes:
        email: (str) email address of the sender
        password: (str) Google App Password
        reply_to: (None | str) If not None, what to set the "Reply_To" field as when sending emails with this login
    """

    email: str
    password: str
    reply_to: None | str = Field(default=None)


class EmailMessageTemplate(BaseModel):
    """
    EmailMessageTemplate
    Attributes:
        subject: (str) the email message subject line
        message: (str) the email message text
    """

    subject: str
    message: str


class EmailBuilder(BaseModel):
    """
    EmailBuilder
    Attributes:
        login: (EmailLogin) the login information for the sender
        recipient: (str | list[str]) the recipient or recipients email address(s)
        subject: (str) the email subject line
        msg: (str) the email message text
        file: (None | str | list[str]) the attached file(s) if any
    """

    login: EmailLogin
    recipient: str | list[str]
    subject: str
    msg: str
    file: None | str | list[str] = Field(default=None)

    def add_attachment(self, file: str):
        """
        add an attachment to the current list of attachments
        :param file: file to attach
        :return:
        """
        if isinstance(self.file, list):
            self.file.append(file)
        elif isinstance(self.file, str):
            self.file = [self.file, file]
        elif self.file is None:
            self.file = [file]
        else:
            raise TypeError(
                f"File field for EmailBuilder is of unknown type: {type(self.file)}"
            )

    def get_message(self) -> str:
        """
        get the message for this email including the file attachment
        :return: the message as a string
        """
        msg = EmailMessage()
        msg["Subject"] = self.subject
        msg["From"] = self.login.email
        if self.login.reply_to is not None:
            msg["Reply-To"] = self.login.reply_to
        if isinstance(self.recipient, str):
            msg["To"] = self.recipient
        else:
            msg["To"] = ",".join(self.recipient)
        msg.set_content(self.msg)

        if self.file is None:
            files = []
        elif isinstance(self.file, str):
            files = [self.file]
        elif isinstance(self.file, list):
            files = self.file
        else:
            raise TypeError(f"Unknown type for 'file': {type(self.file)}")

        for file in files:
            with open(file, "rb") as f:
                file_data = f.read()
                file_mime, _ = mimetypes.guess_type(file)
                if file_mime is None:
                    file_mime = "application/octet-stream"
                main_type, sub_type = file_mime.split("/", 1)
                msg.add_attachment(
                    file_data,
                    maintype=main_type,
                    subtype=sub_type,
                    filename=os.path.split(file)[-1],
                )

        return str(msg)
