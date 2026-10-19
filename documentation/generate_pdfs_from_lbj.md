## Generate PDFs from LBJ Export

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