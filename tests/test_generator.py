import pandas as pd
from pdf_cred.data_preprocessing import observer_form_record_generator
from pdf_cred.datatypes.compound_records import FormRecord
from tests.fixtures import parameter_records, parameter_dataframe, COLUMN_HEADERS

def test_form_record_generator(parameter_records: list[FormRecord],
                               parameter_dataframe : pd.DataFrame):
    """
     Test that the FormRecords created by the observer_form_record_generator are identical to the ones
     that were used to create the form record

    :param parameter_records: the form records that were used to make the dataframe
    :param parameter_dataframe: a dataframe holding all the information from the list of Form Records in tabular form
    :return:
    """
    form_records = [form_record for form_record in observer_form_record_generator(df=parameter_dataframe,csv_spec=COLUMN_HEADERS)]

    for form_record in form_records:
        assert form_record in parameter_records, f"record_generator generated invalid FormRecord: {form_record}"

    for record in parameter_records:
        assert record in form_records, f"record_generator failed to generated FormRecord: {record}"

    assert len(form_records) == len(parameter_records), f"form_records not the same size as parameter_records. Duplicate Records suspected"

