import os
import argparse
from prompts import system_prompt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_function import available_functions, call_function

load_dotenv()

api_key = os.environ.get("GEMINI_API_KEY")
if api_key is None:
    raise RuntimeError("Api key not found.")

client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="User prompt")

parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")

args = parser.parse_args()

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]

for _ in range(20):
    response = client.models.generate_content(
        model='gemini-2.5-flash',
        contents =  messages,
        config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
    )

    if response.candidates:
        for candidate in response.candidates:
            messages.append(candidate.content)
    else:
        print(response.text)
        break
    

    if response.usage_metadata is not None:

        if response.function_calls is not None:

            function_results = []

            for function_call in response.function_calls:
                function_call_result = call_function(function_call)
                if not function_call_result.parts:
                    raise Exception("Call_function should have a non-empty .parts list.") 
                if function_call_result.parts[0].function_response is None:
                    raise Exception("Call_function result parts should be a FunctionResponse object") 
                if function_call_result.parts[0].function_response.response is None:
                    raise Exception("Call_function result parts response should not be None") 
                        
                function_results.append(function_call_result.parts[0])

                if args.verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
        else:
            print(response.text)
            break
    else:
        raise RuntimeError("response.usage_metadata is None")
    
    messages.append(
        types.Content(
            role="user",
            parts=function_results
        )
    )