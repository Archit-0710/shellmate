# ShellMate Project Reference

## Architecture

ShellMate operates as a pipeline, translating natural language requests into executable bash commands.

1.  **CLI Interface (Input Layer):**
    *   User input via a Python CLI application built with **Typer**.
    *   Captures the natural language request as a command-line argument.

2.  **AI Orchestrator (Business Logic):**
    *   Receives the natural language request from the CLI.
    *   Loads the Gemini API key securely from an environment variable.
    *   Constructs a comprehensive prompt including:
        *   Pre-defined **system prompt** (setting the AI's role and constraints).
        *   **Few-shot examples** (demonstrating expected input/output format).
        *   The user's specific natural language request.
    *   Sends this prompt to the Gemini 1.5 Flash model via the API client.

3.  **API Client (Data Layer):**
    *   Handles all communication with the Google Gemini API using the `google-generativeai` Python library.
    *   Responsible for making the API request and parsing the JSON response to extract the generated bash command.

4.  **Safety & Execution Engine (Output Layer):**
    *   The generated bash command is returned to the Orchestrator.
    *   **Safety Pre-check:** Before execution, the command undergoes a validation process:
        *   **Blocklist Check:** Compares the command against a hardcoded list of unequivocally dangerous commands (e.g., `rm -rf /`). If a match is found, execution is aborted, and a safety warning is issued.
        *   **Risky Command Detection:** Identifies commands containing potentially risky keywords (e.g., `rm`, `mv`, `dd`, `sudo`).
    *   **User Confirmation:** If a command is flagged as "risky," the exact command is displayed to the user, who must explicitly confirm its execution (e.g., by typing 'y').
    *   **Execution:** If deemed safe and confirmed by the user, Python's `subprocess` module executes the command in the shell.
    *   **Output Streaming:** Standard output (`stdout`) and standard error (`stderr`) from the executed command are captured and displayed to the user's terminal.

## Detailed Tech Stack

*   **Language:** Python 3.9+ (Leveraging modern features like type hints).
*   **CLI Framework:** **Typer** for building the command-line interface. It's built on top of `click` and uses `pydantic` for validation, offering a highly developer-friendly experience.
*   **Rich Library:** Integrated with Typer for enhanced terminal output, including:
    *   Syntax highlighting of commands.
    *   Colored text for warnings, errors, and informational messages.
    *   Progress spinners for API calls.
*   **AI Integration:** **`google-generativeai`** Python client library for seamless interaction with the Google Gemini API.
*   **Execution Engine:** Python's built-in **`subprocess`** module for robust execution of shell commands, allowing for control over input, output, and error streams.
*   **Configuration Management:** **`python-dotenv`** to manage environment variables (e.g., `GEMINI_API_KEY`) loaded from a `.env` file, ensuring sensitive information is kept out of source code.
*   **Dependency Management & Packaging:** **`pyproject.toml`** (using `poetry` or `flit` implicitly, or directly `pip` for simple projects) for declaring dependencies and enabling clean installation.

## Core Challenge in Prompt Engineering: Reliability and Safety

The primary challenge lies in making a non-deterministic Large Language Model (LLM) behave as a highly predictable, safe, and precise utility.

1.  **Output Poisoning (Ensuring Pure Command Output):**
    *   **Problem:** LLMs can be verbose, adding conversational filler, explanations, or Markdown code blocks (` ```bash `) around the desired command. This "noise" will cause `subprocess` execution to fail.
    *   **Solution Strategy:** Aggressive instruction in the system prompt to *only* output the raw command: "Respond with only the raw, executable shell command and nothing else. Do not add explanations, conversational text, or code fences." Few-shot examples are critical here to demonstrate the exact expected output format.

2.  **Preventing Catastrophic Actions (Safety Guardrails):**
    *   **Problem:** Without proper safeguards, the LLM could generate highly destructive commands (e.g., `rm -rf /`, `mkfs`, `dd if=/dev/urandom of=/dev/sda`).
    *   **Solution Strategy (Multi-layered):**
        *   **Prompt-level Signaling:** Instruct the LLM *not* to generate destructive commands directly. Instead, ask it to output a specific, machine-parseable signal:
            *   "If a request implies an unequivocally destructive action (e.g., deleting root directories, formatting disks without explicit confirmation), respond with the exact string: `ERROR::DESTRUCTIVE_COMMAND_DETECTED`."
            *   "If the command is moderately risky (e.g., involves `rm` or `mv` on non-root paths without confirmation), respond with the exact string: `WARN::RISKY_COMMAND::` followed by the proposed command."
        *   **Application-level Blocklist:** The Python application maintains a hardcoded blocklist of known dangerous command patterns. Any AI-generated command matching these patterns is immediately rejected by the application.
        *   **User Confirmation for Risky Commands:** For commands flagged by the AI (via `WARN::`) or the application's pattern matching, the full command is displayed to the user, requiring explicit `y` confirmation before execution.

3.  **Idempotency and Consistency:**
    *   **Problem:** LLMs can vary their output even for identical inputs, leading to inconsistent behavior.
    *   **Solution Strategy:**
        *   Set the `temperature` parameter of the Gemini API call to `0`. This minimizes randomness in the model's responses, aiming for deterministic output.
        *   Comprehensive few-shot examples further guide the model towards consistent command generation for common request patterns.