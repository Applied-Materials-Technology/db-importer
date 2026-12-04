import pandas as pd
import json
import sys
import os 
from enum import Enum
from pathlib import Path
from typing import List
from dbimporter.logger import logger
from dbimporter.fix_structure.default import Default

class Issues():

    """
        Check the file

        Parameters
        -------

            output_types
                The fixer that will be used for restructure
            sheet_names: bool
                Whether or not an issue was found with sheet names.
                Set to True is error is found.
            sheet1_columns: bool
                Whether or not an issue was found with sheet1 column names.
                Set to True is error is found.
            units: bool
                Whether or not an issue was found with units.
                Set to True is error is found.
            missing_units: dict
                What units are missing from the structure
            file_overwrite: bool
                Toggle if original file is overwritten during restructure
                Defaults to False
    """

    def __init__(self,
                 output_type = None,
                 sheet_names: bool = None,
                 sheet1_columns: bool = None,
                 units: bool = None,
                 missing_units: dict = None,
                 mismatched_units: dict = None,
                 time_monotonic: bool = None,
                 time_monotonic_issues: dict = None,
                 file_overwrite: bool = False,
                 general_output: str = None):
        
        self.output_type = output_type
        self.sheet_names = sheet_names
        self.sheet1_columns = sheet1_columns
        self.units = units
        self.missing_units = missing_units
        self.mismatched_units = mismatched_units
        self.time_monotonic = time_monotonic
        self.time_monotonic_issues = time_monotonic_issues
        self.file_overwrite = file_overwrite
        self.general_output = general_output

    def make_general_output(self, attribute, value):
        with open(self.general_output, "w") as f:
            f.write(attribute+": "+value+"\n")
            f.close()

    def sheet_name(self):

        """
        Checks if any issue with the sheet names were detected
        """

        try:
            if self.sheet_names is True:
                self.printing_subject("sheet names")
                self.output_type.start_sheet_name()
                self.file_overwrite = True 

                return None
            else:
                return None
            
        except:
            logger.warning("Could not automatically fix sheet names")

            return None


    def sheet1_column(self):

        """
        Checks if any issue with the sheet1 column was detected
        """

        try:
            if self.sheet1_columns is True:
                self.printing_subject("sheet1 columns")
                self.output_type.start_sheet1_column()
                self.file_overwrite = True

                return None
            else:
                return None
        except:
            logger.warning("Could not automatically fix sheet 1 names")

            return None


    def unit(self):

        """
        Checks if any issue with the units was detected, and attempts to fix them with
        the unit fixer
        """

        try:
            if self.units is True:
                self.printing_subject("units")
                self.output_type.start_missing_units()
                self.file_overwrite = True

                return None
            else:
                return None
            
        except:
            logger.warning("Could not automatically fix units")

            return None


    def printing_subject(self, 
                         subject: str):
        
        """
        Indicate to the use what is currently being restructered
        """

        print(f"Checking for {subject}....")


    def check_self(self,
                   headers: List,
                   data: dict,
                   original_file: Path):
        

        if self.output_type.new_filename is None:
            input_path = Path(self.output_type.filename)
            self.output_type.new_filename = (
                input_path.parent / f"{input_path.stem}_fixed.xlsx"
            )

        prompt_func = getattr(self, "prompt_func", input)
        self.output_type.set_up_file(prompt_func=prompt_func)

        self.output_type.set_data()
        self.sheet_name()
        self.sheet1_column()
        self.unit()

         
    def check_sheets(self, 
                     sheet_names: list,
                     expected_structure: dict):

        """
        Check if the sheets are the expected names, and mark as true if correct


        Parameters
        ----------

            sheet_names: list
                Names of the sheets of an excel file
        """

        expected_sheet_names = expected_structure["sheet_names"]

        if sheet_names == expected_sheet_names:
            self.sheet_names = True
        elif sheet_names != expected_sheet_names:
            logger.warning(f"Sheet name incorrect, expected {expected_sheet_names}, got {sheet_names}")
            self.sheet_names = False
        else:
            logger.error("Sheets name check could not be determined")
            self.sheet_names = False


    def check_column_names(self, 
                           real_column_names: list, 
                           expected_column_names: list, 
                           sheet_name: str):


        """
        Check if the columns are the expected names, and specifiy missing or unexpected column
        checks box if correct,
        does not account for the order of columns


        Parameters
        ----------

            real_column_names: list
                The column names found in the specified sheet
            expected_column_names: list
                The column names that are expected to be in the df
            sheet_name: str
                The name of the sheet being looked at

        """

        if sorted(real_column_names) == sorted(expected_column_names):
            self.sheet1_columns = True
            logger.info(f"Column names correct for sheet {sheet_name}")
        elif sorted(real_column_names) != sorted(expected_column_names):
            self.sheet1_columns = False
            logger.warning(f"Column names incorrect in sheet {sheet_name}, expected {expected_column_names}, got {real_column_names}")
            unique_to_real = set(real_column_names) - set(expected_column_names)
            unique_to_expected = set(expected_column_names) - set(real_column_names)
            if len(unique_to_real) > 0:
                logger.error(f"The {unique_to_real} column not expected in {sheet_name}, but was found")
            if len(unique_to_expected) > 0:
                logger.warning(f"The {unique_to_expected} column expected in {sheet_name}, but wasn't found")
        else:
            logger.error("Column name check could not be determined")
            self.sheet1_columns = False


    def check_units_nan(self, 
                        columnname: str, 
                        unitlist: list, 
                        sheet_name: str,
                        expected_units: list = None):

        """
        Check if there are any nan units, checks box if there are none.
        If expected_units is provided, compare actual units against them.


        Parameters
        ----------

            columnname: str
                Names of the columns to look for look for units for
            unitlist: list
                The units that that are expected to be in the df
            sheet_name: str
                The name of the sheet being looked at
            expected_units: list
                The units expected for each column, e.g. from
                expected_json["column_units"]. Skipped if None.

        """

        checknan = False

        checknan_list = pd.Series(unitlist).isnull()

        no_units = []

        for i in range(len(checknan_list)):
            if checknan_list[i] == True:
                checknan = True
                wrong_column = columnname[i]
                no_units.append(wrong_column)
                error_msg = f"The column {wrong_column} in sheet {sheet_name} has no units"
                logger.error(error_msg)
                self.missing_units = no_units
            else:
                continue

        if checknan is True:
            self.units = False
        elif checknan is False:
            self.units = True
        else:
            logger.error("Unit existence check could not be determined")
            self.units = False

        if expected_units is None:
            return

        if len(unitlist) != len(expected_units):
            logger.error(f"Unit count mismatch in sheet {sheet_name}, expected {expected_units}, got {list(unitlist)}")
            self.units = False
            return

        mismatched = []
        for col, actual, expected in zip(columnname, unitlist, expected_units):
            if pd.isna(actual):
                continue
            if str(actual).strip() != str(expected).strip():
                mismatched.append(col)
                logger.error(f"Wrong unit for column {col} in sheet {sheet_name}: got '{actual}', expected '{expected}'")

        if mismatched:
            self.mismatched_units = mismatched
            self.units = False

    def check_time_monotonic(self,
                             sheet_data,
                             sheet_name: str):
        """
        If the sheet has a "time" column, check values strictly
        increase going down the column.

        Skips (passes) sheets with no time column. Coerces to
        numeric so a leading units row like "(s)" is ignored.

        Parameters
        ----------

            sheet_data:
                DataFrame parsed from the sheet being checked
            sheet_name: str
                The name of the sheet being looked at
        """

        time_col = None
        for col in sheet_data.columns:
            if str(col).strip().lower() == "time":
                time_col = col
                break

        if time_col is None:
            logger.info(f"No time column in sheet {sheet_name}, skipping time check")
            self.time_monotonic = True
            return

        numeric = pd.to_numeric(sheet_data[time_col], errors="coerce").dropna()
        values = numeric.values

        if len(values) < 2:
            logger.error(f"Not enough numeric time values in sheet {sheet_name} to check increase")
            self.time_monotonic = False
            self.time_monotonic_issues = {sheet_name: "insufficient numeric values"}
            return

        bad_idx = None
        for pos in range(1, len(values)):
            if not values[pos] > values[pos - 1]:
                bad_idx = pos
                break

        if bad_idx is not None:
            prev_row = numeric.index[bad_idx - 1]
            curr_row = numeric.index[bad_idx]
            logger.error(
                f"Time does not increase in sheet {sheet_name}: "
                f"{values[bad_idx - 1]} (row {prev_row}) -> {values[bad_idx]} (row {curr_row})"
            )
            self.time_monotonic = False
            self.time_monotonic_issues = {
                sheet_name: f"row {curr_row} value {values[bad_idx]} <= row {prev_row} value {values[bad_idx - 1]}"
            }
        else:
            logger.info(f"Time values increase correctly in sheet {sheet_name}")
            self.time_monotonic = True


def fix_file(filename: Path, 
             issuesfile: Path):
    
    """
    
        Start the process of fixing issues with an issues json


        Parameters
        ----------

            filename: Path
                The path to the file to be restructured
            issuesfile: Path
                The path to the file that has the issues information

    """
    
    try:
        with open(issuesfile) as myissues:
            issues_json = json.load(myissues)
    except (OSError, json.JSONDecodeError):
        logger.error(f"Json file {filename} could not be opened")
        issues_json = None

    issues = Issues(output_type=Default(filename=filename))
    issues.sheet_names = issues_json["sheet_names"]
    issues.sheet1_columns = issues_json["sheet1_columns"]
    issues.units = issues_json["units"]
    issues.missing_units = issues_json["missing_units"]
    issues.mismatched_units = issues_json.get("mismatched_units")
    issues.time_monotonic = issues_json.get("time_monotonic")
    issues.time_monotonic_issues = issues_json.get("time_monotonic_issues")


    if filename.lower().endswith('.csv'):
        df = pd.read_csv(filename, on_bad_lines='skip')
    elif filename.lower().endswith('.xlsx'):
        df = pd.ExcelFile(filename)

    try:
        sheets = {}
        sheet_names = df.sheet_names
        for i in sheet_names:
            sheets[i] = df.parse(i)
    except AttributeError:
        logger.info("File format has no sheets")
        sheet_names = [filename]
        sheets = {filename: df}

    issues.check_self(sheet_names, sheets, filename)