"""
logging.py

This file presents loggers to the user

log_summary is where the standard logs go
log_error is where the errors go

by default the errors are piped to stdout
by default the standard logs are piped to /dev/null

.set_log can be used to change where the logs are saved/piped
.set_log(os.devnull) pipes the logs to /dev/null (i.e. they are suppressed)
.set_log(sys.stdout) pipes the logs to std out (i.e. they are printed to the command line)
.set_log(<filename>) saves the logs to a file named <filename>

These loggers are global singletons, meaning if you set them in one part of the code
they will automatically still be set in a different part of the code.
This is intentional behavior allowing the user to configure the logs at the start of a script
and have them automatically work without passing around a log file.
"""

import os
import sys
from typing import IO


class _Logger:
    def __init__(self, log_handle: None | IO | str = sys.stdout):
        self.log_handle = log_handle

    def set_log(self, log_handle: None | IO | str):
        self.log_handle = log_handle

    def log(self, msg: str):
        if isinstance(self.log_handle, str):
            with open(self.log_handle, "a") as lf:
                print(msg, file=lf)
        else:
            print(msg, file=self.log_handle)


log_summary = _Logger(os.devnull)
log_error = _Logger()
