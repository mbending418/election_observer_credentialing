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

# Usage of this Package

This Package is primarily used to fill out Election Observer Forms from the [Ohio Secretary of States Website](https://www.ohiosos.gov/elections/elections-administration/forms-and-petitions).
Specifically forms 214A, 214B, 215A, 215B, ... , 219A, 219B.

There are two scripts to generate forms:
    
1.) `generate_pdfs`

2.) `generate_pdfs_from_lbj`

There is one script to send these forms in emails to the Boards of Elections for Filing

1.) `send_emails`

The links below detail how to set up the data for usage in the scripts and then use the scripts.

---
# [Click here to for how to run Demos](documentation/demos.md)

# [Click Here for overview on how to get --help options from command line](documentation/quick_run.md)

---

#  Click the links below for an In Depth How to Run the Main Scripts

## [Generate PDFs](documentation/generate_pdfs.md)

## [Generate PDFs from LBJ Export](documentation/generate_pdfs_from_lbj.md)

## [Send Emails](documentation/send_emails.md)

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

