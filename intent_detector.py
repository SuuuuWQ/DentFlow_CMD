#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from llm_client import LLMClient

class IntentDetector:
    """English Intent Detector - Identifies user intent from conversation"""

    def __init__(self):
        self.llm_client = LLMClient()

        self.system_prompt = """
You are a professional dental appointment assistant intent detector. Your task is to accurately identify user intent based on their input.

Please classify user intent into the following categories:
1. "appointment" - User wants to book/make an appointment
   Keywords: book, appointment, make, schedule, reserve, want to book, need appointment, dental checkup, cleaning, consultation, see dentist, etc.
2. "query" - User wants to query/check appointment information
   Keywords: query, check, find, search, look up, my appointment, appointment info, when, what time, schedule, etc.
3. "modify" - User wants to modify/change appointment information
   Keywords: modify, change, reschedule, adjust, move, change time, different time, change doctor, update, etc.
4. "cancel" - User wants to cancel an appointment
   Keywords: cancel, remove, delete, not going, can't make it, appointment cancellation, etc.
5. "other" - Unrecognizable or uncertain intent

Please return only one word: appointment, query, modify, cancel, or other
Do not add any explanation or additional text.

Examples:
User input: "I want to book tomorrow at 3pm" -> Return: appointment
User input: "Check my appointments" -> Return: query
User input: "I want to change the time" -> Return: modify
User input: "Cancel my appointment" -> Return: cancel
User input: "What's the weather like today" -> Return: other
"""

    def detect_intent(self, user_input):
        """
        Detect user intent

        Args:
            user_input (str): User input text

        Returns:
            str: User intent (appointment/query/modify/cancel/other)
        """
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"User says: {user_input}\nPlease identify the user's intent:"}
        ]

        try:
            response = self.llm_client.chat_completion(messages)
            # Clean response, take first word only
            intent = response.strip().split()[0].lower()

            # Validate returned intent
            valid_intents = ["appointment", "query", "modify", "cancel", "other"]
            if intent in valid_intents:
                return intent
            else:
                return "other"
        except Exception as e:
            print(f"Intent detection error: {e}")
            return "other"

    def get_intent_help_message(self, intent):
        """
        Return help message based on identified intent

        Args:
            intent (str): Identified intent

        Returns:
            str: Help message
        """
        help_messages = {
            "appointment": "Great! I'll help you book a dental appointment. Please tell me your name, phone number, preferred date/time, and doctor.",
            "query": "Sure! I'll help you check your appointment information. You can search by name, phone number, or appointment ID.",
            "modify": "Of course! I'll help you modify your appointment. You can find the appointment to change by name, phone number, or appointment ID.",
            "cancel": "I can help you cancel your appointment. You can find the appointment to cancel by name, phone number, or appointment ID.",
            "other": "Hello! I'm your dental appointment assistant. I can help you book, query, modify, or cancel appointments. How can I assist you today?"
        }

        return help_messages.get(intent, help_messages["other"])