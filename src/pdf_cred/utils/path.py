"""
path.py

This file presents to the user a Singleton Object "path_utils"

This object allows the user to find various project level folders

path_utils.set_project_root() allows the user to set the root folder
that the project lives in (use this if you are running from a folder besides "credentialing"
"""

import os


class _PathUtils:
    _path_to_project_root: str = "."

    def __init__(self):
        pass

    def set_project_root(self, project_root: str):
        """
        set the location of the project root directory "i.e. where is 'credentialing'?"
        :param project_root: the location of the root directory
        :return:
        """
        self._path_to_project_root = project_root

    def get_project_root(self) -> str:
        """
        find the currently set location of the project root directory
        :return: the project root directory
        """
        return self._path_to_project_root

    def get_resources_folder(self) -> str:
        """
        find the location of the resources directory
        :return: location of "resources"
        """
        return os.path.join(self._path_to_project_root, "resources")

    def get_output_folder(self) -> str:
        """
        find the location of the output directory
        :return: location of "output"
        """
        return os.path.join(self._path_to_project_root, "output")

    def get_sos_form(self, sos_form: str) -> str:
        """
        get a particular file in the "sos_forms" directory
        :param sos_form: the name of the file
        :return: the location of the file in the "sos_forms" directory
        """
        return os.path.join(self.get_resources_folder(), "sos_forms", sos_form)

    def get_form_config(self, form_config: str) -> str:
        """
        get a particular file in the "form_configs" directory
        :param form_config: the name of the file
        :return: the location of the file in the "form_configs" directory
        """
        return os.path.join(self.get_resources_folder(), "form_configs", form_config)

    def get_csv_config(self, csv_config: str) -> str:
        """
        get a particular file in the "csv_configs" directory
        :param csv_config: the name of the file
        :return: the location of the file in the "csv_configs" directory
        """
        return os.path.join(self.get_resources_folder(), "csv_configs", csv_config)

    def get_line_length_config(self, config: str) -> str:
        """
        get a particular file in the "line_length_configs" directory
        :param config: the name of the file
        :return: the location of the file in the "line_length_configs" directory
        """
        return os.path.join(self.get_resources_folder(), "line_length_configs", config)

    def get_signature_file(self, signature_file: str) -> str:
        """
        get a particular file in the "signatures" directory
        :param signature_file: the name of the file
        :return: the location of the file in the "signatures" directory
        """
        return os.path.join(self.get_resources_folder(), "signatures", signature_file)

    def get_data_file(self, data_file: str) -> str:
        """
        get a particular file in the "data" directory
        :param data_file: the name of the file
        :return: the location of the file in the "data" directory
        """
        return os.path.join(self.get_resources_folder(), "data", data_file)

    def get_email_record_file(self, record_file: str) -> str:
        """
        get a particular file in the "email_records" directory
        :param record_file: the name of the file
        :return: the location of the file in the "email_records" directory
        """
        return os.path.join(self.get_resources_folder(), "email_records", record_file)


path_utils = _PathUtils()
