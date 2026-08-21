import os


class _PathUtils:
    _path_to_project_root: str = "."

    def __init__(self):
        pass

    def set_project_root(self, project_root: str):
        self._path_to_project_root = project_root

    def get_project_root(self) -> str:
        return self._path_to_project_root

    def get_resources_folder(self) -> str:
        return os.path.join(self._path_to_project_root, "resources")

    def get_output_folder(self) -> str:
        return os.path.join(self._path_to_project_root, "output")

    def get_sos_form(self, sos_form: str) -> str:
        return os.path.join(self.get_resources_folder(), "sos_forms", sos_form)

    def get_form_config(self, form_config: str) -> str:
        return os.path.join(self.get_resources_folder(), "form_configs", form_config)

    def get_csv_config(self, csv_config: str) -> str:
        return os.path.join(self.get_resources_folder(), "csv_configs", csv_config)

    def get_signature_file(self, signature_file: str) -> str:
        return os.path.join(self.get_resources_folder(), "signatures", signature_file)

    def get_data_file(self, data_file: str) -> str:
        return os.path.join(self.get_resources_folder(), "data", data_file)


path_utils = _PathUtils()
