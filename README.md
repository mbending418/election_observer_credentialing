# Requirements:

    python = ">=3.12"
    poetry ">=2.0.0","<3.0.0>" (optional)
---
# Installation

Using Poetry:
```commandline
cd credentialing
poetry install
```
Using venv (python virtual environment)
```commandline
cd credentialing
python -m venv venv
venv/Scripts/pip install .
```
---
# Run Demos    

## Quick Warning about Demos:

Some of the Demos include rows in the demo data which cannot be used for every form type. As such you may get a warning indicating it is skipping a row. This is to be expected.

    example warning: 
    WARNING: '214-a' has no field 'single_candidate_signature_field'. Cannot use option 'single_candidate'. Skipping 'Greene_single_candidate_Fancy Signature'

## Demo Making some PDFs using code

Using Poetry
```commandline
poetry run pdf_generation_demo
```
```commandline
poetry run pdf_from_csv_demo
```
Using the venv you set up earlier
```commandline
venv/Scripts/pdf_generation_demo
```
```commandline
venv/Scripts/pdf_from_csv_demo
```

## Demo Making PDFs from a .CSV
Using Poetry
```commandline
poetry run generate_pdfs -d test_default.csv -f 214-a
```

Using the venv you set up earlier
```commandline
venv/Scripts/generate_pdfs -d test_default.csv -f 214-a
```

## Demo Making PDFs from an LBJ Export (as a .CSV)
```commandline
poetry run generate_pdfs_from_lbj -d lbj_demo_export.csv -f 214-a
```

Using the venv you set up earlier
```commandline
venv/Scripts/generate_pdfs_from_lbj -d lbj_demo_export.csv -f 214-a
```

---
# Run Scripts
Use the flag `--help` to get the options for the script

Using Poetry
```commandline
poetry run generate_pdfs --help
```
```commandline
poetry run generate_pdfs_from_lbj --help
```
```commandline
poetry run send_emails --help
```
    
Using the venv you set up earlier
```commandline
venv/Scripts/generate_pdfs --help
```
```commandline
venv/Scripts/generate_pdfs_from_lbj --help
```
```commandline
venv/Scripts/send_emails --help
```
---
# Warning about Line Lengths while Generating PDFs

In order to account for the Line Lengths on the forms, before generating a PDF the code checks the string lengths of various fields.

If it thinks there may be a field that is too big it throws a `LineLengthExceededError`.

The code is somewhat conservative, so if you encounter this kind of error, you can manually change the allowed lengths by changing fields in `resources/line_length_configs/default.json` but be warned: This may cause stuff to go off the edge of the page so be careful and check to make sure you didn't generate any bad PDFs.

You can also split the address into two lines if it's the address that is going long, or manually create the offending PDFs if there's a small number.

The Name of the Observer and the Address of the Observer are the most likely culprits for going over the line length. In fact, I would be surprised if any of the other fields exceed the maximum length.

In addition, for Form 215-A and 215-B the config file `resources/line_length_configs/default.json` has two fields
`form215A_precinct_line` and `form215B_precinct_line`. For both Forms, the code automatically will break up the precincts
for a single observer so the precincts fit on the line, you can increase or decrease these to try and fit more or less characters on the line
but be warned, making it too big could let the precinct run off the side of the form.

---
# In Depth How To Run Main Scripts

---
## Generate PDFs

---
### Step 1: Create CSV file of Election Observers

Save this CSV somewhere in the `/resources/data` folder or in a subfolder

Each row of the CSV file should be a single observer at a single precinct (or all)

The CSV should have the following information for each observer:

#### Signature Option

    Must be one of:  "central_committee", "candidates", "ballot_committee", "single_candidate"

    Description: Which signature block to use on the form

#### Observer Name

    Description: The name of the observer

#### Observer Address

    Description: The address of the observer

#### Observer Address Line 2

    Special Instructions: leaving this blank will put the address on one line 

    Description: The second line of the address of the observer

#### County Name

    Description: The name of the county they are being appointed to observe at

#### Precinct City
    
    (only required for Forms 215-A or 215-B)

    Description: The name of the City where the Precinct they're observing is at

#### Precinct Name

    (only required for Forms 215-A or 215-B)

    Special Instructions: Some cities have just a single Precinct and thus the Precinct Designations are just the city. In that case put "all" in this field.

    Description: The precinct designation within the city (e.g. 5A or 3B)

#### Date of Observation

    (only required for Forms 214-A or 216-A)

    Description: The Date the person will be observing

#### Date of Observation End 

    (only required for Forms 214-A or 216-A and even then only if they're observing for multiple dates)

    Description: The End Date for the person's observation

#### Amended Checkbox 

    (only used on Forms 214-A, 215-A, 216-A, 217-A, 218-A, or 219-A)

    Special Instructions: Must be one of: "Yes", "No"

    Default if Blank or Unspecified: "No"

    Description: Whether to check the "Amended" Checkbox

#### Name of Contest

    (only required on Forms 218-A or 218-B )

    Description: The name of the contest (e.g. "Ohio Gubernatorial Race 2026)

#### Central Committee Signatures

    (only used if "Signature Option"="central_committee")

    Special Instructions: Should be two columns, one with the Chair's Signature, one with the Secretary's

    Description: The name of the files storing the signatures

#### County or State Credentialing Body

    (only used if "Signature Option"="central_committee")

    Description: Which State or County Party is the Credentialing body

#### Party Name

    (only used if "Signature Option"="central_committee")

    Description: The Political Party doing the appointing (e.g. Democratic)

#### Candidate Signatures

    (only used if "Signature Option"="candidates" or "single_candidate")

    Special Instructions: Should be one column per candidate

    Description: The name of the files storing the signatures

#### Ballot Committee Signatures

    (only used if "Signature Option"="ballot_committee")

    Special Instructions: Should be one column per signature

    Description: The name of the files storing the signatures

#### Ballot Committee Chair Signatures
    
    (only used if "Signature Option"="ballot_committee" AND Form 218-A)

    Description: The name of the file storing the signature for the Chairperson of the Committee

#### Stance

    (only used if "Signature Option"="ballot_committee")

    Special Instructions: Must be one of "Supporting" or "Opposing"

    Description: Whether the Ballot Committee Supports or Opposes the Ballot Issue

#### Ballot Issue Name

    (only used if "Signature Option"="ballot_committee")

    Description: Name of the Ballot Issue

#### Ballot Committee Name

    (only used if "Signature Option"="ballot_committee" and even then only if applicable)

    Description: Name of the Ballot Committee

#### Single Candidate Signature

    (only used if "Signature Option"="single_candidate")

    Special Instructions: only valid option for Form 218-A and 218-B

    Description: The name of the file storing the signature for the Candidate

#### Candidate name

    (only used if "Signature Option"="single_candidate")

    Special Instructions: only valid option for Form 218-A and 218-B

    Description: The name of the Candidate

#### Observer Email

    (only used for the "B" series of Forms)

    Special Instructions: Optional unless you want to Email the Observer

    Description: The Email of the Observer

---
### Step 2: Create the Observer CSV Spec JSON config file OR use the default (recommended)

By default, the script will use `resources/csv_configs/default.json` as the Observer CSV Spec.

If you match the columns in `resources/test_default.csv` then you can use this Observer CSV Spec

If you want to use a different spec save it as a JSON file somewhere in the `resources/csv_configs` folder or in a subfolder.

The Spec is a file that tells the python code how to match the headers in the Observer CSV to the internal datastructures used in the code.

See `resources/csv_configs/default.json` as an example Observer CSV Spec.

---
### Step 3: Collect Signatures

Choose a folder to put all the signatures in. This folder should be `resources/signatures` or a subfolder. Supported file types: `.jpg` and `.png`. Other file types may also be supported but haven't been tested.

This folder is the folder you will give to the script as the `--signatures` option

The Spreadsheet you made in Step 1 should reference these signatures files by relative path from the folder you choose.

---
### Step 4: Set up the County Email Record JSON Config File

Save this JSON file somewhere in the `resources/email_records` folder or in a subfolder.

This file keeps a record of each county and the email for the BOE for that county.

This file should be formated like this:
```JSON
{
  "email_records": [
    {
      "county": "Adams",
      "email": "michael.a.bending@gmail.com"
    },
    {
      "county": "Allen",
      "email": "michael.a.bending@gmail.com"
    }
  ]
}
```

See `resources/email_records/dummy_email_addresses.json` for an example. You can copy this file and replace all the placeholder emails with the real emails. Please do not actually use this file. It will send me 88 emails and I will be sad at you.

---
### Step 5: Run the Script
```commandline
poetry run generate_pdfs -d data_file -c config -f form -o output -s signatures -e email_record
```
    where:
        <data_file> is the CSV file you made in Step 1
        <config> is the JSON file you setup in Step 2
        <form> is the name of the form you want to use (e.g. 214-a)
        <output> is the folder in "output" where the output should be saved
        <signatures> is the folder in "resources/signatures" where the signatures live (from Step 3)
        <email_record> is the JSON file you set up in Step 4

### Step 6: Error Handling

Any emails that fail to be sent will be saved to a subfolder in the output folder named `failed_emails`.
You can see the cause(s) of the failures by checking the file `logs/email_sending_logs.txt` which should have a log of the reason for the error.

The most common reasons for errors are for sending an email that is too big (i.e. the PDFs are too many or too large)
or a connectivity issue. If the emails are too big, it is recommended to shrink the size of the Signature Files to bring
down the overall PDF size. You can also try sending the PDFs one at a time. If it's a connectivity issue, it is recommended
to just try resending, *but be careful not to resend the previously sent emails*. You can retry sending just the failures by pointing the `output_folder` argument to the folder `failed_emails`.

---
## Generate PDFs from LBJ Export

### Step 1: Export Election Observers from LBJ

The export button in LBJ is hidden unless you have the right permissions. Once you find the button, export it and download the `.CSV` file.

---
### Step 2: Add "Credentialing Authority" and optionally "Amended" and "Name of Contest" columns to LBJ Export

For each observer in the exported `.CSV` File add the column `Credentialing Authority` to indicate who is Credentialing this observer
    
    If it's the state party put: "state_party"
    If it's the county party put: "central_committee"
    If it's a selection of 5 candidates put: "candidates"
    If it's a ballot issue committee put: "ballot_committee"
    If it's a single candidate put: "single_candidate"

If you want to check the `Amended` checkbox for a particular observer, add a column called `Amended`. Then make sure every observer you want the checkbox checked for has that column set to `Yes` or `True`

If the form you want to use requires "Name of Contest" (Form 218-A and 218-B), add a column called `Name of Contest`. Then make sure to fill out this column for each Observer.

---
### Step 3: Collect Signatures

Choose a folder to put all the signatures in. This folder should be `resources/signatures` or a subfolder. Supported file types: `.jpg` and `.png`. Other file types may also be supported but haven't been tested.

This folder is the folder you will give to the script as the `--signatures` option

For an LBJ Export, the code makes some assumption on where signature are stored. After you choose what folder to store the signatures in,
you should structure the signatures in subfolders like this:

    /root
        /State
            State.chair.png
            State.secretary.png
        /Cuyahoga
            Cuyahoga.chair.png
            Cuyahoga.secretary.png
        etc.

Where `root` is the name of the folder you put all your signatures in. The state party chair and secretary signatures should be in a folder named `State` and each county chair and secretary
signatures should be in a folder named after the county they are chair and secretary for. e.g. `Cuyahoga`

If you want to use the Candidates Signature Block for any of these (`Credentialing Authority` = `candidates`) put a file called `candidates.json` in the signatures folder/subfolder you are using set up as the following:

```JSON
{
    "signatures": [
        "Candidates/Test1.png",
        "Candidates/Test2.png",
        "Candidates/Test3.png",
        "Candidates/Test4.png",
        "Candidates/Test5.png"
    ]
}
```
Where `Candidates/Testi.png` is the path to the ith Candidate to sign the form

If you want to use the Ballot Committee Signature Block for any of these (`Credentialing Authority` = `ballot_committee`) put a file called `ballot_committee.json` in the signatures folder/subfolder you are using set up as the following:

```JSON
{
    "signatures": [
        "Candidates/Test1.png",
        "Candidates/Test2.png",
        "Candidates/Test3.png",
        "Candidates/Test4.png",
        "Candidates/Test5.png"
    ],
    "stance" : "Supporting",
    "issue" : "Puppies for All",
    "committee" : "Ohioans for Puppies",
    "chair_signature" : "TestSignature.jpg"
}
```
Where `Candidates/Testi.png` is the path to the ith member of the ballot committee to sign the form

Generally you will only need to include "signatures" or "chair_signature" (depending on the form) and can leave the other one off.

If you want to use the Single Candidate Signature Block for any of these (`Credentialing Authority` = `single_candidate`) put a file called `single_candidate.json` in the signatures folder/subfolder you are using set up as the following:

```JSON
{
    "signatures": [
        "Candidates/Test1.png"
    ],
    "candidate_name" : "Fancy Signature"
}
```
Where `Candidates/Test1.png` is the path to the candidate's signature.

`resources/signatures` is set up as a signatures folder to use for the demo case `lbj_demo_export.csv`

If you want to run this script with this folder to see how it works, run the following command:

```commandline
poetry run generate_pdfs_from_lbj -d lbj_demo_export.csv
```
OR
```commandline
venv/Scripts/generate_pdfs_from_lbj -d lbj_demo_export.csv
```

---
### Step 4: Set up the County Email Record JSON Config File

Save this JSON file somewhere in the `resources/email_records` folder or in a subfolder.

This file keeps a record of each county and the email for the BOE for that county.

This file should be formated like this:
```JSON
{
  "email_records": [
    {
      "county": "Adams",
      "email": "michael.a.bending@gmail.com"
    },
    {
      "county": "Allen",
      "email": "michael.a.bending@gmail.com"
    }
  ]
}
```

See `resources/email_records/dummy_email_addresses.json` for an example. You can copy this file and replace all the placeholder emails with the real emails. Please do not actually use this file. It will send me 88 emails and I will be sad at you.

---
### Step 5: Run the Script
```commandline
poetry run generate_pdfs_from_lbj -d lbj_data -f form -o output -s signatures -e email_record
```
    where:
        <lbj_data> is the Augmented LBJ Export you made in Step 2
        <form> is the name of the form you want to use (e.g. 214-a)
        <output> is the folder in "output" where the output should be saved
        <signatures> is the folder in "resources/signatures" where the signatures live (from Step 3)
        <email_record> is the JSON file you set up in Step 4

---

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