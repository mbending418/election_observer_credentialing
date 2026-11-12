## Send Emails

### Step 1: Set up App Password

Set up your Gmail App Password using this tutorial:

    https://support.google.com/mail/answer/185833?hl=en#zippy=%2Cwhy-you-may-need-an-app-password%2Capp-passwords-revoked-after-password-change%2Cforgot-your-app-password%2Cremove-app-passwords

### Step 2: Set up Email Login JSON File

Save this JSON File somewhere in the `resources/email_records` folder or in a subfolder.

This file should include the email and password you created in Step 1.

The file should be structured like this:

```JSON
{"email" : "someone@gmail.com", "password" : "xxxx xxxx xxxx xxxx"}
```
    where
    "someone@gmail.com" is the email you used in Step 1
    "xxxx xxxx xxxx xxxx" is the App Password you generated in Step 1

### Step 3: Create the Email Message Template JSON File

Save this JSON File somewhere in the `resources/email_records` folder or in a subfolder.

The File should include the Subject and Message in the Email you want to send.
See `resources/email_records/example_template.json` for an example

The file should be structured like this:

```JSON
{"subject" : "Email Subject", "password" : "Email Message"}
```
    where
    "Email Subject" is the Subject Line for the email
    "Email Message" is the main body of the email

### Step 4: Run the Script
```commandline
poetry run send_emails -o output -l login -t template
```
    where
    "output" is the output folder from when you generated the PDFs
    "login" is the JSON file you created for Step 2
    "template" is the JSON file you created for Step 3
    
    By default this script runs as a "dry run". Add "-a" to actually send emails.

Additionally, if you want to do a test email before sending the entire batch.
Add a file called `test.json` to the output folder 
that is structured identically to one of the other `.json` files in that folder.
But you replace the `email` field with the email you want to send the test email to.

### Step 5: Error Handling

Any emails that fail to be sent will be saved to a subfolder in the output folder named `failed_emails`.
You can see the cause(s) of the failures by checking the file `logs/email_sending_logs.txt` which should have a log of the reason for the error.

The most common reasons for errors are for sending an email that is too big (i.e. the PDFs are too many or too large)
or a connectivity issue. If the emails are too big, it is recommended to shrink the size of the Signature Files to bring
down the overall PDF size. You can also try sending the PDFs one at a time. If it's a connectivity issue, it is recommended
to just try resending, *but be careful not to resend the previously sent emails*. You can retry sending just the failures by pointing the `output_folder` argument to the folder `failed_emails`.
