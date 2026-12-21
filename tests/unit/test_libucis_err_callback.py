"""The UCIS error-handler callback exists only once a library is loaded."""
import subprocess
import sys

from ucis.lib import libucis


def test_import_creates_no_ctypes_callback():
    # A fresh interpreter, so other tests can't have loaded a library
    code = (
        "import gc\n"
        "import ucis.lib.LibFactory, ucis.lib.lib_ucis\n"
        "print(sum(type(o).__name__ == 'CThunkObject' for o in gc.get_objects()))\n"
    )
    out = subprocess.run([sys.executable, "-c", code], check=True,
                         capture_output=True, text=True)
    assert out.stdout.strip() == "0"


def test_load_registers_one_persistent_callback(monkeypatch):
    registered = []

    class Funcs:
        def ucis_RegisterErrorHandler(self, func, userdata):
            registered.append(func)

    monkeypatch.setattr(libucis, "CDLL", lambda lib: object())
    monkeypatch.setattr(libucis, "fspec", {})
    monkeypatch.setattr(libucis, "_funcs", Funcs())
    monkeypatch.setattr(libucis, "_lib", None)
    monkeypatch.setattr(libucis, "ucis_err_func", None)

    libucis.load_ucis_library("libucis.so")
    libucis.load_ucis_library("libucis.so")

    assert isinstance(registered[0], libucis.UCIS_ERR_FUNC_T)
    assert registered[0] is registered[1] is libucis.ucis_err_func
