from google import genai
from google.genai import types
import os
import time


# The new Client can automatically pick up GEMINI_API_KEY from your env vars
# Or you can pass it explicitly: client = genai.Client(api_key="YOUR_API_KEY")
# client = genai.Client()
GEMINI_CLIENT = genai.Client(api_key=os.environ.get("GEMINI_API_KEY", "..."))
GEMINI_MODEL_ID = 'gemini-2.5-flash'

async def call_gemini_api(contents: str, system_instruction: str, temperature: float = 0.2):
    start_time = time.perf_counter()
    response = await GEMINI_CLIENT.aio.models.generate_content(
        model=GEMINI_MODEL_ID,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=temperature
        )
    )
    latency_ms = int((time.perf_counter() - start_time) * 1000)
    return {"response": response, "latency": latency_ms}
