from __future__ import annotations

import os
import sys
import types
import unittest.mock as mock

import pytest

# ---------------------------------------------------------------------------
# tkinter stubs (must be installed before importing gui so headless runs work)
# ---------------------------------------------------------------------------

class _BaseWidget:
    def __init__(self, *args, **kwargs):
        pass

    def pack(self, *args, **kwargs):
        return self

    def grid(self, *args, **kwargs):
        return self

    def place(self, *args, **kwargs):
        return self

    def configure(self, *args, **kwargs):
        return self

    config = configure

    def bind(self, *args, **kwargs):
        return self

    def tkraise(self, *args, **kwargs):
        return self

    def grid_rowconfigure(self, *args, **kwargs):
        return self

    def grid_columnconfigure(self, *args, **kwargs):
        return self

    def yview(self, *args, **kwargs):
        return self

    def geometry(self, *args, **kwargs):
        return self

    def mainloop(self, *args, **kwargs):
        return self

    def destroy(self, *args, **kwargs):
        return self


class Tk(_BaseWidget):
    pass


class Frame(_BaseWidget):
    pass


class Canvas(_BaseWidget):
    def create_window(self, *args, **kwargs):
        return self

    def bbox(self, *args, **kwargs):
        return (0, 0, 0, 0)


class Text(_BaseWidget):
    def delete(self, *args, **kwargs):
        return self

    def insert(self, *args, **kwargs):
        return self


class Scrollbar(_BaseWidget):
    def set(self, *args, **kwargs):
        return self


class Label(_BaseWidget):
    pass


class Button(_BaseWidget):
    pass


NORMAL = "normal"
DISABLED = "disabled"
END = "end"
WORD = "word"
LEFT = "left"
RIGHT = "right"
BOTH = "both"
Y = "y"
X = "x"
NW = "nw"
NS = "ns"
NSEW = "nsew"
VERTICAL = "vertical"
HORIZONTAL = "horizontal"

tk_mod = types.ModuleType("tkinter")
for _name in [
    "Tk", "Frame", "Canvas", "Text", "Scrollbar", "Label", "Button",
    "NORMAL", "DISABLED", "END", "WORD", "LEFT", "RIGHT", "BOTH",
    "Y", "X", "NW", "NS", "NSEW", "VERTICAL", "HORIZONTAL",
]:
    setattr(tk_mod, _name, eval(_name))

ttk_mod = types.ModuleType("tkinter.ttk")
ttk_mod.Scrollbar = Scrollbar
ttk_mod.Label = Label
ttk_mod.Button = Button

filedialog_mod = types.ModuleType("tkinter.filedialog")
filedialog_mod.askopenfilename = lambda *a, **k: None

messagebox_mod = types.ModuleType("tkinter.messagebox")
messagebox_mod.showerror = lambda *a, **k: None
messagebox_mod.showinfo = lambda *a, **k: None

simpledialog_mod = types.ModuleType("tkinter.simpledialog")
simpledialog_mod.askstring = lambda *a, **k: None

scrolledtext_mod = types.ModuleType("tkinter.scrolledtext")

sys.modules["tkinter"] = tk_mod
sys.modules["tkinter.ttk"] = ttk_mod
sys.modules["tkinter.filedialog"] = filedialog_mod
sys.modules["tkinter.messagebox"] = messagebox_mod
sys.modules["tkinter.simpledialog"] = simpledialog_mod
sys.modules["tkinter.scrolledtext"] = scrolledtext_mod

import dbimporter as dbi  # noqa: E402  (must import after tkinter stubs)
import gui as dbigui  # noqa: E402  (must import after tkinter stubs)

Application = dbigui.Application
All = dbigui.All
Output = dbigui.Output


def test_application_creates_all_frame():
    # Application should initialise with the "All" frame registered and file_data unset
    app = Application()
    assert All in app.frames
    assert app.frames[All] is not None
    assert app.frames[All].file_data is None
    app.destroy()


def test_show_frame_raises_selected_frame():
    # Application.show_frame should raise the given frame without error
    app = Application()
    app.show_frame(All)
    app.destroy()


def test_output_update_display_text():
    # Output.update_display_text should write text into the disabled text widget
    app = Application()
    output = Output(app, app)
    output.update_display_text("some log text")
    app.destroy()


def test_all_trigger_text_change_updates_output():
    # All.trigger_text_change should forward text to the output box for display
    app = Application()
    all_frame = app.frames[All]
    all_frame.trigger_text_change("changed text")
    app.destroy()


def test_ask_user_returns_simpledialog_result(monkeypatch):
    # All.ask_user should delegate to simpledialog.askstring and return its answer
    app = Application()
    all_frame = app.frames[All]
    monkeypatch.setattr(dbigui.simpledialog, "askstring", lambda *a, **k: "Y")
    result = all_frame.ask_user("question?")
    assert result == "Y"
    app.destroy()


def test_fix_file_with_no_file_shows_error(monkeypatch):
    # fix_file with no file selected should show an error messagebox and return early
    app = Application()
    all_frame = app.frames[All]
    all_frame.file_data = None
    calls = []
    monkeypatch.setattr(dbigui.messagebox, "showerror", lambda *a, **k: calls.append(a))
    all_frame.fix_file()
    assert len(calls) == 1
    assert calls[0][0] == "No file selected"
    app.destroy()


def test_fix_file_success_shows_info(monkeypatch):
    # fix_file success path should call start_fix(gui=True) and show an info messagebox
    app = Application()
    all_frame = app.frames[All]
    mock_check = mock.MagicMock()
    mock_check.start_fix.return_value = True
    mock_check.issues.output_type.new_filename = "output/fixed.xlsx"
    all_frame.file_data = mock_check

    info_calls = []
    monkeypatch.setattr(dbigui.messagebox, "showinfo", lambda *a, **k: info_calls.append(a))

    all_frame.fix_file()

    mock_check.start_fix.assert_called_once_with(
        gui=True, prompt_func=all_frame.ask_user
    )
    assert len(info_calls) == 1
    assert "Fixed file generated" in info_calls[0][1]
    app.destroy()


def test_fix_file_failure_shows_error(monkeypatch):
    # fix_file failure path should show an error messagebox when start_fix returns False
    app = Application()
    all_frame = app.frames[All]
    mock_check = mock.MagicMock()
    mock_check.start_fix.return_value = False
    mock_check.issues.output_type.new_filename = "output/fixed.xlsx"
    all_frame.file_data = mock_check

    error_calls = []
    monkeypatch.setattr(dbigui.messagebox, "showerror", lambda *a, **k: error_calls.append(a))

    all_frame.fix_file()

    assert len(error_calls) == 1
    assert error_calls[0][0] == "Fix failed"
    app.destroy()


def test_open_file_dialogue_sets_file_data(monkeypatch):
    # open_file_dialogue should set file_data from the Check result returned by check_structure
    app = Application()
    all_frame = app.frames[All]

    monkeypatch.setattr(
        dbigui.filedialog, "askopenfilename", lambda *a, **k: "/path/to/file.xlsx"
    )

    mock_check = mock.MagicMock()
    monkeypatch.setattr(dbigui.check_structure, "Check", lambda *a, **k: mock_check)

    all_frame.open_file_dialogue()

    assert all_frame.file_data is mock_check
    app.destroy()
