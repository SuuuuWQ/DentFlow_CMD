import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from date_parser import EnglishDateParser

load_dotenv()

class LLMClient:
    def __init__(self):
        self.client = OpenAI(
            api_key=os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("LLM_BASE_URL") or os.getenv("OPENAI_BASE_URL")
        )
        self.model = os.getenv("LLM_MODEL") or os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        self.date_parser = EnglishDateParser()

    def chat_completion(self, messages, model=None):
        """Call LLM for conversation"""
        try:
            response = self.client.chat.completions.create(
                model=model or self.model,
                messages=messages,
                temperature=0.7
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"

    def extract_appointment_info(self, user_input):
        """Extract appointment information from user input"""
        # First let LLM extract basic information
        prompt = f"""
        Please extract the following appointment information from the user's conversation and return in JSON format:
        - name: Patient name
        - phone: Contact phone number
        - appointment_time: Appointment time (keep user's original wording)
        - doctor: Doctor's name for appointment (IMPORTANT: remove any "Dr.", "Dr", "Doctor" prefixes, only return the actual name)

        If information is incomplete, set corresponding fields to null.
        Return only JSON, no additional text.

        Examples:
        - If user says "I want to book with Dr. John Smith", return "doctor": "John Smith"
        - If user says "Dr. Lee is fine", return "doctor": "Lee"
        - If user says "Book with Doctor Johnson", return "doctor": "Johnson"

        User input: {user_input}
        """

        messages = [
            {"role": "system", "content": "You are a professional dental appointment assistant responsible for extracting patient appointment information."},
            {"role": "user", "content": prompt}
        ]

        response = self.chat_completion(messages)
        clean_response = clean_json_prefix(response)

        try:
            # Parse JSON response
            result = json.loads(clean_response)
        except:
            # If parsing fails, return empty dictionary
            result = {}

        # If time was extracted, try to parse and format it
        if result.get("appointment_time"):
            formatted_time = self.date_parser.parse_english_date(result["appointment_time"])
            if formatted_time:
                result["appointment_time"] = formatted_time

        # Clean doctor name by removing prefixes
        if result.get("doctor"):
            result["doctor"] = self._clean_doctor_name(result["doctor"])

        return result

    def _clean_doctor_name(self, doctor_name):
        """Clean doctor name by removing prefixes like 'Dr.', 'Dr', 'Doctor'"""
        if not doctor_name:
            return doctor_name

        name = doctor_name.strip()
        # Remove common prefixes
        prefixes_to_remove = ['Dr. ', 'Dr ', 'Doctor ', 'Dr.', 'Dr', 'Doctor']

        for prefix in prefixes_to_remove:
            if name.startswith(prefix):
                name = name[len(prefix):].strip()
                break

        return name

def clean_json_prefix(text: str) -> str:
    """
    Clean extra 'json' or ```json ``` markers from LLM response,
    return a pure JSON string that can be correctly parsed by json.loads().
    """
    text = text.strip()

    # 处理 ```json ... ```
    if text.startswith("```"):
        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

    # 处理单独一行的 json
    lines = text.splitlines()
    if lines and lines[0].strip().lower() == "json":
        text = "\n".join(lines[1:]).strip()

    return text