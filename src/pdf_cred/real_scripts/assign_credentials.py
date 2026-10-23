import click
import datetime
import pandas as pd
from pdf_cred.utils.path import path_utils

morning_time = datetime.time(6, 30)  # 6:30AM
afternoon_time = datetime.time(13, 0)  # 1:00PM
evening_time = datetime.time(19, 30)  # 7:30 PM

precinct_column = "Polling Location"
start_time_column = "Start Time"
end_time_column = "End Time"
credential_column = "Credential Authority"


def merge_in_rover_flag(
    observer_df: pd.DataFrame, flag_df: pd.DataFrame
) -> pd.DataFrame:
    flag_df = flag_df[["van_id", "rover"]]
    # merge in rover status
    merged_df = pd.merge(
        observer_df, flag_df, how="left", left_on="VAN ID", right_on="van_id"
    )

    # sort so the rovers are first
    sorted_df = merged_df.sort_values(by="rover", na_position="last")

    # find all entries that are duplicated AND don't have a Precinct Assigned
    duplicated_df = sorted_df[sorted_df.duplicated(subset="VAN ID", keep=False)].dropna(
        subset="Precinct"
    )

    # if 'rover' is  NA then add it to the validation dataframe and print them out (this should be empty in theory)
    validation_df = duplicated_df[duplicated_df["rover"].isna()]
    if not validation_df.empty:
        print(
            f"WARNING: found non rovers with multiple rows: {validation_df.drop_duplicates(subset="VAN ID")[["First Name", "Last Name", "Polling Location"]]}"
        )

    # if 'rover' is True AND Polling Location matches print out the double covered Polling Location
    validation_df = duplicated_df[
        duplicated_df.duplicated(subset="Polling Location", keep=False)
    ]
    if not validation_df.empty:
        print(
            f"WARNING: found multiple rovers assigned to the same precinct (or the same rover multiple times): {validation_df[["First Name", "Last Name", "Polling Location"]]}"
        )

    # return the sorted merged df
    return sorted_df


def rebuild_assignment_map(master_df: pd.DataFrame) -> dict[tuple[str, str], list[str]]:
    assignment_map = {}
    for _, row in master_df.iterrows():
        row = row.replace({float("NaN"): None})  # type: ignore
        precinct = row.get(precinct_column)
        start_time_string = row.get(start_time_column)
        end_time_string = row.get(end_time_column)
        assignment = row.get(credential_column)
        if None not in [precinct, start_time_string, end_time_string]:
            start_time = datetime.datetime.strptime(
                start_time_string, "%I:%M %p"
            ).time()
            end_time = datetime.datetime.strptime(end_time_string, "%I:%M %p").time()

            am_key = (precinct, "AM")
            pm_key = (precinct, "PM")

            # AM shift
            if start_time == morning_time and end_time == afternoon_time:
                assignment_map[am_key] = assignment_map.get(am_key, []) + [assignment]
            # PM Shift
            elif start_time == afternoon_time and end_time == evening_time:
                assignment_map[pm_key] = assignment_map.get(pm_key, []) + [assignment]
            # All day shift
            elif start_time == morning_time and end_time == evening_time:
                assignment_map[am_key] = assignment_map.get(am_key, []) + [assignment]
                assignment_map[pm_key] = assignment_map.get(pm_key, []) + [assignment]
            else:
                raise Exception(f"Confusing Shift: {row}")
    return assignment_map


def add_credentials(
    df: pd.DataFrame, assignment_map: None | dict[tuple[str, str], list[str]] = None
) -> pd.DataFrame:
    authorities = ["state_party", "candidates", "central_committee"]

    # if there has no one who's been previously assigned use an empty dict
    # otherwise use the dict keeping track of who's already been assigned
    if assignment_map is None:
        assignment_map = {}
    new_col = []
    for _, row in df.iterrows():
        row = row.replace({float("NaN"): None})  # type: ignore
        precinct = row.get(precinct_column)
        start_time_string = row.get(start_time_column)
        end_time_string = row.get(end_time_column)
        if None not in [precinct, start_time_string, end_time_string]:
            start_time = datetime.datetime.strptime(
                start_time_string, "%I:%M %p"
            ).time()
            end_time = datetime.datetime.strptime(end_time_string, "%I:%M %p").time()

            am_key = (precinct, "AM")
            pm_key = (precinct, "PM")
            # AM shift
            if start_time == morning_time and end_time == afternoon_time:
                assignment = None
                for authority in authorities:
                    if authority not in assignment_map.get(am_key, []):
                        assignment = authority
                        break
                if assignment is None:
                    print(f"WARNING: Cannot create assignment for {row}")
                else:
                    assignment_map[am_key] = assignment_map.get(am_key, []) + [
                        assignment
                    ]
                new_col.append(assignment)
            # PM Shift
            elif start_time == afternoon_time and end_time == evening_time:
                assignment = None
                for authority in authorities:
                    if authority not in assignment_map.get(pm_key, []):
                        assignment = authority
                        break
                if assignment is None:
                    print(f"WARNING: Cannot create assignment for {row}")
                else:
                    assignment_map[pm_key] = assignment_map.get(pm_key, []) + [
                        assignment
                    ]
                new_col.append(assignment)
            # All day shift
            elif start_time == morning_time and end_time == evening_time:
                assignment = None
                for authority in authorities:
                    if authority not in assignment_map.get(
                        am_key, []
                    ) and authority not in assignment_map.get(pm_key, []):
                        assignment = authority
                        break
                if assignment is None:
                    print(f"WARNING: Cannot create assignment for {row}")
                else:
                    assignment_map[am_key] = assignment_map.get(am_key, []) + [
                        assignment
                    ]
                    assignment_map[pm_key] = assignment_map.get(pm_key, []) + [
                        assignment
                    ]
                new_col.append(assignment)
            else:
                raise Exception(f"Confusing Shift: {row}")
        else:
            new_col.append(None)

    new_df = df.copy()
    new_df[credential_column] = new_col
    return new_df


def find_location_matches(
    lbj_df: pd.DataFrame, master_df: pd.DataFrame
) -> pd.DataFrame:
    locations = lbj_df["Polling Location"].tolist()
    if len(locations) != len(set(locations)):
        print(f"WARNING: Some duplicate locations amongst new assignments: {locations}")

    return master_df[master_df["Polling Location"].isin(locations)].copy()

    """OLD:
    # find all the rows in master that match the locations in the lbj export, aren't rovers, and are current
    current_df = master_df[master_df["rover"].isna() & master_df["Current"]].copy()
    location_matches_df = current_df[current_df["Polling Location"].isin(locations)].copy()

    if len(location_matches_df) != len(lbj_df):
        print("WARNING: size of location matches doesn't match size of LBJ export")

    return location_matches_df
    """


def add_column_based_on_match(
    df1: pd.DataFrame, df2: pd.DataFrame, match_on: str, to_add: str
) -> pd.DataFrame:
    """
    Add a column from the first dataframe to the second dataframe

    :param df1: first dataframe
    :param df2: second dataframe
    :param match_on: which column to match on
    :param to_add: which column in the second column to add
    :return:
    """

    return pd.merge(df1, df2[[match_on, to_add]], how="left", on=match_on)


def update_credentials(
    lbj_df: pd.DataFrame, master_df: pd.DataFrame, not_placeholder: bool = False
) -> pd.DataFrame:
    # find the placeholders
    placeholders_df = master_df[master_df["Amended"] == False]

    # find the non placeholders
    # observers_df = master_df[master_df["Amended"]==True]

    # find everyone (including rovers) assigned to any of the new assignment locations
    location_matches_df = find_location_matches(lbj_df=lbj_df, master_df=master_df)

    # add Credentialing Authority to LBJ data based on the location matches
    lbj_cred_df = add_column_based_on_match(
        lbj_df,
        location_matches_df,
        match_on="Polling Location",
        to_add="Credential Authority",
    )

    # grab the lbj_cred for the rows where we were able to match 'Current' and 'Polling Location'
    lbj_cred_loc_df = lbj_cred_df.dropna(subset=["Credential Authority"])

    # set the lbj_cred with the placeholders for the rows where we could not match on 'Current' and 'Polling Location'
    lbj_cred_place_df = lbj_cred_df[lbj_cred_df["Credential Authority"].isna()].drop(
        columns="Credential Authority"
    )
    lbj_cred_place_df = add_column_based_on_match(
        lbj_cred_place_df,
        placeholders_df,
        match_on="Polling Location",
        to_add="Credential Authority",
    )

    # combine the lbj records credentialed by placeholder and credentialed by and old submission
    lbj_cred_df = pd.concat(
        objs=[lbj_cred_loc_df, lbj_cred_place_df], join="outer", ignore_index=True
    )

    # find the placeholders for the new entries
    relevant_placeholders_df = placeholders_df.merge(
        lbj_cred_df[["Assignment County", "Credential Authority"]], how="inner"
    )

    # set 'Amended' and 'Current' to FALSE for old entries
    location_matches_df.loc[:, "Amended"] = False
    location_matches_df.loc[:, "Current"] = False

    # set 'Amended' and 'Current' to TRUE for new entries
    lbj_cred_df.loc[:, "Amended"] = True
    lbj_cred_df.loc[:, "Current"] = True

    schema = [
        "Credential Authority",
        "First Name",
        "Last Name",
        "Address",
        "Assignment County",
        "Precinct",
        "Amended",
        "Polling Location",
        "rover",
        "Current",
    ]

    if not_placeholder:
        return pd.concat(
            objs=[location_matches_df, lbj_cred_df], join="outer", ignore_index=True
        )[schema]
    else:
        return pd.concat(
            objs=[relevant_placeholders_df, lbj_cred_df],
            join="outer",
            ignore_index=True,
        )[schema]


@click.command()
@click.argument("lbj_data", type=click.Path())
@click.argument("rover_flags", type=click.Path())
@click.argument("master_data", type=click.Path(), required=False)
def run_add_credentials(lbj_data: str, rover_flags: str, master_data: str):
    lbj_data = path_utils.get_data_file(lbj_data)
    rover_flags = path_utils.get_data_file(rover_flags)
    master_data = path_utils.get_data_file(master_data)

    observer_df = pd.read_csv(lbj_data)
    flag_df = pd.read_csv(rover_flags)

    # merge in rover flag
    merged_df = merge_in_rover_flag(observer_df=observer_df, flag_df=flag_df)

    # build dict of previous credentials
    assignment_map = rebuild_assignment_map(master_data)

    # add credentials to spreadsheet
    cred_df = add_credentials(df=merged_df, assignment_map=assignment_map)

    output_df = cred_df.dropna(subset=["Credential Authority"])
    output_df.to_csv(lbj_data.replace(".csv", "_with_cred.csv"), index=False)


@click.command()
@click.argument("lbj_data", type=click.Path())
@click.argument("master", type=click.Path())
@click.option(
    "--not_placeholder",
    "-n",
    "not_placeholder",
    type=bool,
    default=False,
    help="set this flag to use the old observer and not the placeholder observer",
    is_flag=True,
)
def run_assign_amended(lbj_data: str, master: str, not_placeholder: bool):
    lbj_data = path_utils.get_data_file(lbj_data)
    master = path_utils.get_data_file(master)

    lbj_df = pd.read_csv(lbj_data)
    master_df = pd.read_csv(master)

    output_df = update_credentials(
        lbj_df=lbj_df, master_df=master_df, not_placeholder=not_placeholder
    )
    output_df.to_csv(lbj_data.replace(".csv", "_new.csv"), index=False)
