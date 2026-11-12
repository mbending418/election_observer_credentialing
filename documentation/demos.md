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