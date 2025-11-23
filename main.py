import os
import typer
import dotenv
import google.generativeai as genai
import subprocess # Added
from typing_extensions import Annotated

# Load environment variables from .env file
dotenv.load_dotenv()

app = typer.Typer(help="ShellMate: Natural Language to Bash Command CLI.")

@app.command()
def generate(
    prompt: Annotated[list[str], typer.Argument(help="The natural language prompt to convert to a bash command.", )],
):
    """
    Generates and executes a bash command from a natural language prompt.
    """
    full_prompt = " ".join(prompt)
    print(f"Received prompt: '{full_prompt}'")

    try:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            print("Error: GEMINI_API_KEY not found. Please set it in your .env file.")
            raise typer.Exit(code=1)

        genai.configure(api_key=api_key)

        # Refined prompt with examples and instructions to ignore dependency directories.
        model_prompt = (
            "You are an expert in Linux/bash commands. "
            "Translate the user's request into a single, concise, and executable bash command that produces user-friendly output. "
            "The command should ignore common dependency directories like `.venv`, `node_modules`, `__pycache__`. "
            "Respond with only the raw command and nothing else.\n\n"
            "---\n"
            "USER: list all files including hidden ones\n"
            "ASSISTANT: ls -a\n"
            "---\n"
            "USER: find all text files in the current directory\n"
            "ASSISTANT: find . -path \"./.venv\" -prune -o -name \"*.txt\" -print\n"
            "---\n"
            "USER: show running processes\n"
            "ASSISTANT: ps aux\n"
            "---\n"
            f"USER: {full_prompt}\n"
            "ASSISTANT:"
        )
        
        model = genai.GenerativeModel('gemini-2.5-flash')
        response = model.generate_content(
            model_prompt,
            generation_config={"temperature": 0.0}
        )

        command = response.text.strip()
        
        print("\n✨ Generated Command:")
        print(command)

        # Ask for confirmation before executing
        typer.confirm("Are you sure you want to execute this command?", abort=True)

        # Execute the command
        print("\n🚀 Executing Command:")
        process = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            check=True
        )
        print("--- Command Output ---")
        print(process.stdout)
        if process.stderr:
            print("--- Command Error (if any) ---")
            print(process.stderr)
        print("----------------------")

    except subprocess.CalledProcessError as e:
        print(f"Command execution failed with exit code {e.returncode}:")
        print("--- Error Output ---")
        print(e.stderr)
        print("--------------------")
        raise typer.Exit(code=e.returncode)
    except Exception as e:
        print(f"An error occurred: {e}")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()


