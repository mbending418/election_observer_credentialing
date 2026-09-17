# Requirements:

    python = ">=3.12"
    poetry ">=2.0.0","<3.0.0>" (optional)

# Installation

Using Poetry:

    cd credentialing
    poetry install

Using venv (python virtual environment)

    cd credentialing
    python -m venv venv
    venv/Scripts/pip install .

# Run Demos    

Using Poetry

    poetry run pdf_generation_demo
    poetry run pdf_from_csv_demo
    
Using the venv you set up earlier
    
    venv/Scripts/pdf_generation_demo
    venv/Scripts/pdf_from_csv_demo

# Run Scripts
Use the flag "--help" to get the options for the script

Using Poetry

    poetry run generate_pdfs --help
    poetry run send_emails --help

Using the venv you set up earlier

    venv/Scripts/generate_pdfs --help
    venv/Scripts/send_emails --help