import pandas as pd
import json
import sys
from pathlib import Path
from dbimporter.logger import logger, change_logging_level, set_log_formatter
from typing import List
from dbimporter.issuescheck import Issues
from dbimporter.fix_structure import *
from dbimporter.printing import Printer
from dataset import structpaths

printer = Printer()

class Check():

    """
        Check the file

        Parameters
        -------

            filename : str
                The name of the json file that contains the expected data structure
                for the provided file
            console_loglevel: int | str
                Lowest level of logs to display in the console
                Defaults to 0 (show all logs)
            file_loglevel: int | str
                Lowest level of logs to write to the log file
                Defaults to 10 (Write all logs)
            no_restructure: bool
                Turn off asking attempts to restructure files that failed checks
                Defaults to False
            issues
                Class that checks issues and stores default
            file_type
                Name of the file type
            expected_json
                Structure info about specific file type specified
            no_log_colour: bool
                Turn off colouring of logs in console.
                Defaults to False
            automatic_start: bool
                Whether the checker runs after the Checker has been created. Set to 
                False to set Checker settings before checks

    """

    def __init__(self,
                 filename: str = None,
                 console_loglevel: int | str = 0,
                 file_loglevel: int | str = 10,
                 no_restructure: bool = False,
                 issues = None,
                 file_type = None,
                 expected_json = None,
                 no_log_colour: bool = False,
                 automatic_start: bool = True,
                 prompt_func=None):
        
        self.filename = filename
        self.console_loglevel = self.loglevelcheck(console_loglevel)
        self.file_loglevel = self.loglevelcheck(file_loglevel)
        self.no_restructure = no_restructure
        self.issues = issues
        self.file_type = file_type
        self.expected_json = expected_json
        self.no_log_colour = no_log_colour
        self.automatic_start = automatic_start
        self.prompt_func = prompt_func or input

        print(type(self.filename))

        if isinstance(self.filename, tuple):
            logger.critical(f"No file selected")
            raise FileExistsError("No file has been selected")

        if self.no_log_colour is True:
            set_log_formatter()

        if self.issues == None:
            self.issues = Issues(general_output="my_output.json")

        if self.expected_json is None:
            filename, expected_json = self.get_expected_json()
            self.expected_json = expected_json
            logger.warning(f"json has been set as {self.expected_json}")

        if self.file_loglevel > 30:
            logger.error("Log file must be set to severity threshold 30 or lower, setting to 30")
            self.file_loglevel = 30

        self.set_output_type()

        if self.automatic_start == True:
            self.start(self.filename)

    def set_output_type(self):

        """
        Chooses the associated restructure code for the file input.
        
        """

        if self.file_type is None:
            self.file_type = "default"
        if self.file_type == "default":
            self.issues.output_type = default.Default(filename=self.filename)
        if self.file_type == "tensile":
            self.issues.output_type = tensile.Tensile(filename=self.filename)

    def get_expected_json(self):

        """
        Chooses the associated json settings for the file type provided.

        Returns
        -------

            filename : Path
                The name of the json file that contains the expected data structure
                for the provided file
            json_data : dict
                The data from the settings json file
        """

        filename = structpaths.set_json(self.file_type)

        try:
            with open(filename) as file:
                json_data = json.load(file)
        except (OSError, json.JSONDecodeError):
            logger.error(f"Json file {filename} could not be opened")
            json_data = None
            
        return filename, json_data


    def loglevelcheck(self, 
                      loglevel: int | str):

        """
        Checks if the logging level set by the user is valid level. Returns this value
        if valid, and returns a default value if it is not.

        Parameters
        ----------

            loglevel: int | str
                The logging level specified by the user

        Returns
        -------

            loglevel : int | str
                A logging level that has been verified to be a valid logging
                level
        """

        logging_list = [0,10,20,30,40,50,60,
                        "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        
        if loglevel not in logging_list:
            logger.error(f"Logger must be a valid logging level, defaulting to 40")
            loglevel = 40

        return loglevel


    def read_data(self, 
                  filename: str):

        """
        Read from excel file to check and return dict of sheetname: sheet_data


        Parameters
        ----------

            filename: str
                Path to excel file to be checked for importing

        Returns
        -------

            sheet_names : list
                A list of the sheet names from the file being read
            sheets : dict
                A dictionary of the sheet_names and the pandas dataframe parsed from those sheets
        """

        if self.filename.lower().endswith('.csv'):
            df = pd.read_csv(self.filename, on_bad_lines='skip')
        elif self.filename.lower().endswith('.xlsx'):
            df = pd.ExcelFile(self.filename)

        try:
            self.issues.check_sheets(df.sheet_names, self.expected_json)
            sheets = {}
            sheet_names = df.sheet_names
            for i in sheet_names:
                sheets[i] = df.parse(i)
        except AttributeError:
            logger.info("File format has no sheets")
            sheet_names = [self.filename]
            sheets = {self.filename: df}

        return sheet_names, sheets


    def read_columns(self, 
                     location: str, 
                     sheet_data: pd.core.frame.DataFrame):

        """
        Read the name of the columns in a given sheet


        Parameters
        ----------

            location: int
                Integer position to read from df with iloc
            sheet_data: pandas.core.frame.DataFrame
                The data from the given sheet

        Returns
        -------

            columnlist : list
                A list of the column names from a given sheet
        """

        try:
            if self.expected_json is None:
                raise KeyError("expected_json is None")
            if self.expected_json["true_col"] == ["true"]:
                columnlist = list(sheet_data.columns.values)
            else:
                columnnames = sheet_data.iloc[location]
                columnlist = []
                for i in columnnames:
                    columnlist.append(i)
        except KeyError:
            logger.info("Could not find true_col specifier, setting to true automatically")
            columnlist = list(sheet_data.columns.values)

        return columnlist


    def start(self, 
              filename: str):

        """
        Runs the checking methods on the excel file


        Parameters
        ----------

            filename: str
                Path to excel file to be checked for importing
        """
        
        change_logging_level(self.console_loglevel, self.file_loglevel)

        sheet_names, sheets_data = self.read_data(filename)

        for i in sheet_names:         

            data_column_name = self.read_columns(0, sheets_data[i])
            print(f"data_column_name is {data_column_name}")

            jsoncolsdata = "cols"+"_"+i

            try:
                expect_col_names = self.expected_json[jsoncolsdata]
            except AttributeError:
                logger.debug(f"sheet names have no associated data")
                expect_col_names = ["Entry", "Material", "Heat", "Product", "Sub-product", "Test_Lab", "Specimen ID", "Internal ID"]

            self.issues.check_column_names(data_column_name, expect_col_names, i)

            try:
                unit_check = self.read_columns(1, sheets_data[i])
                expected_units = self.expected_json.get("column_units")
                self.issues.check_units_nan(data_column_name, unit_check, i, expected_units)
                unit_data = sheets_data[i].set_index(['Category'])
                units = [k for k in unit_data.xs("Unit")]
            except (IndexError, KeyError): # may need to capture more errors...
                logger.error(f"Units could not be found in sheet {i}")

            self.issues.check_time_monotonic(sheets_data[i], i)

        self.write_results(sheet_names, sheets_data)


    def write_results(self, 
                      sheet_names: dict, 
                      sheets_data: pd.core.frame.DataFrame):
        
        """

        Write the results of the issue tracker class to a text file

        Parameters
        ----------

            sheet_names: dict
                Path to excel file to be checked for importing
            sheets_data: pd.core.frame.DataFrame
                Path to excel file to be checked for importing

                            sheet_names : list
                A list of the sheet names from the file being read
            sheets : dict
                A dictionary of the sheet_names and the pandas dataframe parsed from those sheets
        """
        output_dir = Path("output")
        output_dir.mkdir(parents=True, exist_ok=True)

        #with open("output/output.txt", "w") as f:
        with open(output_dir / "output.txt", "w") as f:
            for i in self.issues.__dict__:
                f.write(i+": "+str(self.issues.__dict__[i])+"\n")
            f.close()

        with open(output_dir / "output.json", "w") as f2:
            issue_dict = {}
            for i in self.issues.__dict__:
                if i != "output_type":
                    issue_dict[i] = self.issues.__dict__[i]
                else:
                    pass
            json.dump(issue_dict, f2)
            

        self.output_message(sheet_names, sheets_data)

    def start_fix(self, sheet_names=None, sheets_data=None, gui=False, prompt_func=None):
        if prompt_func is not None:
            self.prompt_func = prompt_func
        if gui == True:
            sheet_names, sheets_data = self.read_data(self.filename)
        printer.wrap_text_star("Attempting to resolve issues automatically...")
        self.issues.prompt_func = self.prompt_func
        self.issues.check_self(sheet_names, sheets_data, self.filename)

        output_path = Path(self.issues.output_type.new_filename)
        if output_path.is_file():
            printer.wrap_text_star(f"Fixed file generated: {output_path}")
            return True

        printer.wrap_text_star("Could not resolve...")
        return False

    def output_message(self, 
                       sheet_names: dict, 
                       sheets_data: pd.core.frame.DataFrame):
        
        """
        Give results of check and ask to resolve issues
        """

        # Determine if any issue was found by checking the boolean status
        # attributes. None means "not checked / no issue", False means an issue.
        issue_statuses = [
            self.issues.sheet_names,
            self.issues.sheet1_columns,
            self.issues.units,
            self.issues.time_monotonic,
        ]
        issues_found = any(v is False for v in issue_statuses)

        if issues_found:
            printer.wrap_text_star("output/output.txt generated for overview results")
            printer.wrap_text_star("See dbimporter.logger.details.log for details about report")
            if self.no_restructure==False:
                try_restructure = self.prompt_func(
                    "Attempt to resolve issue automatically? (Y/N)\n"
                )
                if try_restructure.upper() == "Y":
                    #printer.wrap_text_star("Attempting to resolve issues automatically...")
                    #self.issues.check_self(sheet_names, sheets_data, self.filename)
                    self.start_fix(sheet_names, sheets_data, gui=False, prompt_func=self.prompt_func)
                else:
                    pass

                # Re-evaluate after attempted fix
                new_issues_found = any(v is False for v in issue_statuses)
                if new_issues_found:
                    printer.wrap_text_star("Could not resolve...")
                    if try_restructure.upper() == "Y":
                        print(f"See resolution attempt at {self.issues.output_type.new_filename}")
                    print("Please correct issues manually and try again")
            else:
                print("Please fix issues manually")
        else:
            print("No issues found")
            print("May proceed to ingestion attempt")
