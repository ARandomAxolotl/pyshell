
"""
╔══════════════════════════════════════════════════════╗
║                    MIZUKISHELL                       ║
║              Python-powered shell config             ║
╚══════════════════════════════════════════════════════╝

PyShell configuration file.

This file is written entirely in Python.

You can:
    - Change the shell's appearance.
    - Customize the interactive prompt.
    - Configure command history.
    - Configure autocomplete and syntax highlighting.
    - Define aliases.
    - Register startup commands.
    - Create custom commands.
    - Define lifecycle hooks.
    - Import external Python libraries.
    - Access and customize the shell instance.

Location:
    ~/.pyshell.py

IMPORTANT:
    This file is executable Python code.
    Only load configuration files you trust.
"""

# ============================================================
# IMPORTS
# ============================================================

# pathlib provides modern filesystem path handling.
from pathlib import Path

# datetime provides date and time utilities.
from datetime import datetime

# os provides operating system interfaces.
import os

# subprocess allows interaction with external programs.
import subprocess

# sys provides information about the Python interpreter.
import sys


# ============================================================
# MAIN CONFIGURATION CLASS
# ============================================================

class Config:

    # ========================================================
    # 01. GENERAL SETTINGS
    # ========================================================

    # Display name of this PyShell configuration.
    #
    # This can be used in the startup banner, prompt,
    # logs, and other parts of the shell.
    NAME = "MizukiShell"

    # Configuration version.
    #
    # Useful when maintaining multiple configuration
    # versions or writing plugins.
    VERSION = "1.0"

    # Text displayed when PyShell starts.
    #
    # Supports multiline strings, ASCII art, and Unicode.
    # Set to an empty string to disable the banner.
    BANNER = r"""
    __  __ _           _    _     _
   |  \/  (_)         | |  | |   | |
   | \  / |_ _______  | |  | |___| |
   | |\/| | |_  / _ \ | |  | / __| |
   | |  | | |/ /  __/ | |__| \__ \_|
   |_|  |_|_/___\___|  \____/|___(_)

    Python-powered interactive shell
    """

    # Message displayed when the shell exits.
    EXIT_MESSAGE = "Goodbye!"

    # ========================================================
    # 02. PROMPT CONFIGURATION
    # ========================================================

    # Main interactive prompt.
    #
    # Available formatting variables (if supported):
    #
    # {cwd}       Current working directory
    # {name}      Configuration name
    # {version}   PyShell version
    #
    # Example:
    #   ➜  C:\Users\User >>>
    #
    # You can replace this with a callable prompt
    # if your PyShell implementation supports it.
    PROMPT = "➜  {cwd} >>> "

    # Prompt displayed while entering multiline Python code.
    #
    # Example:
    #   >>> def hello():
    #   ...     print("Hello")
    CONTINUATION_PROMPT = "... "

    # ========================================================
    # 03. TERMINAL APPEARANCE
    # ========================================================

    # Enable ANSI terminal colors.
    #
    # Set False if your terminal does not support ANSI.
    ANSI_COLORS = True

    # Enable syntax highlighting.
    #
    # Highlights Python syntax such as:
    #   - Keywords
    #   - Strings
    #   - Numbers
    #   - Comments
    #   - Function definitions
    #   - Operators
    SYNTAX_HIGHLIGHTING = True

    # Syntax highlighting theme.
    #
    # Possible themes depend on the installed highlighter.
    #
    # Examples:
    #   "monokai"
    #   "dracula"
    #   "nord"
    #   "github-dark"
    THEME = "monokai"

    # ========================================================
    # 04. INPUT EDITOR
    # ========================================================

    # Enable command autocomplete.
    #
    # Completion can include:
    #   - Python variables
    #   - Python functions
    #   - Imported modules
    #   - Shell built-ins
    #   - Executables found in PATH
    AUTOCOMPLETE = True

    # Automatically show completion suggestions while typing.
    COMPLETE_WHILE_TYPING = True

    # Enable suggestions based on previous commands.
    #
    # Example:
    #   >>> fastfetch()
    #   >>> fastf
    #        etch()  <- suggested from history
    AUTOSUGGEST = True

    # Enable automatic pairing of brackets and quotes.
    #
    # Examples:
    #   "("  -> "()"
    #   "["  -> "[]"
    #   "{"  -> "{}"
    #   '"'  -> '""'
    AUTO_PAIR = True

    # Enable automatic indentation for multiline Python.
    AUTO_INDENT = True

    # Automatically correct misspelled command names.
    #
    # This should suggest corrections, not execute
    # a different command without confirmation.
    AUTO_CORRECT = True

    # Minimum similarity score for typo suggestions.
    #
    # Range: 0.0 - 1.0
    # Higher values mean stricter matching.
    AUTOCORRECT_THRESHOLD = 0.70

    # ========================================================
    # 05. COMMAND HISTORY
    # ========================================================

    # Enable persistent command history.
    HISTORY = True

    # Maximum number of commands stored in history.
    HISTORY_SIZE = 5000

    # History file location.
    #
    # None means use the shell's default location.
    HISTORY_FILE = Path.home() / ".pyshell_history"

    # Ignore empty commands in history.
    HISTORY_IGNORE_EMPTY = True

    # Ignore commands beginning with a space.
    #
    # Useful for commands containing sensitive information.
    # Note that this is not a security mechanism.
    HISTORY_IGNORE_SPACE = False

    # ========================================================
    # 06. EXECUTION SETTINGS
    # ========================================================

    # Allow execution of external programs.
    #
    # Examples:
    #   fastfetch()
    #   git("status")
    #   python("--version")
    ALLOW_SHELL = True

    # Automatically resolve unknown Python names against PATH.
    #
    # Example:
    #   >>> fastfetch()
    #
    # PyShell checks whether "fastfetch" exists as an
    # executable and, if so, creates a callable wrapper.
    AUTO_EXECUTE_UNKNOWN = True

    # Default working directory.
    #
    # None means use the directory from which PyShell started.
    DEFAULT_DIRECTORY = None

    # Whether external commands inherit the shell's
    # current working directory.
    INHERIT_CWD = True

    # ========================================================
    # 07. PYTHON ENVIRONMENT
    # ========================================================

    # Automatically expose useful modules to the REPL.
    #
    # Example:
    #   >>> datetime.now()
    #
    # Requires the startup hook below to import them
    # into the shell's global namespace.
    AUTO_IMPORTS = {
        "os": os,
        "sys": sys,
        "Path": Path,
        "datetime": datetime,
    }

    # Automatically expose the shell instance.
    #
    # Example:
    #   >>> shell.cwd
    #   >>> shell.clear()
    EXPOSE_SHELL = True

    # ========================================================
    # 08. COMMAND ALIASES
    # ========================================================

    # Shortcuts for frequently used commands.
    #
    # Aliases are Python source strings in this example.
    #
    # Examples:
    #   "ll"     -> ls(".")
    #   "pyver"  -> print(sys.version)
    #
    # The shell must implement alias lookup for these
    # settings to take effect.
    ALIASES = {

        # Directory listing.
        "ll": 'ls(".")',

        # Python interpreter version.
        "pyver": 'print(sys.version)',

        # Go to the user's home directory.
        "home": 'cd(str(Path.home()))',

        # Display the current time.
        "time": 'print(datetime.now().strftime("%H:%M:%S"))',

        # Clear the terminal.
        "cls": "clear()",
    }

    # ========================================================
    # 09. STARTUP COMMANDS
    # ========================================================

    # Python expressions or statements executed when
    # PyShell starts.
    #
    # Commands execute in the shell's global namespace.
    #
    # Keep this list relatively lightweight.
    STARTUP_COMMANDS = [

        'print("Welcome back!")',

        'print("Python:", sys.version.split()[0])',

        'print("Date:", datetime.now().strftime("%Y-%m-%d"))',

    ]

    # ========================================================
    # 10. PLUGIN SETTINGS
    # ========================================================

    # Directory containing external PyShell plugins.
    #
    # Example structure:
    #
    # ~/.pyshell/
    # ├── config.py
    # └── plugins/
    #     ├── git.py
    #     ├── system.py
    #     └── development.py
    #
    # Plugin loading must be implemented by PyShell.
    PLUGIN_DIRECTORY = Path.home() / ".pyshell" / "plugins"

    # Automatically load plugins at startup.
    AUTOLOAD_PLUGINS = True

    # Plugin filenames to load.
    #
    # Empty list means load all supported plugins.
    PLUGINS = []

    # ========================================================
    # 11. STARTUP HOOK
    # ========================================================

    def on_startup(self, shell):

        # This function runs once after the shell starts.
        #
        # 'shell' is the active PyShell instance.

        print(f"Loaded {self.NAME} v{self.VERSION}.")

        # Add configured imports to the REPL namespace.
        shell.globals.update(self.AUTO_IMPORTS)

        # Expose the shell instance to Python code.
        if self.EXPOSE_SHELL:
            shell.globals["shell"] = shell

        # Example:
        #   >>> Path.home()
        #   >>> datetime.now()

    # ========================================================
    # 12. BEFORE COMMAND HOOK
    # ========================================================

    def before_command(self, shell, source):

        # Runs immediately before a command executes.
        #
        # Arguments:
        #   shell  - Current shell instance
        #   source - User-entered source code

        # Display a subtle execution log.
        if source.strip():
            print(f"\033[90m[exec]\033[0m {source}")

        # Example: command logging, auditing, etc.

    # ========================================================
    # 13. AFTER COMMAND HOOK
    # ========================================================

    def after_command(self, shell, source, result):

        # Runs after a command finishes.
        #
        # Arguments:
        #   shell  - Current shell instance
        #   source - Executed source code
        #   result - Command result, if provided

        pass

    # ========================================================
    # 14. ERROR HANDLING
    # ========================================================

    def on_error(self, shell, error):

        # Called when Python or an external command
        # produces an error handled by PyShell.

        print(
            f"\033[91m{type(error).__name__}: "
            f"{error}\033[0m"
        )

        # You could implement custom logging here.

    # ========================================================
    # 15. CUSTOM COMMANDS
    # ========================================================

    # Custom commands are regular Python functions.
    #
    # The shell must explicitly register methods from
    # this configuration class into its namespace.
    #
    # Convention:
    #   First argument: shell
    #   Remaining arguments: command arguments

    def fast(shell, *args):

        # Run Fastfetch.
        #
        # Usage:
        #   >>> fast()
        #   >>> fast("--logo", "none")

        shell.bash("fastfetch", *args)

    def git(shell, *args):

        # Git shortcut.
        #
        # Usage:
        #   >>> git("status")
        #   >>> git("log", "--oneline")

        shell.bash("git", *args)

    def update(shell, *args):

        # Update installed packages through WinGet.
        #
        # Usage:
        #   >>> update()

        shell.bash("winget", "upgrade", "--all")

    def py(shell, *args):

        # Invoke the system Python interpreter.
        #
        # Usage:
        #   >>> py("--version")
        #   >>> py("-m", "pip", "--version")

        shell.bash("python", *args)

    def now(shell, *args):

        # Display the current local time.

        print(datetime.now().strftime("%H:%M:%S"))

    # ========================================================
    # 16. CUSTOM PYTHON FUNCTIONS
    # ========================================================

    def welcome(self, shell):

        # A custom function that can be called from
        # the shell if registered in its namespace.

        print(f"Welcome to {self.NAME}!")

    def system_info(self, shell):

        # Display basic Python and OS information.

        print("Python:", sys.version)
        print("Platform:", sys.platform)
        print("Working directory:", shell.cwd)

    # ========================================================
    # 17. EXIT HOOK
    # ========================================================

    def on_exit(self, shell):

        # Called when PyShell shuts down normally.

        print("Session ended.")
        print(f"Thanks for using {self.NAME}.")

    # ========================================================
    # END OF CONFIGURATION
    # ========================================================

