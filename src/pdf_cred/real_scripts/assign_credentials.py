import click
import json
import pandas as pd
from pdf_cred.utils.path import path_utils

# Credentialing Authorities
AUTHORITIES = ["state_party", "candidates", "central_committee"]

# LBJ Schema
FIRST_NAME_COLUMN = "First Name"
LAST_NAME_COLUMN = "Last Name"
VAN_ID_COLUMN = "VAN ID"
POLLING_LOCATION_COLUMN = "Polling Location"
PRECINCT_COLUMN = "Precinct"
ASSIGNMENT_COUNTY_COLUMN = "Assignment County"

LBJ_SCHEMA = [
    FIRST_NAME_COLUMN,
    LAST_NAME_COLUMN,
    VAN_ID_COLUMN,
    "Email",
    "Address",
    "County",
    "Phone Number",
    "Last Logged In",
    "Date",
    "Start Time",
    "End Time",
    "Role",
    POLLING_LOCATION_COLUMN,
    "Polling Location Address",
    "Polling Location LBJ ID",
    "Polling Location Phoenix ID",
    PRECINCT_COLUMN,
    "Precinct Address",
    "Board of Elections",
    ASSIGNMENT_COUNTY_COLUMN,
]


# Rover Schema
ROVER_COLUMN = "rover"
VAN_ID_ROVER_COLUMN = "van_id"

ROVER_SCHEMA = [VAN_ID_ROVER_COLUMN, ROVER_COLUMN]

# Master Schema
CREDENTIAL_COLUMN = "Credential Authority"
AMENDED_COLUMN = "Amended"
CURRENT_COLUMN = "Current"

MASTER_SCHEMA = [CREDENTIAL_COLUMN, CURRENT_COLUMN] + LBJ_SCHEMA + [AMENDED_COLUMN]

PRINT_SCHEMA = [FIRST_NAME_COLUMN, LAST_NAME_COLUMN, POLLING_LOCATION_COLUMN]


def validate_dataframe_schema(df: pd.DataFrame, schema: list[str], name: str = None):
    """
    raise Exception if the DataFrame has columns corresponding to the Schema

    :param df: the dataframe to check
    :param schema: the schema
    :param name: the name of the dataframe (if present)
    :return:
    """

    missing = []
    for column in schema:
        if column not in df.columns:
            missing.append(column)
    if len(missing) > 0:
        raise ValueError(
            f"ERROR: Spreadsheet is missing columns: {missing if name is None else name + ' | ' + str(missing)}"
        )


def merge_in_rover_flag(
    observer_df: pd.DataFrame, flag_df: pd.DataFrame
) -> pd.DataFrame:
    flag_df = flag_df[ROVER_SCHEMA]
    # merge in rover status
    merged_df = pd.merge(
        observer_df,
        flag_df,
        how="left",
        left_on=VAN_ID_COLUMN,
        right_on=VAN_ID_ROVER_COLUMN,
    )

    # sort so the rovers are first
    sorted_df = merged_df.sort_values(by=ROVER_COLUMN, na_position="last")

    # find all entries that are duplicated AND don't have a Precinct Assigned
    duplicated_df = sorted_df[
        sorted_df.duplicated(subset=VAN_ID_COLUMN, keep=False)
    ].dropna(subset=POLLING_LOCATION_COLUMN)

    # if 'rover' is  NA then add it to the validation dataframe and print them out (this should be empty in theory)
    validation_df = duplicated_df[duplicated_df[ROVER_COLUMN].isna()]
    if not validation_df.empty:
        print(
            f"WARNING: found non rovers with multiple rows: {validation_df.drop_duplicates(subset=VAN_ID_COLUMN)[PRINT_SCHEMA]}"
        )

    # if 'rover' is True AND Polling Location matches print out the double covered Polling Location
    validation_df = duplicated_df[
        duplicated_df.duplicated(subset=POLLING_LOCATION_COLUMN, keep=False)
    ]
    if not validation_df.empty:
        print(
            f"WARNING: found multiple rovers assigned to the same precinct (or the same rover multiple times): {validation_df[PRINT_SCHEMA]}"
        )

    # return the sorted merged df
    return sorted_df


def find_location_matches(
    lbj_df: pd.DataFrame, master_df: pd.DataFrame
) -> pd.DataFrame:
    """
    Find the rows in the master dataframe which are the same location as the lbj export

    :param lbj_df: LBJ Export
    :param master_df: Master Dataframe
    :return:
    """
    locations = lbj_df[POLLING_LOCATION_COLUMN].tolist()
    if len(locations) != len(set(locations)):
        print(f"WARNING: Some duplicate locations amongst new assignments: {locations}")

    return master_df[master_df[POLLING_LOCATION_COLUMN].isin(locations)].copy()


def rebuild_assignment_map(master_df: pd.DataFrame) -> dict[str, list[str]]:
    """
    use the master dataframe to rebuild the map of the assignments

    :param master_df: the master dataframe
    :return:
    """
    assignment_map = {}
    for _, row in master_df.iterrows():
        row = row.replace({float("NaN"): None})  # type: ignore
        precinct = row.get(POLLING_LOCATION_COLUMN)
        amended = row.get(
            AMENDED_COLUMN
        )  # all (and only) the Placeholders are marked Amended=False
        assignment = row.get(CREDENTIAL_COLUMN)
        if amended and precinct is not None:
            assignment_map[precinct] = assignment_map.get(precinct, []) + [assignment]
    return assignment_map


def add_credentials(
    df: pd.DataFrame, assignment_map: None | dict[str, list[str]] = None
) -> pd.DataFrame:
    # if there has no one who's been previously assigned use an empty dict
    # otherwise use the dict keeping track of who's already been assigned
    if assignment_map is None:
        assignment_map = {}
    else:
        with open("resources/data/lbj_data/pre_dump.json", "w") as jf:
            json.dump(assignment_map, jf, indent=4)
    new_col = []
    for _, row in df.iterrows():
        row = row.replace({float("NaN"): None})  # type: ignore
        precinct = row.get(POLLING_LOCATION_COLUMN)
        if precinct is None:
            new_col.append(None)
        else:
            assignment = None
            for authority in AUTHORITIES:
                if authority not in assignment_map.get(precinct, []):
                    assignment = authority
                    break
            if assignment is None:
                print(
                    f"WARNING: Insufficient Credentials. Cannot create assignment for:\n{row[PRINT_SCHEMA]}"
                )
            else:
                assignment_map[precinct] = assignment_map.get(precinct, []) + [
                    assignment
                ]
            new_col.append(assignment)
    new_df = df.copy()
    new_df[CREDENTIAL_COLUMN] = new_col
    with open("resources/data/lbj_data/post_dump.json", "w") as jf:
        json.dump(assignment_map, jf, indent=4)
    return new_df


def grab_placeholders(
    lbj_cred_df: pd.DataFrame, master_df: pd.DataFrame
) -> pd.DataFrame:
    """
    grab the placeholders from the master dataframe

    :param lbj_cred_df: LBJ Export
    :param master_df:  Master Dataframe
    :return:
    """
    # find the placeholders
    placeholders_df = master_df[master_df[AMENDED_COLUMN] == False].copy()
    relevant_placeholders_df = placeholders_df.merge(
        lbj_cred_df[[ASSIGNMENT_COUNTY_COLUMN, CREDENTIAL_COLUMN]],
        how="inner",
        on=[ASSIGNMENT_COUNTY_COLUMN, CREDENTIAL_COLUMN],
    )
    return relevant_placeholders_df.drop_duplicates()


@click.command()
@click.argument("lbj_data", type=click.Path())
@click.argument("rover_flags", type=click.Path())
@click.argument("master_data", type=click.Path(), required=False, default=None)
def run_add_credentials(
    lbj_data: str, rover_flags: str, master_data: None | str = None
):
    lbj_data = path_utils.get_data_file(lbj_data)
    rover_flags = path_utils.get_data_file(rover_flags)
    assignment_map = None
    master_df = None
    if master_data is not None:
        master_data = path_utils.get_data_file(master_data)
        master_df = pd.read_csv(master_data)

    observer_df = pd.read_csv(lbj_data)
    validate_dataframe_schema(df=observer_df, schema=LBJ_SCHEMA, name="LBJ Data")
    flag_df = pd.read_csv(rover_flags)
    validate_dataframe_schema(df=flag_df, schema=ROVER_SCHEMA, name="Rover Data")

    # build dict of previous credentials
    if master_df is not None:
        validate_dataframe_schema(
            df=master_df, schema=MASTER_SCHEMA, name="Master Data"
        )
        assignment_map = rebuild_assignment_map(master_df=master_df)

    # merge in rover flag
    merged_df = merge_in_rover_flag(observer_df=observer_df, flag_df=flag_df)

    # add credentials to spreadsheet
    cred_df = add_credentials(df=merged_df, assignment_map=assignment_map)

    output_df = cred_df.dropna(subset=[CREDENTIAL_COLUMN])
    output_df[CURRENT_COLUMN] = True
    output_df[AMENDED_COLUMN] = True

    # save out credentials spreadsheet
    output_df[MASTER_SCHEMA].to_csv(
        lbj_data.replace(".csv", "_with_cred.csv"), index=False
    )

    if master_df is not None:
        # add the output to the master spreadsheet and save out the result
        update_master_df = pd.concat(
            objs=[master_df, output_df], join="outer", ignore_index=True
        )[MASTER_SCHEMA]
        update_master_df.to_csv(
            master_data.replace(".csv", "_updated.csv"), index=False
        )

        # find all relevant placeholders
        placeholders_df = grab_placeholders(lbj_cred_df=output_df, master_df=master_df)

        # compile the spreadsheet for generating PDFs for the Boards of Election and save out the result
        boe_df = pd.concat(
            objs=[placeholders_df, output_df], join="outer", ignore_index=True
        )[MASTER_SCHEMA]
        boe_df.to_csv(lbj_data.replace(".csv", "_for_boe.csv"), index=False)
