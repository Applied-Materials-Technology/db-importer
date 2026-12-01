import pytest
import dbimporter as dbi


def test_filename_exists(monkeypatch):
    # Check object should have a filename attribute after construction
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert hasattr(check, "filename")

def test_console_loglevel_exists(monkeypatch):
    # Check object should have a console_loglevel attribute after construction
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert hasattr(check, "console_loglevel")

def test_file_loglevel_exists(monkeypatch):
    # Check object should have a file_loglevel attribute after construction
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert hasattr(check, "file_loglevel")

def test_issues_exists(monkeypatch):
    # Check object should have an issues attribute after construction
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert hasattr(check, "issues")

def test_expected_structure_exists(monkeypatch):
    # Check object should have an expected_json attribute after construction
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert hasattr(check, "expected_json")

#########################################################################################   

testdata = [(10, 10),
            (20, 20),]

errordata = [(1, ValueError),
                ("10", ValueError)]


def test_default_consoleloglevel(monkeypatch):
    # Default console log level should be 0
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert check.console_loglevel == 0

def test_default_fileloglevel(monkeypatch):
    # Default file log level should be 10
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx")
    assert check.file_loglevel == 10

@pytest.mark.parametrize("x ,expected", testdata)
def test_change_consolelogpass(monkeypatch, x, expected):
    # Setting console_loglevel to a valid int should keep that value
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx", console_loglevel = x)
    assert check.console_loglevel == expected

@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize("x ,expected", errordata)
def test_change_consolelogfail(monkeypatch, x, expected):
    # Setting console_loglevel to an invalid value should xfail (defaults instead)
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx", console_loglevel = x)
    assert check.console_loglevel == expected


@pytest.mark.parametrize("x ,expected", testdata)
def test_change_filelogpass(monkeypatch, x, expected):
    # Setting file_loglevel to a valid int should keep that value
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx", file_loglevel = x)
    assert check.file_loglevel == expected

@pytest.mark.xfail(strict=True)
@pytest.mark.parametrize("x ,expected", errordata)
def test_change_filelogfail(monkeypatch, x, expected):
    # Setting file_loglevel to an invalid value should xfail (defaults instead)
    monkeypatch.setattr('builtins.input', lambda _: "N")
    check = dbi.check_structure.Check(filename="src/dbimporter/data/baddata.xlsx", file_loglevel = x)
    assert check.file_loglevel == expected
