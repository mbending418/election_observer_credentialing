import os
import mimetypes
from pydantic import BaseModel, Field
from email.message import EmailMessage


class EmailLogin(BaseModel):
    """
    EmailLogin
    Attributes:
        email: (str) email address of the sender
        password: (str) Google App Password
    """

    email: str
    password: str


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
        recipient: (str) the recipient email address
        subject: (str) the email subject line
        msg: (str) the email message text
        file: (str | None) the attached file if any
    """

    login: EmailLogin
    recipient: str
    subject: str
    msg: str
    file: str | None = Field(default=None)

    def get_message(self) -> str:
        msg = EmailMessage()
        msg["Subject"] = self.subject
        msg["From"] = self.login.email
        msg["To"] = self.recipient
        msg.set_content(self.msg)

        if self.file is not None:
            with open(self.file, "rb") as f:
                file_data = f.read()
                file_mime, _ = mimetypes.guess_type(self.file)
                if file_mime is None:
                    file_mime = "application/octet-stream"
                main_type, sub_type = file_mime.split("/", 1)
                msg.add_attachment(
                    file_data,
                    maintype=main_type,
                    subtype=sub_type,
                    filename=os.path.split(self.file)[-1],
                )

        return str(msg)
