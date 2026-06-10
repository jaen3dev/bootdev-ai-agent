import os
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieves the file content, with a cap setted in the MAX_CHARS variable of a specified file of the working directory",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="File path to read the file from, relative to the working directory",
            ),
        },
    ),
)

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        wd_fp_commonpath = os.path.commonpath([working_dir_abs, target_file])

        if wd_fp_commonpath != working_dir_abs :
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
        
        MAX_CHARS = 10000

        try:
            file_content_string = ""
            with open(target_file, "r") as f:
                file_content_string = f.read(MAX_CHARS)
                if f.read(1):
                    file_content_string += f'\n[...File "{file_path}" truncated at {MAX_CHARS} characters]'   
                return file_content_string  
        except Exception as error:
            return f"Error:  {error}"

        
    except Exception as error:
        return f"Error:  {error}"