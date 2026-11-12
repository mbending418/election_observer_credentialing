import json

from pdf_cred.datatypes.field_locations import (
    ObserverFormALocations,
    ObserverFormBLocations,
)
from pdf_cred.datatypes.typing import FORM_OPTIONS
from pdf_cred.utils.path import path_utils


def get_form_config(
    form: FORM_OPTIONS,
) -> ObserverFormALocations | ObserverFormBLocations:
    """

    :param form:
    :return:
    """

    with open(path_utils.get_form_config(form + ".json"), "r") as json_file:
        form_dict = json.load(json_file)
    if "a" in form:
        return ObserverFormALocations(**form_dict)
    elif "b" in form:
        return ObserverFormBLocations(**form_dict)
    else:
        raise TypeError(f"Unknown Form Type: {form}")
