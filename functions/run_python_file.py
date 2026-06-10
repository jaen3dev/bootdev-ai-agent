import os, subprocess
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Executes a python file in a specified file path inside the working directory and return it's output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to execute it, relative to the working directory",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.STRING,
                ),
                description="A variable and yet optional list of non-keyword arguments to pass to the script",
            ),
        },
        required=["file_path"],
    ),
)

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        wd_fp_commonpath = os.path.commonpath([working_dir_abs, target_file])

        if wd_fp_commonpath != working_dir_abs :
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        
        if not file_path.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        
        command = ["python", target_file]

        if args:
            command.extend(args)

        completed_process_obj = subprocess.run(command, capture_output=True, text=True, cwd=working_dir_abs, timeout=30)
        output_string = ""
        if completed_process_obj.returncode != 0:
            output_string += f"Process exited with code {completed_process_obj.returncode}"
        if not completed_process_obj.stdout and not completed_process_obj.stderr:
            output_string += f"No output produced"
        else:
            if completed_process_obj.stdout:
                output_string += f"\nSTDOUT: {completed_process_obj.stdout}"
            if completed_process_obj.stderr:
                output_string += f"\nSTDERR: {completed_process_obj.stderr}"
        
        return output_string
    
    except Exception as e:
        return f"Error: executing Python file: {e}"
    