## Generate PDFs

### Warning about Line Lengths while Generating PDFs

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