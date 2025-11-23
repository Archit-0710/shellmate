# ShellMate

ShellMate is a Python-based Command Line Interface (CLI) that translates natural language requests into executable Linux/Shell commands using the Google Gemini API.

## Development Log

This file tracks the step-by-step implementation of the project.

1.  **Project Setup:**
    *   Created the `shellmate` project directory.
    *   Initialized a Python virtual environment (`.venv`) to isolate dependencies.

2.  **Dependency Installation:**
    *   Installed core Python packages: `typer`, `rich`, `google-generativeai`, and `python-dotenv`.

3.  **Initial File Structure:**
    *   Created `main.py` for the main application logic.
    *   Created `.env` to manage the `GEMINI_API_KEY`.
    *   Created `docs/reference.md` to store detailed architectural and prompt engineering notes.

4.  **CLI Skeleton:**
    *   Implemented a basic CLI structure using `Typer`.
    *   Verified that the CLI can accept and parse multi-word user prompts.

5.  **Gemini API Integration:**
    *   Integrated `google-generativeai` to connect to the Gemini API.
    *   Used `temperature=0` to ensure deterministic command generation.
    *   Successfully used the `gemini-2.5-flash` model to translate natural language prompts into bash commands.

7.  **Command Confirmation:**
    *   Implemented a user confirmation step using `typer.confirm()` before executing any AI-generated command. This ensures explicit user approval, significantly enhancing safety.

8.  **Finalization & Packaging:**
    *   Created `pyproject.toml` for standard Python project packaging.
    *   Configured a console script entry point to allow direct execution of `shellmate` from the terminal.

## Installation

To get ShellMate up and running, follow these steps:

1.  **Clone the Repository (if applicable):**
    ```bash
    # If you have not yet, navigate to your desired parent directory
    # git clone <repository-url>
    # cd shellmate
    ```
    (Assuming you are in the `shellmate` directory created earlier.)

2.  **Activate Virtual Environment:**
    Ensure your virtual environment is activated:
    ```bash
    source .venv/bin/activate
    ```

3.  **Install the Package:**
    Install ShellMate in editable mode:
    ```bash
    pip install -e .
    ```

4.  **Set your Gemini API Key:**
    Edit the `.env` file in the project root and replace `"YOUR_API_KEY_HERE"` with your actual Gemini API key:
    ```
    GEMINI_API_KEY="YOUR_API_KEY_HERE"
    ```

## Usage

Once installed, you can use ShellMate directly from your terminal:

```bash
shellmate generate "your natural language command here"
```

**Examples:**

*   **List all files:**
    ```bash
    shellmate generate "list all files"
    ```

*   **Find text files (excluding virtual environment files):**
    ```bash
    shellmate generate "find all text files"
    ```

*   **Show running processes:**
    ```bash
    shellmate generate "show running processes"
    ```

Remember, ShellMate will always ask for your confirmation before executing any command.
