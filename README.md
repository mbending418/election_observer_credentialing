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
    
Using the venv you set up earlier
    
    venv/Scripts/pdf_generation_demo