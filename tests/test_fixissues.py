import dbimporter as dbi

testdata = [(10, 10),
            (20, 20),]

errordata = [(1, ValueError),
                ("10", ValueError)]


def test_default_consoleloglevel(monkeypatch):
    # Default console log level should be 0
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert check.console_loglevel == 0

def test_make_newfile(monkeypatch):
    # Check object construction should set console_loglevel to 0 by default
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert check.console_loglevel == 0

