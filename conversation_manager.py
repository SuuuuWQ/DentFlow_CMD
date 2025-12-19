import json
from llm_client import LLMClient

def parse_english_time_word(time_word):
    """Parse English time words like 'one', 'two', 'three'"""
    time_words = {
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5,
        'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
        'eleven': 11, 'twelve': 12, 'thirteen': 13, 'fourteen': 14, 'fifteen': 15,
        'sixteen': 16, 'seventeen': 17, 'eighteen': 18, 'nineteen': 19, 'twenty': 20,
        'twenty-one': 21, 'twenty-two': 22, 'twenty-three': 23, 'twenty-four': 24
    }

    # If already a number, return directly
    try:
        return int(time_word)
    except ValueError:
        pass

    # Look up time word
    time_word = time_word.lower().strip()
    if time_word in time_words:
        return time_words[time_word]

    # Default return 10
    return 10

class ConversationManager:
    def __init__(self):
        self.llm_client = LLMClient()
        self.appointment_data = {
            "name": None,
            "phone": None,
            "appointment_time": None,
            "doctor": None
        }

        # System prompt
        self.system_prompt = """
        You are a professional dental clinic appointment assistant. Your tasks are:
        1. Have friendly conversations with patients
        2. Collect the following 4 essential pieces of information:
           - Patient name
           - Contact phone number
           - Appointment time (please confirm specific date and time)
           - Doctor's name for the appointment
        3. Handle user modification requests, such as "change name to XXX", "change phone to XXX", etc.
        4. If information is incomplete, remind users to provide missing details

        Please communicate in English with a friendly and professional tone.
        When users want to modify a field, confirm the change and update the corresponding information.
        """

    def start_conversation(self):
        """Start appointment conversation"""
        print("=== Dental Appointment System ===")
        print("Hello! Welcome to the Dental Appointment System.")
        print("I'm your appointment assistant, here to help you book dental services.")
        print("I need to collect some basic information to complete your appointment.")
        print("-" * 40)

    def get_initial_greeting(self):
        """Get initial greeting message"""
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": "Please start the conversation, greet the user and explain what information needs to be collected."}
        ]
        return self.llm_client.chat_completion(messages)

    def process_user_input(self, user_input):
        """Process user input and return response"""
        # Extract appointment information
        extracted_info = self.llm_client.extract_appointment_info(user_input)

        # Handle relative time (important fix)
        if extracted_info.get("appointment_time"):
            new_time = extracted_info["appointment_time"]
            # If new time doesn't have date info, combine with existing date
            if self.appointment_data.get("appointment_time") and new_time:
                from date_parser import EnglishDateParser
                date_parser = EnglishDateParser()

                # Try to parse new time
                parsed_new_time = date_parser.parse_english_date(new_time)

                if not parsed_new_time:  # If new time cannot be parsed (usually missing date)
                    # Extract date part from old time
                    old_time = self.appointment_data["appointment_time"]
                    parsed_old_time = date_parser.parse_english_date(old_time)

                    if parsed_old_time:  # If old time can be parsed
                        # Extract date part
                        date_part = parsed_old_time.split(' ')[0] if ' ' in parsed_old_time else parsed_old_time

                        # Handle relative time expressions
                        if "morning" in new_time or "am" in new_time:
                            time_part = new_time.replace("morning", "").replace("am", "").strip()
                            if time_part == "10":
                                time_part = "10:00"
                            elif time_part.isdigit() and ":" not in time_part:
                                # Handle English time words
                                hour = parse_english_time_word(time_part)
                                time_part = f"{hour:02d}:00"
                            elif ":" in time_part and time_part.count(":") == 1:
                                # Already HH:MM format
                                time_part = time_part.strip()
                        elif "afternoon" in new_time or "pm" in new_time or "evening" in new_time or "night" in new_time:
                            time_part = new_time.replace("afternoon", "").replace("pm", "").replace("evening", "").replace("night", "").strip()
                            if time_part == "10":
                                time_part = "22:00"  # 10 PM
                            elif time_part.isdigit() and ":" not in time_part:
                                # Handle English time words
                                hour = parse_english_time_word(time_part)
                                if hour <= 12:
                                    hour += 12
                                time_part = f"{hour}:00"
                            elif ":" in time_part and time_part.count(":") == 1:
                                # Already HH:MM format, need to convert PM time
                                hour_min = time_part.strip().split(":")
                                hour = int(hour_min[0])
                                if hour <= 12:
                                    hour += 12
                                time_part = f"{hour}:{hour_min[1]}"
                        elif ":" in new_time and new_time.count(":") == 1:
                            # Already HH:MM format
                            time_part = new_time.strip()
                        elif new_time.isdigit():
                            # Handle English time words
                            hour = parse_english_time_word(new_time)
                            time_part = f"{hour:02d}:00"
                        else:
                            time_part = new_time + ":00"

                        # 组合新的时间，确保时间格式为 HH:MM
                        if ":" in time_part:
                            hour_min = time_part.split(":")
                            if len(hour_min) == 2:
                                hour = int(hour_min[0])
                                minute = int(hour_min[1]) if hour_min[1].isdigit() else 0
                                time_part = f"{hour:02d}:{minute:02d}"
                        extracted_info["appointment_time"] = f"{date_part} {time_part}"
                    else:
                        # If old time also cannot be parsed, try to convert relative time to today
                        from datetime import datetime
                        today = datetime.now().strftime("%Y-%m-%d")
                        if new_time.isdigit():
                            time_part = f"{parse_english_time_word(new_time):02d}:00"
                        else:
                            time_part = new_time + ":00"
                        extracted_info["appointment_time"] = f"{today} {time_part}"

        # Update appointment data (only update non-empty fields)
        for key, value in extracted_info.items():
            if value and value != "null":
                self.appointment_data[key] = value

        # Check if information is complete
        if self.is_appointment_complete():
            return "INFO_COMPLETE"

        # Build context
        context = f"""
        Currently collected information:
        - Name: {self.appointment_data['name'] or 'Not provided'}
        - Phone: {self.appointment_data['phone'] or 'Not provided'}
        - Appointment time: {self.appointment_data['appointment_time'] or 'Not provided'}
        - Doctor: {self.appointment_data['doctor'] or 'Not provided'}

        User just said: {user_input}

        Please continue the conversation based on the user's response and collected information.
        Important:
        1. If the user clearly wants to modify some information (e.g., "change time to..."), please confirm the modification
        2. Don't confirm each piece of information the user has provided; directly ask for missing fields
        3. Maintain a friendly and professional tone
        """

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": context}
        ]

        return self.llm_client.chat_completion(messages)

    def is_appointment_complete(self):
        """Check if appointment information is complete"""
        return all([
            self.appointment_data["name"],
            self.appointment_data["phone"],
            self.appointment_data["appointment_time"],
            self.appointment_data["doctor"]
        ])

    def get_appointment_summary(self):
        """Get appointment summary"""
        return f"""
        === Appointment Confirmation ===
        Patient: {self.appointment_data['name']}
        Phone: {self.appointment_data['phone']}
        Appointment Time: {self.appointment_data['appointment_time']}
        Doctor: {self.appointment_data['doctor']}
        =================================
        """

    def get_appointment_data(self):
        """Get appointment data"""
        return self.appointment_data.copy()

    def show_current_info(self):
        """Show currently collected information"""
        return f"""
        Current appointment information:
        - Name: {self.appointment_data['name'] or 'Not provided'}
        - Phone: {self.appointment_data['phone'] or 'Not provided'}
        - Appointment Time: {self.appointment_data['appointment_time'] or 'Not provided'}
        - Doctor: {self.appointment_data['doctor'] or 'Not provided'}
        """