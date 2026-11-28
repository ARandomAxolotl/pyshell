#!/usr/bin/env python3

from __future__ import annotations

import ast
import code
import os
import sys
import shlex
import subprocess
import traceback
try:
    import readline
except ImportError:
    try:
        import pyreadline3 as readline
    except ImportError:
        readline = None
import atexit
import importlib.util
import shutil
import subprocess
import os
import keyword
import difflib
import code

from pathlib import Path
from typing import Any
from prompt_toolkit.completion import Completer, Completion
from prompt_toolkit.document import Document
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.lexers import PygmentsLexer
from prompt_toolkit.styles import Style
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys
from pygments.lexers import PythonLexer

VERSION = "1.0.0"

# CONFIG_PATH = Path(
#    os.environ.get(
#        "PYSHELL_CONFIG",
#        Path.home() / ".pyshell.py"
#    )
# )

CONFIG_PATH = Path(os.path.abspath(__file__) + "config.py")


# --------------------------------------------------
# autocomplete
# --------------------------------------------------
class PyShellCompleter(Completer):

    def __init__(self, shell):
        self.shell = shell

    def get_completions(self, document, complete_event):

        text = document.text_before_cursor
        prefix = document.get_word_before_cursor()

        candidates = set(self.shell.globals.keys())
        candidates.update(keyword.kwlist)

        # Discover executables in PATH.
        for directory in os.environ.get("PATH", "").split(os.pathsep):
            try:
                for filename in os.listdir(directory):
                    if filename.lower().endswith(
                        tuple(
                            ext.lower()
                            for ext in os.environ.get(
                                "PATHEXT", ".EXE;.CMD;.BAT;.COM"
                            ).split(";")
                        )
                    ):
                        filename = filename.rsplit(".", 1)[0]

                    candidates.add(filename)

            except (OSError, PermissionError):
                continue

        for candidate in sorted(candidates):

            if candidate.startswith(prefix) and candidate != prefix:
                yield Completion(
                    candidate,
                    start_position=-len(prefix)
                )

def suggest_command(name):

    commands = set()

    for directory in os.environ.get("PATH", "").split(os.pathsep):
        try:
            commands.update(os.listdir(directory))
        except OSError:
            continue

    # Windows executable extensions.
    normalized = {
        os.path.splitext(command)[0]
        for command in commands
    }

    matches = difflib.get_close_matches(
        name,
        normalized,
        n=1,
        cutoff=0.65
    )

    if matches:
        return matches[0]

    return None

# --------------------------------------------------
# Exit helper 
# --------------------------------------------------
class ExitHelper:

    def __init__(self, shell):
        self.shell = shell

    def __call__(self, code=0):
        self.shell.running = False
        raise SystemExit(code)

    def __repr__(self):
        return "Use exit() to leave PyShell"

# --------------------------------------------------
# Shell namespace, prob
# --------------------------------------------------
class ShellNamespace(dict):

    def __missing__(self, name):

        executable = shutil.which(name)

        if executable is None:
            raise KeyError(name)

        def command(*args, **kwargs):
            _ =subprocess.run(
                [executable, *map(str, args)],
                **kwargs
            )
            return None

        command.__name__ = name
        return command

# --------------------------------------------------
# Execute stuffs
# --------------------------------------------------



def run_external(self, name, *args):
    """Execute an external executable."""

    executable = self.resolve_command(name)

    if executable is None:
        raise FileNotFoundError(
            f"Command not found: {name}"
        )

    return subprocess.run(
        [executable, *map(str, args)],
        cwd=self.cwd
    )

# --------------------------------------------------
# Default configuration
# --------------------------------------------------

class DefaultConfig:
    PROMPT = ">>> "
    CONTINUATION_PROMPT = "... "
    BANNER = "PyShell 1.0 | Python-powered shell"

    HISTORY = True
    HISTORY_SIZE = 1000

    AUTO_EXECUTE_UNKNOWN = False
    ALLOW_SHELL = True

    STARTUP_COMMANDS = []

    ALIASES = {}

    EXIT_MESSAGE = "Leaving PyShell."

    def on_startup(self, shell):
        pass

    def before_command(self, shell, source):
        pass

    def after_command(self, shell, source, result):
        pass

    def on_error(self, shell, error):
        traceback.print_exception(error)


# --------------------------------------------------
# Shell
# --------------------------------------------------

class PyShell:

    def __init__(self, config=None):

        self.config = config or DefaultConfig()

        self.cwd = Path.cwd()

        self.globals = ShellNamespace({
            "__name__": "__main__",
            "__builtins__": __builtins__,
        })

        self.running = True

        self.console = code.InteractiveConsole(
            self.globals
        )

        self.install_builtins()

    # ----------------------------------------------
    # Environment
    # ----------------------------------------------

    def install_builtins(self):
        self.globals.update({
            "shell": self,
            "bash": self.bash,
            "cd": self.cd,
            "pwd": self.pwd,
            "ls": self.ls,
            "clear": self.clear,

            "exit": ExitHelper(self),
            "quit": ExitHelper(self),

            "config": self.config,
        })

    def bash(self, *args, **kwargs):
        """
        Execute an external program.

        Example:
            bash("echo", "Hello")
            bash("python", "--version")
        """

        if not self.config.ALLOW_SHELL:
            raise PermissionError(
                "External command execution disabled"
            )

        args = [str(arg) for arg in args]

        if not args:
            return None

        return subprocess.run(
            args,
            cwd=self.cwd,
            **kwargs
        )

    def cd(self, path="."):

        target = Path(path).expanduser()

        if not target.is_absolute():
            target = self.cwd / target

        target = target.resolve()

        if not target.is_dir():
            raise NotADirectoryError(target)

        self.cwd = target
        os.chdir(target)

    def pwd(self):
        print(self.cwd)

    def ls(self, path="."):

        target = Path(path)

        if not target.is_absolute():
            target = self.cwd / target

        for item in sorted(
            target.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower())
        ):
            suffix = "/" if item.is_dir() else ""
            print(item.name + suffix)

    def clear(self):

        os.system(
            "cls" if os.name == "nt" else "clear"
        )

    def exit(self, code=0):

        self.running = False
        raise SystemExit(code)

    def resolve_command(self, name):
        """Resolve an executable from PATH."""

        return shutil.which(name)

    # ----------------------------------------------
    # Python evaluation
    # ----------------------------------------------

    def execute(self, source):

        source = source.strip()

        if not source:
            return

        self.config.before_command(self, source)

        try:

            # Execute configured aliases.
            alias = self.config.ALIASES.get(source)

            if alias is not None:
                source = alias

            # Check whether the input is a valid Python
            # expression. Expressions get displayed like
            # the standard Python REPL.
            try:
                tree = ast.parse(source, mode="eval")

                result = eval(
                    compile(tree, "<pyshell>", "eval"),
                    self.globals
                )

                if result is not None:
                    sys.displayhook(result)


            except NameError as error:
                name = error.name

                executable = self.resolve_command(name)

                if executable:
                    tree = ast.parse(source, mode="eval")
                    call = tree.body

                    if isinstance(call, ast.Call) and isinstance(call.func, ast.Name):
                        args = [
                            ast.literal_eval(arg)
                            for arg in call.args
                        ]

                        subprocess.run(
                            [executable, *map(str, args)],
                            cwd=self.cwd
                        )
                    else:
                        raise

                else:
                    suggestion = suggest_command(name)

                    if suggestion:
                        print(f"Did you mean '{suggestion}'?")
                    else:
                        raise

            self.config.after_command(
                self,
                source,
                None
            )

        except SystemExit:
            raise

        except BaseException as error:

            self.config.on_error(
                self,
                error
            )

    # ----------------------------------------------
    # Main loop
    # ----------------------------------------------

    
    def run(self):

        history_file = Path.home() / ".pyshell_history"

        # --------------------------------------
        # Custom Enter behavior
        # Enter submits complete Python code.
        # Incomplete code gets another line.
        # --------------------------------------

        kb = KeyBindings()

        @kb.add(Keys.Enter)
        def enter(event):

            source = event.current_buffer.text

            try:
                compiled = code.compile_command(
                    source,
                    "<pyshell>",
                    "exec"
                )
            except (SyntaxError, OverflowError, ValueError):
                compiled = True

            if compiled is None:
                event.current_buffer.insert_text("\n")
            else:
                event.current_buffer.validate_and_handle()

        # --------------------------------------
        # Prompt session
        # --------------------------------------

        session = PromptSession(
            history=FileHistory(str(history_file)),
            auto_suggest=AutoSuggestFromHistory(),
            completer=PyShellCompleter(self),
            complete_while_typing=True,
            lexer=PygmentsLexer(PythonLexer),
            key_bindings=kb,
            multiline=True,
            enable_history_search=True,
            prompt_continuation=lambda width, line, wrap: "... ",
        )

        print(self.config.BANNER)
    
        self.config.on_startup(self)
    
        for command in self.config.STARTUP_COMMANDS:
            self.execute(command)

        # --------------------------------------
        # Main loop
        # --------------------------------------

        while self.running:

            prompt = self.config.PROMPT.format(
                cwd=self.cwd
            )

            try:
                source = session.prompt(prompt)

                if source.strip():
                    self.execute(source)

            except KeyboardInterrupt:
                print("^C")

            except EOFError:
                print("\nLeaving PyShell.")
                break

            except SystemExit:
                break


# --------------------------------------------------
# Configuration loader
# --------------------------------------------------

def load_config():

    config = DefaultConfig()

    if not CONFIG_PATH.exists():
        return config

    spec = importlib.util.spec_from_file_location(
        "pyshell_config",
        CONFIG_PATH
    )

    module = importlib.util.module_from_spec(spec)

    spec.loader.exec_module(module)

    custom = getattr(module, "Config", None)

    if custom:
        config = custom()

    return config


# --------------------------------------------------
# Entry point
# --------------------------------------------------

def main():

    config = load_config()

    if config.HISTORY:

        history = Path.home() / ".pyshell_history"

        try:
            readline.read_history_file(history)
        except FileNotFoundError:
            pass

        readline.set_history_length(
            config.HISTORY_SIZE
        )

        atexit.register(
            readline.write_history_file,
            history
        )

    PyShell(config).run()


if __name__ == "__main__":
    main()

