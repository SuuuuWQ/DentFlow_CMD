#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from conversation_manager import ConversationManager
from appointment_manager import AppointmentManager
from intent_detector import IntentDetector

def main():
    print("Dental appointment system starting...")

    # Initialize components
    conversation = ConversationManager()
    appointment_manager = AppointmentManager()
    intent_detector = IntentDetector()

    # Display welcome message
    display_main_menu()

    # Smart conversation loop
    while True:
        try:
            # Get user input
            user_input = input("\nYou: ").strip()

            # Check exit conditions
            if user_input.lower() in ['exit', 'quit', 'bye', 'goodbye', 'end', 'stop', 'q']:
                print("Assistant: Thank you for using, goodbye! Wish you good dental health!")
                break

            # Recognize user intent
            intent = intent_detector.detect_intent(user_input)

            # Route to different functions based on intent
            if intent == "appointment":
                print(f"\nAssistant: {intent_detector.get_intent_help_message(intent)}")
                handle_appointment_conversation(conversation, appointment_manager, user_input)
            elif intent == "query":
                print(f"\nAssistant: {intent_detector.get_intent_help_message(intent)}")
                handle_query_conversation(appointment_manager, user_input)
            elif intent == "modify":
                print(f"\nAssistant: {intent_detector.get_intent_help_message(intent)}")
                handle_modify_conversation(appointment_manager, user_input)
            elif intent == "cancel":
                print(f"\nAssistant: {intent_detector.get_intent_help_message(intent)}")
                handle_cancel_conversation(appointment_manager, user_input)
            else:
                # Unrecognizable intent, return generic response
                print(f"\nAssistant: {intent_detector.get_intent_help_message('other')}")

        except KeyboardInterrupt:
            print("\n\nAssistant: Conversation interrupted, thank you for using! Wish you good dental health!")
            break
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def handle_appointment_conversation(conversation, appointment_manager, user_input):
    """Handle appointment booking conversation flow"""
    print("\n" + "="*50)
    print("Appointment Booking Mode")
    print("=" * 50)

    # Try to extract appointment information from user input first
    response = conversation.process_user_input(user_input)

    if response == "INFO_COMPLETE" or conversation.is_appointment_complete():
        # Display appointment summary and confirm
        summary = conversation.get_appointment_summary()
        print(f"\nAssistant: {summary}")
        confirm = input("Please confirm the above information is correct? (y/n): ").strip().lower()

        if confirm in ['y', 'yes', 'ok', 'correct', 'right']:
            # Get appointment data and check time conflicts
            appointment_data = conversation.get_appointment_data()

            # Check time availability
            print("\n[Checking] Checking doctor availability...")
            is_available, availability_message = appointment_manager.check_availability(
                appointment_data['doctor'],
                appointment_data['appointment_time']
            )

            if not is_available:
                print(f"\n[Failed] Appointment failed: {availability_message}")
                print("\nAssistant: Please select another appointment time, or enter other information to modify.")

                # Show available time slots for the doctor on that day
                try:
                    from date_parser import EnglishDateParser
                    date_parser = EnglishDateParser()
                    parsed_date = date_parser.parse_english_date(appointment_data['appointment_time'])
                    if parsed_date:
                        date_only = parsed_date.split(' ')[0]  # Get YYYY-MM-DD part
                        available_times = appointment_manager.get_available_times(appointment_data['doctor'], date_only)
                        if available_times:
                            # Separate morning and afternoon slots
                            morning_slots = []
                            afternoon_slots = []

                            for time_slot in available_times:
                                hour = int(time_slot.split(':')[0])
                                if hour < 12:
                                    morning_slots.append(time_slot)
                                else:
                                    afternoon_slots.append(time_slot)

                            print(f"\nAvailable time slots for Dr. {clean_doctor_name(appointment_data['doctor'])} on {date_only}:")
                            if morning_slots:
                                print(f"  Morning: {', '.join(morning_slots)}")
                            if afternoon_slots:
                                print(f"  Afternoon: {', '.join(afternoon_slots)}")
                        else:
                            print(f"\nDr. {clean_doctor_name(appointment_data['doctor'])} has no available time slots on {date_only}")
                except Exception as e:
                    print(f"\nUnable to fetch available time slots: {e}")

                # Continue conversation to let user modify information
                continue_appointment_conversation(conversation, appointment_manager)
                return

            # Time available, save appointment
            result = appointment_manager.add_appointment(appointment_data)

            if result:
                print(f"\n[Success] Appointment booked successfully!")
                print(f"Your appointment ID is: {result['appointment_id']}")
                print("Please arrive at the clinic on time. Contact us if you need any changes.")

                # Ask if user wants to book for someone else
                ask_book_for_others(conversation, appointment_manager)
            else:
                print("\n[Failed] Failed to save appointment, please try again.")
                continue_appointment_conversation(conversation, appointment_manager)
        else:
            print("\nAssistant: Okay, please tell me what information needs to be modified.")
            continue_appointment_conversation(conversation, appointment_manager)
    else:
        # Display assistant response and continue conversation
        print(f"\nAssistant: {response}")
        continue_appointment_conversation(conversation, appointment_manager)

def continue_appointment_conversation(conversation, appointment_manager):
    """Continue appointment booking conversation flow"""
    while True:
        try:
            user_input = input("\nYou: ").strip()

            # Check exit conditions
            if user_input.lower() in ['exit', 'quit', 'cancel', 'stop booking', 'q']:
                print("Assistant: Appointment cancelled, returning to main conversation")
                return

            # Process user input
            response = conversation.process_user_input(user_input)

            # Check if all information collected
            if response == "INFO_COMPLETE" or conversation.is_appointment_complete():
                print("\n" + "="*50)
                print("[Complete] Information collection finished!")

                # Display appointment summary
                summary = conversation.get_appointment_summary()
                print(f"Assistant: {summary}")

                # Confirm appointment
                confirm = input("Please confirm the above information is correct? (y/n): ").strip().lower()

                if confirm in ['y', 'yes', 'ok', 'correct', 'right']:
                    # Get appointment data and check time conflicts
                    appointment_data = conversation.get_appointment_data()

                    # Check time availability
                    print("\n[Checking] Checking doctor availability...")
                    is_available, availability_message = appointment_manager.check_availability(
                        appointment_data['doctor'],
                        appointment_data['appointment_time']
                    )

                    if not is_available:
                        print(f"\n[Failed] Appointment failed: {availability_message}")
                        print("\nAssistant: Please select another appointment time, or enter other information to modify.")

                        # Show available time slots for the doctor on that day
                        try:
                            from date_parser import EnglishDateParser
                            date_parser = EnglishDateParser()
                            parsed_date = date_parser.parse_english_date(appointment_data['appointment_time'])
                            if parsed_date:
                                date_only = parsed_date.split(' ')[0]  # Get YYYY-MM-DD part
                                available_times = appointment_manager.get_available_times(appointment_data['doctor'], date_only)
                                if available_times:
                                    # Separate morning and afternoon slots
                                    morning_slots = []
                                    afternoon_slots = []

                                    for time_slot in available_times:
                                        hour = int(time_slot.split(':')[0])
                                        if hour < 12:
                                            morning_slots.append(time_slot)
                                        else:
                                            afternoon_slots.append(time_slot)

                                    print(f"\nAvailable time slots for Dr. {clean_doctor_name(appointment_data['doctor'])} on {date_only}:")
                                    if morning_slots:
                                        print(f"  Morning: {', '.join(morning_slots)}")
                                    if afternoon_slots:
                                        print(f"  Afternoon: {', '.join(afternoon_slots)}")
                                else:
                                    print(f"\nDr. {clean_doctor_name(appointment_data['doctor'])} has no available time slots on {date_only}")
                        except Exception as e:
                            print(f"\nUnable to fetch available time slots: {e}")

                        continue

                    # Time available, save appointment
                    result = appointment_manager.add_appointment(appointment_data)

                    if result:
                        print(f"\n[Success] Appointment booked successfully!")
                        print(f"Your appointment ID is: {result['appointment_id']}")
                        print("Please arrive at the clinic on time. Contact us if you need any changes.")

                        # Ask if user wants to book for someone else
                        ask_book_for_others(conversation, appointment_manager)
                        return
                    else:
                        print("\n[Failed] Failed to save appointment, please try again.")
                        continue
                elif confirm in ['n', 'no', 'wrong', 'incorrect', 'modify', 'change']:
                    print("\nAssistant: Okay, please tell me what information needs to be modified.")
                    continue
                else:
                    print("Assistant: I didn't understand your response, please say 'correct' or 'incorrect'")
                    continue
            else:
                # Normal conversation, display assistant response
                print(f"\nAssistant: {response}")

        except KeyboardInterrupt:
            print("\n\nAssistant: Appointment cancelled, returning to main conversation")
            return
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def handle_query_conversation(appointment_manager, user_input):
    """Handle appointment query conversation flow"""
    print("\n" + "="*50)
    print("Appointment Query Mode")
    print("=" * 50)

    # Try to parse information from user input first
    result = try_parse_and_execute_query(appointment_manager, user_input)
    if result == 'success':
        # Successfully parsed and executed query, ask if user wants to continue
        if ask_continue_query():
            # If user wants to continue, continue to query loop
            pass
        else:
            return  # Return to main menu

    # If initial input doesn't have enough information, prompt user
    print(f"Assistant: Please tell me how you want to query?\n- Name query (e.g., query John's appointment)\n- Phone query (e.g., query 123-456-7890)\n- Appointment ID query (e.g., query A121510)")

    while True:
        try:
            query_input = input("\nYou: ").strip()

            # Check exit conditions
            if query_input.lower() in ['exit', 'quit', 'back', 'stop query']:
                print("Assistant: Query cancelled, returning to main conversation")
                display_main_menu()
                return

            # Try to parse and execute query
            result = try_parse_and_execute_query(appointment_manager, query_input)
            if result == 'success':
                # Query executed successfully, ask if user wants to continue
                if ask_continue_query():
                    print(f"Assistant: Please tell me how you want to query?\n- Name query (e.g., query John's appointment)\n- Phone query (e.g., query 123-456-7890)\n- Appointment ID query (e.g., query A121510)")
                    continue  # Continue querying
                else:
                    return  # Return to main menu
            else:
                print("Assistant: I didn't understand your query method, please clarify if you want to query by name, phone, or appointment ID")
                continue

        except KeyboardInterrupt:
            print("\n\nAssistant: Query cancelled, returning to main conversation")
            display_main_menu()
            return
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def try_parse_and_execute_query(appointment_manager, user_input):
    """Try to parse user input and execute query, return True on success, False on failure"""
    try:
        from llm_client import LLMClient
        llm_client = LLMClient()

        parse_prompt = f"""
Please analyze user input and identify query type and extract corresponding information.

User input: {user_input}

Please identify query type:
- name: If user wants to query someone's appointment (e.g., query John's appointment, find Mary's appointment, etc.)
- phone: If user provides phone number to query
- id: If user provides appointment ID to query
- other: Unrecognizable case

Return JSON format:
{{
    "query_type": "name|phone|id|other",
    "name": "Extracted full name (only when query_type is name)",
    "phone": "Extracted phone number (only when query_type is phone)",
    "appointment_id": "Extracted appointment ID (only when query_type is id)"
}}

Note: Only return JSON, no other text.
"""

        parse_messages = [{"role": "user", "content": parse_prompt}]
        parse_result = llm_client.chat_completion(parse_messages)

        # Clean JSON response format
        from llm_client import clean_json_prefix
        clean_result = clean_json_prefix(parse_result)

        import json
        try:
            query_info = json.loads(clean_result)
            query_type = query_info.get('query_type', 'other')
        except json.JSONDecodeError:
            return False

        if query_type == 'name':
            name = query_info.get('name', '').strip()
            if name:
                appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)
                display_query_results(appointments_by_name, f"Name for '{name}'")
                return 'success'

        elif query_type == 'phone':
            phone = query_info.get('phone', '').strip()
            if phone:
                appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)
                display_query_results(appointments_by_phone, f"Phone for '{phone}'")
                return 'success'

        elif query_type == 'id':
            appointment_id = query_info.get('appointment_id', '').strip().upper()
            if appointment_id:
                appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
                if appointment:
                    display_query_results([appointment], f"Appointment ID for '{appointment_id}'")
                    return 'success'
                else:
                    print(f"Assistant: Appointment not found for Appointment ID '{appointment_id}'")
                    return 'success'

        return False  # Unrecognizable or incomplete information

    except json.JSONDecodeError:
        return False
    except Exception as e:
        print(f"Error parsing query information: {e}")
        return False

def display_query_results(appointments, description):
    """Display query results"""
    if not appointments:
        print(f"Assistant: No appointment records found for {description}")
        return

    if len(appointments) == 1:
        print(f"Assistant: Found 1 appointment record for {description}:")
    else:
        print(f"Assistant: Found {len(appointments)} appointment records for {description}:")

    for apt in appointments:
        print("-" * 40)
        print(f"Appointment ID: {apt['appointment_id']}")
        print(f"Doctor: {apt['doctor']}")
        print(f"Time: {apt['appointment_time']}")
        print(f"Name: {apt['name']}")
        print(f"Phone: {apt['phone'] or 'Not recorded'}")

    print()  # Add spacing

def handle_modify_conversation(appointment_manager, user_input):
    """Handle appointment modification conversation flow"""
    print("\n" + "="*50)
    print("Appointment modification mode")
    print("=" * 50)

    # First try to parse information from user input
    selected_appointment = try_parse_and_select_appointment(appointment_manager, user_input)
    if selected_appointment:
        # Successfully parsed appointment, start modification details
        modify_appointment_details_conversation(appointment_manager, selected_appointment)
        return

    # If initial input doesn't have enough information, prompt user
    print(f"Assistant: Please tell me which appointment you want to modify. You can find it by:\n- Name (e.g., modify John's appointment)\n- Phone (e.g., modify appointment for 138****1234)\n- Appointment ID (e.g., modify A121510)")

    while True:
        try:
            modify_input = input("\nYou: ").strip()

            # Check exit conditions
            if modify_input.lower() in ['exit', 'quit', 'return', 'q', 'cancel', 'no modify']:
                print("Assistant: Modification cancelled, returning to main conversation")
                return

            # Try to parse and select appointment
            selected_appointment = try_parse_and_select_appointment(appointment_manager, modify_input)
            if selected_appointment:
                # Start modifying appointment details
                modify_appointment_details_conversation(appointment_manager, selected_appointment)
                return  # Modification complete, return to main conversation
            else:
                print("Assistant: I didn't understand your query method. Please clarify if you want to find the appointment by Name, Phone, or Appointment ID")
                continue

        except KeyboardInterrupt:
            print("\n\nAssistant: Modification cancelled, returning to main menu")
            display_main_menu()
            return
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def try_parse_and_select_appointment(appointment_manager, user_input):
    """Try to parse user input and select appointment, return appointment object on success, None on failure"""
    try:
        from llm_client import LLMClient
        llm_client = LLMClient()

        parse_prompt = f"""
Please analyze user input, identify the appointment information to be modified.

User input: {user_input}

Please identify query type:
- name: If user wants to modify someone's appointment (e.g., modify John's appointment, change Mary's appointment)
- phone: If user provides phone number to find appointment to modify
- id: If user provides appointment ID to modify
- other: Unrecognizable case

Return JSON format:
{{
    "query_type": "name|phone|id|other",
    "name": "Extracted complete name (only when query_type is name)",
    "phone": "Extracted phone number (only when query_type is phone)",
    "appointment_id": "Extracted appointment ID (only when query_type is id)"
}}

Note: Only return JSON, no other text.
"""

        parse_messages = [{"role": "user", "content": parse_prompt}]
        parse_result = llm_client.chat_completion(parse_messages)

        # Clean JSON response format
        from llm_client import clean_json_prefix
        clean_result = clean_json_prefix(parse_result)

        import json
        query_info = json.loads(clean_result)
        query_type = query_info.get('query_type', 'other')

        if query_type == 'name':
            name = query_info.get('name', '').strip()
            if name:
                appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)
                if appointments_by_name:
                    return select_appointment_from_list(appointments_by_name, f"Name for '{name}'")
                else:
                    print(f"Assistant: No appointment records found for name '{name}'")
                    return None

        elif query_type == 'phone':
            phone = query_info.get('phone', '').strip()
            if phone:
                appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)
                if appointments_by_phone:
                    return select_appointment_from_list(appointments_by_phone, f"Phone for '{phone}'")
                else:
                    print(f"Assistant: No appointment records found for phone '{phone}'")
                    return None

        elif query_type == 'id':
            appointment_id = query_info.get('appointment_id', '').strip().upper()
            if appointment_id:
                appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
                if appointment:
                    return appointment
                else:
                    print(f"Assistant: Appointment not found for Appointment ID '{appointment_id}'")
                    return None

        return None  # Unrecognizable or incomplete information

    except json.JSONDecodeError:
        return None
    except Exception:
        return None

def select_appointment_from_list(appointments, description):
    """Select an appointment from appointment list"""
    if len(appointments) == 1:
        print(f"Assistant: Found 1 appointment record for {description}:")
    else:
        print(f"Assistant: Found {len(appointments)} appointment records for {description}, please select which one to modify:")

    for i, apt in enumerate(appointments, 1):
        print(f"{i}. Appointment ID: {apt['appointment_id']}")
        print(f"   Doctor: {apt['doctor']}")
        print(f"   Time: {apt['appointment_time']}")
        print(f"   Name: {apt['name']}")
        print("-" * 30)

    if len(appointments) == 1:
        choice = "1"
    else:
        choice = input("Please enter the appointment number to modify: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(appointments):
        return appointments[int(choice) - 1]
    else:
        print("Invalid selection")
        return None

def modify_appointment_details_conversation(appointment_manager, appointment):
    """Interactive modification of appointment details"""
    print(f"\nAssistant: Current appointment information:")
    print(f"Appointment ID: {appointment['appointment_id']}")
    print(f"Doctor: {appointment['doctor']}")
    print(f"Time: {appointment['appointment_time']}")
    print(f"Name: {appointment['name']}")
    print(f"Phone: {appointment['phone']}")
    print("-" * 30)

    while True:
        print("\nAssistant: Please tell me what you want to modify?")
        print("- You can say: 'change time to tomorrow 3pm'")
        print("- You can say: 'change doctor to Dr. Wang'")
        print("- You can say: 'return' or 'exit'")

        try:
            modify_input = input("\nYou: ").strip()

            if modify_input.lower() in ['return', 'exit', 'quit', 'q', 'cancel', 'no modify']:
                print("Assistant: Modification cancelled, returning to main menu")
                display_main_menu()
                return

            # Use LLM to parse modification intent
            from llm_client import LLMClient
            llm_client = LLMClient()

            parse_prompt = f"""
Please parse modification intent from user input:
User input: {modify_input}
Current appointment info: Doctor={appointment['doctor']}, Time={appointment['appointment_time']}

Please identify modification type and extract information, return JSON format:
{{
    "modify_type": "time|doctor|other",
    "new_time": "If modifying time, parsed new time (format: YYYY-MM-DD HH:MM)",
    "new_doctor": "If modifying doctor, new doctor name (IMPORTANT: remove any 'Dr.', 'Dr', 'Doctor' prefixes)"
}}

Examples:
- If user says "change doctor to Dr. Wang", return {{"modify_type": "doctor", "new_doctor": "Wang"}}
- If user says "change time to tomorrow 3pm", return {{"modify_type": "time", "new_time": "2024-12-19 15:00"}}
- If user says "modify doctor to Dr. Johnson", return {{"modify_type": "doctor", "new_doctor": "Johnson"}}

If modification type cannot be recognized, set modify_type to "other".
IMPORTANT: Return only JSON format, no additional text.
"""

            parse_messages = [{"role": "user", "content": parse_prompt}]
            parse_result = llm_client.chat_completion(parse_messages)

            try:
                import json
                from llm_client import clean_json_prefix
                clean_result = clean_json_prefix(parse_result)
                modify_info = json.loads(clean_result)
                modify_type = modify_info.get('modify_type', 'other')

                if modify_type == 'time':
                    new_time = modify_info.get('new_time', '').strip()
                    if new_time:
                        success, result = appointment_manager.modify_appointment(
                            appointment['appointment_id'],
                            new_time=new_time
                        )

                        if success:
                            print(f"✅ {result}")
                            # Update local appointment information
                            appointment = appointment_manager.find_appointment_from_csv_by_id(appointment['appointment_id'])
                            # Display updated appointment details
                            display_single_appointment(appointment, "Updated Appointment Details")
                            # Ask if user wants to continue modifying
                            if not ask_continue_modification():
                                return  # Return to main menu
                            else:
                                break  # Continue the modification loop
                        else:
                            print(f"❌ {result}")
                    else:
                        print("Assistant: I didn't recognize the new time, please clarify what time you want to change to")
                        continue

                elif modify_type == 'doctor':
                    new_doctor = clean_doctor_name(modify_info.get('new_doctor', '').strip())
                    if new_doctor:
                        success, result = appointment_manager.modify_appointment(
                            appointment['appointment_id'],
                            new_doctor=new_doctor
                        )

                        if success:
                            print(f"✅ {result}")
                            # Update local appointment information
                            appointment = appointment_manager.find_appointment_from_csv_by_id(appointment['appointment_id'])
                            # Display updated appointment details
                            display_single_appointment(appointment, "Updated Appointment Details")
                            # Ask if user wants to continue modifying
                            if not ask_continue_modification():
                                return  # Return to main menu
                            else:
                                break  # Continue the modification loop
                        else:
                            print(f"❌ {result}")
                    else:
                        print("Assistant: I didn't recognize the new doctor name, please clarify which doctor you want to change to")
                        continue

                else:
                    print("Assistant: I didn't understand your modification request, please clarify if you want to modify time or doctor")
                    continue

            except json.JSONDecodeError:
                print("Assistant: Failed to parse modification information, please try again")
                continue

        except KeyboardInterrupt:
            print("\n\nAssistant: Modification cancelled, returning to main menu")
            display_main_menu()
            return
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def handle_cancel_conversation(appointment_manager, user_input):
    """Handle appointment cancellation conversation flow"""
    print("\n" + "="*50)
    print("Appointment cancellation mode")
    print("=" * 50)

    # First try to parse information from user input
    selected_appointment = try_parse_and_select_appointment_to_cancel(appointment_manager, user_input)
    if selected_appointment:
        # Successfully parsed appointment, confirm and cancel
        if confirm_and_cancel_appointment(appointment_manager, selected_appointment):
            print("Assistant: Cancellation completed successfully.")
            # Ask if user wants to continue canceling
            if not ask_continue_cancellation():
                return  # Return to main menu
            else:
                # Continue to the cancel loop
                pass  # Fall through to the while loop

    # If initial input doesn't have enough information, prompt user
    print(f"Assistant: Please tell me which appointment you want to cancel. You can find it by:\n- Name (e.g., cancel John's appointment)\n- Phone (e.g., cancel appointment for 138****1234)\n- Appointment ID (e.g., cancel A121510)")

    while True:
        try:
            cancel_input = input("\nYou: ").strip()

            # Check exit conditions
            if cancel_input.lower() in ['exit', 'quit', 'return', 'q', 'cancel', 'no cancel']:
                print("Assistant: Cancellation cancelled, returning to main menu")
                display_main_menu()
                return

            # Try to parse and select appointment
            selected_appointment = try_parse_and_select_appointment_to_cancel(appointment_manager, cancel_input)
            if selected_appointment:
                # Confirm and cancel appointment
                if confirm_and_cancel_appointment(appointment_manager, selected_appointment):
                    print("Assistant: Cancellation completed successfully.")
                    # Ask if user wants to continue canceling
                    if not ask_continue_cancellation():
                        return  # Return to main menu
                    else:
                        print(f"Assistant: Please tell me which appointment you want to cancel. You can find it by:\n- Name (e.g., cancel John's appointment)\n- Phone (e.g., cancel appointment for 138****1234)\n- Appointment ID (e.g., cancel A121510)")
                        continue  # Continue canceling other appointments
                else:
                    continue  # User cancelled operation, continue loop
            else:
                print("Assistant: I didn't understand your query method. Please clarify if you want to find the appointment by Name, Phone, or Appointment ID")
                continue

        except KeyboardInterrupt:
            print("\n\nAssistant: Cancellation cancelled, returning to main menu")
            display_main_menu()
            return
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def try_parse_and_select_appointment_to_cancel(appointment_manager, user_input):
    """Try to parse user input and select appointment to cancel, return appointment object on success, None on failure"""
    try:
        from llm_client import LLMClient
        llm_client = LLMClient()

        parse_prompt = f"""
Please analyze user input, identify the appointment information to cancel.

User input: {user_input}

Please identify query type:
- name: If user wants to cancel someone's appointment (e.g., cancel John's appointment, delete Mary's appointment)
- phone: If user provides phone number to find appointment to cancel
- id: If user provides appointment ID to cancel
- other: Unrecognizable case

Return JSON format:
{{
    "query_type": "name|phone|id|other",
    "name": "Extracted complete name (only when query_type is name)",
    "phone": "Extracted phone number (only when query_type is phone)",
    "appointment_id": "Extracted appointment ID (only when query_type is id)"
}}

Note: Only return JSON, no other text.
"""

        parse_messages = [{"role": "user", "content": parse_prompt}]
        parse_result = llm_client.chat_completion(parse_messages)

        # Clean JSON response format
        from llm_client import clean_json_prefix
        clean_result = clean_json_prefix(parse_result)

        import json
        query_info = json.loads(clean_result)
        query_type = query_info.get('query_type', 'other')

        if query_type == 'name':
            name = query_info.get('name', '').strip()
            if name:
                appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)
                if appointments_by_name:
                    return select_appointment_to_cancel(appointments_by_name, f"Name for '{name}'")
                else:
                    print(f"Assistant: No appointment records found for name '{name}'")
                    return None

        elif query_type == 'phone':
            phone = query_info.get('phone', '').strip()
            if phone:
                appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)
                if appointments_by_phone:
                    return select_appointment_to_cancel(appointments_by_phone, f"Phone for '{phone}'")
                else:
                    print(f"Assistant: No appointment records found for phone '{phone}'")
                    return None

        elif query_type == 'id':
            appointment_id = query_info.get('appointment_id', '').strip().upper()
            if appointment_id:
                appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
                if appointment:
                    return appointment
                else:
                    print(f"Assistant: Appointment not found for Appointment ID '{appointment_id}'")
                    return None

        return None  # Unrecognizable or incomplete information

    except json.JSONDecodeError:
        return None
    except Exception:
        return None

def confirm_and_cancel_appointment(appointment_manager, selected_appointment):
    """Confirm and cancel appointment, return True on success, False if user cancels"""
    # Confirm and cancel appointment
    print(f"\nAssistant: Are you sure you want to cancel the following appointment?")
    print(f"Appointment ID: {selected_appointment['appointment_id']}")
    print(f"Doctor: {selected_appointment['doctor']}")
    print(f"Time: {selected_appointment['appointment_time']}")
    print(f"Name: {selected_appointment['name']}")

    confirm = input("Confirm cancellation? (y/n): ").strip().lower()
    if confirm in ['y', 'yes']:
        success, result = appointment_manager.doctor_manager.cancel_appointment(
            selected_appointment['doctor'],
            selected_appointment['appointment_time']
        )

        if success:
            print(f"✅ CancelAppointment：{selected_appointment['name']} - {selected_appointment['appointment_time']}")
            appointment_manager.delete_appointment_by_appointment_id(selected_appointment['appointment_id'])
            return True
        else:
            print(f"❌ Cancellation failed: {result}")
            return True  # Return to main conversation even if failed, as it's a system issue
    else:
        print("Assistant: Cancellation operation aborted")
        return False  # User cancelled operation, don't return to main conversation

def select_appointment_to_cancel(appointments, description):
    """Select appointment to cancel from appointment list"""
    if len(appointments) == 1:
        print(f"Assistant: Found 1 appointment record for {description}:")
    else:
        print(f"Assistant: Found {len(appointments)} appointment records for {description}, please select which one to cancel:")

    for i, apt in enumerate(appointments, 1):
        print(f"{i}. Appointment ID: {apt['appointment_id']}")
        print(f"   Doctor: {apt['doctor']}")
        print(f"   Time: {apt['appointment_time']}")
        print(f"   Name: {apt['name']}")
        print("-" * 30)

    if len(appointments) == 1:
        choice = "1"
    else:
        choice = input("Please enter the appointment number to cancel: ").strip()

    if choice.isdigit() and 1 <= int(choice) <= len(appointments):
        return appointments[int(choice) - 1]
    else:
        print("Invalid selection")
        return None

def handle_new_appointment(conversation, appointment_manager):
    """处理新appointment流程"""
    print("\n" + "="*50)
    print("进入appointment挂号模式")
    greeting = conversation.get_initial_greeting()
    print(f"助手：{greeting}")
    print("\n您可以输入 '退出' 或 'quit' 来结束对话")
    print("=" * 50)

    # appointment对话循环
    while True:
        try:
            # 获取用户输入
            user_input = input("\nYou: ").strip()

            # Check exit conditions
            if user_input.lower() in ['退出', 'quit', 'exit', 'q']:
                print("Assistant: Appointment cancelled, returning to main menu")
                break

            # 处理用户输入
            response = conversation.process_user_input(user_input)

            # 检查是否收集完所有信息
            if response == "INFO_COMPLETE" or conversation.is_appointment_complete():
                print("\n" + "="*50)
                print("[完成] 信息收集完成！")

                # 显示appointment摘要
                summary = conversation.get_appointment_summary()
                print(summary)

                # Confirmappointment
                confirm = input("Please confirm the above information is correct? (y/n): ").strip().lower()

                if confirm in ['y', 'yes', '是', '对', '正确', '没错', 'ok', '好的', '嗯']:
                    # 获取appointment数据并检查Time冲突
                    appointment_data = conversation.get_appointment_data()

                    # 检查Time可用性
                    print("\n[检查] 正在检查DoctorTime可用性...")
                    is_available, availability_message = appointment_manager.check_availability(
                        appointment_data['doctor'],
                        appointment_data['appointment_time']
                    )

                    if not is_available:
                        print(f"\n[Failed] appointmentFailed：{availability_message}")
                        # 显示可用Time的代码保持不变...
                        print("\nAssistant: Please reselect appointment time, or enter other information to modify.")
                        continue

                    # Time可用，保存appointment
                    result = appointment_manager.add_appointment(appointment_data)

                    if result:
                        print(f"\n[成功] appointment成功！")
                        print(f"您的Appointment ID是：{result['appointment_id']}")
                        print("请准时到达诊所，如有变动请提前联系我们。")

                        # Ask if user wants to book for someone else
                        ask_book_for_others(conversation, appointment_manager)

                        # 重置对话管理器，Return主菜单
                        conversation = ConversationManager()
                        print("\n按回车键Return主菜单...")
                        input()
                        display_main_menu()
                        break
                    else:
                        print("\n[Failed] appointment保存Failed，请重试。")
                elif confirm in ['n', 'no', '否', '不对', '错误', '有误', '错了', '修改', 'change']:
                    print("\nAssistant: OK, please tell me what information needs to be modified.")
                    # 修改模式的代码保持不变...
                    continue
                else:
                    print("助手：我没有理解您的回答，请说'正确'或'不对'")
                    continue
            else:
                # 正常对话，显示助手回复
                print(f"\n助手：{response}")

        except KeyboardInterrupt:
            print("\n\n助手：appointment已Cancel，Return主菜单")
            break
        except Exception as e:
            print(f"\nError occurred: {e}")
            continue

def handle_cancel_appointment(appointment_manager):
    """处理Cancelappointment流程"""
    print("\n" + "="*50)
    print("Appointment cancellation mode")
    print("=" * 50)

    while True:
        print("\nPlease select query method:")
        print("1. Query by Name")
        print("2. Query by Phone")
        print("3. Query by Appointment ID")
        print("4. Return to main menu")

        query_choice = input("Please select (1-4): ").strip()

        if query_choice == '1':
            # Name query
            name = input("Please enter person name for appointment: ").strip()
            if not name:
                print("Name cannot be empty!")
                continue

            appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)

            if not appointments_by_name:
                print(f"No appointment records found for name '{name}'")
                continue

            # Check if multiple records with different phones
            unique_phones = set(apt.get('phone', '') for apt in appointments_by_name if apt.get('phone'))

            if len(unique_phones) <= 1:
                # Only one phone or no phone, show all appointments directly
                matching_appointments = appointments_by_name
            else:
                # Multiple different phones, show appointment records and ask to select
                print(f"\nfound {len(appointments_by_name)} appointment records, but with different phones:")

                # Group by phone for display
                phone_groups = {}
                for apt in appointments_by_name:
                    phone = apt.get('phone', 'Not recorded')
                    if phone not in phone_groups:
                        phone_groups[phone] = []
                    phone_groups[phone].append(apt)

                print(f"\nPlease select the corresponding phone number ending:")
                phone_list = list(phone_groups.keys())
                for i, phone in enumerate(phone_list, 1):
                    if phone == 'Not recorded':
                        display_phone = 'Not recorded'
                    else:
                        # Only show last 4 digits, replace others with *
                        if len(phone) >= 4:
                            display_phone = '*' * (len(phone) - 4) + phone[-4:]
                        else:
                            display_phone = '*' * len(phone)
                    print(f"{i}. {display_phone} ({len(phone_groups[phone])} appointments)")

                print("0. Return")

                phone_choice = input("Please select phone number: ").strip()

                if phone_choice == '0':
                    continue

                if phone_choice.isdigit() and 1 <= int(phone_choice) <= len(phone_groups):
                    selected_phone = phone_list[int(phone_choice) - 1]
                    matching_appointments = phone_groups[selected_phone]
                else:
                    print("Invalid selection")
                    continue

            # Show found appointments and select which one to cancel
            print(f"\nFound the following appointments:")
            for i, apt in enumerate(matching_appointments, 1):
                print(f"{i}. Appointment ID: {apt['appointment_id']}")
                print(f"   Doctor: {apt['doctor']}")
                print(f"   Time: {apt['appointment_time']}")
                print(f"   Name: {apt['name']}")
                print(f"   Phone: {apt['phone'] or 'Not recorded'}")
                print("-" * 30)

            if len(matching_appointments) == 1:
                choice = "1"
            else:
                choice = input("Please enter the appointment number to cancel: ").strip()

            if choice.isdigit() and 1 <= int(choice) <= len(matching_appointments):
                selected_apt = matching_appointments[int(choice) - 1]
                confirm = input(f"Confirm cancel appointment {selected_apt['appointment_id']}? (y/n): ").strip().lower()

                if confirm in ['y', 'yes']:
                    success, result = appointment_manager.doctor_manager.cancel_appointment(
                        selected_apt['doctor'],
                        selected_apt['appointment_time']
                    )
                    if success:
                        print(f"✅ SuccessfullyCancelappointment：{selected_apt['name']} - {selected_apt['appointment_time']}")
                        appointment_manager.delete_appointment_by_appointment_id(selected_apt['appointment_id'])
                        print("\nPress Enter to continue...")
                        input()
                    else:
                        print(f"❌ Cancellation failed: {result}")
                else:
                    print("Cancellation operation aborted")
            else:
                print("Invalid selection")

        elif query_choice == '2':
            # Phone query
            phone = input("Please enter mobile phone number: ").strip()
            if not phone:
                print("Phone number cannot be empty!")
                continue

            appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)

            if not appointments_by_phone:
                print(f"No appointment records found for phone '{phone}'")
                continue

            print(f"\nFound the following appointments:")
            for i, apt in enumerate(appointments_by_phone, 1):
                print(f"{i}. Appointment ID: {apt['appointment_id']}")
                print(f"   Doctor: {apt['doctor']}")
                print(f"   Time: {apt['appointment_time']}")
                print(f"   Name: {apt['name']}")
                print(f"   Phone: {apt['phone']}")
                print("-" * 30)

            if len(appointments_by_phone) == 1:
                choice = "1"
            else:
                choice = input("Please enter the appointment number to cancel: ").strip()

            if choice.isdigit() and 1 <= int(choice) <= len(appointments_by_phone):
                selected_apt = appointments_by_phone[int(choice) - 1]
                confirm = input(f"Confirm cancel appointment {selected_apt['appointment_id']}? (y/n): ").strip().lower()

                if confirm in ['y', 'yes']:
                    success, result = appointment_manager.doctor_manager.cancel_appointment(
                        selected_apt['doctor'],
                        selected_apt['appointment_time']
                    )
                    if success:
                        print(f"✅ SuccessfullyCancelappointment：{selected_apt['name']} - {selected_apt['appointment_time']}")
                        appointment_manager.delete_appointment_by_appointment_id(selected_apt['appointment_id'])
                        print("\nPress Enter to continue...")
                        input()
                    else:
                        print(f"❌ Cancellation failed: {result}")
                else:
                    print("Cancellation operation aborted")
            else:
                print("Invalid selection")

        elif query_choice == '3':
            # Appointment ID query
            appointment_id = input("Please enterAppointment ID：").strip().upper()
            if not appointment_id:
                print("Appointment ID cannot be empty!")
                continue

            appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
            if not appointment:
                print("Appointment ID not found")
                continue

            print(f"\nappointment信息：")
            print(f"Appointment ID: {appointment['appointment_id']}")
            print(f"Doctor: {appointment['doctor']}")
            print(f"Time: {appointment['appointment_time']}")
            print(f"Name: {appointment['name']}")
            print(f"Phone: {appointment['phone']}")

            confirm = input(f"\nConfirmCancel此appointment吗？(y/n)：").strip().lower()
            if confirm in ['y', 'yes']:
                success, result = appointment_manager.doctor_manager.cancel_appointment(
                    appointment['doctor'],
                    appointment['appointment_time']
                )
                if success:
                    print(f"✅ SuccessfullyCancelappointment：{appointment['name']} - {appointment['appointment_time']}")
                    appointment_manager.delete_appointment_by_appointment_id(appointment['appointment_id'])
                    print("\nPress Enter to continue...")
                    input()
                else:
                    print(f"❌ Cancellation failed: {result}")
            else:
                print("Cancellation operation aborted")

        elif query_choice == '4':
            break
        else:
            print("Invalid option, please select again")

        if query_choice != '4':
            print("\nPress Enter to continue...")
            input()

def handle_modify_appointment(appointment_manager):
    """处理修改appointment流程"""
    print("\n" + "="*50)
    print("Appointment modification mode")
    print("=" * 50)

    while True:
        print("\nPlease select query method:")
        print("1. Query by Name")
        print("2. Query by Phone")
        print("3. Query by Appointment ID")
        print("4. Return to main menu")

        query_choice = input("Please select (1-4): ").strip()

        if query_choice == '1':
            # Name query
            name = input("Please enter person name for appointment: ").strip()
            if not name:
                print("Name cannot be empty!")
                continue

            appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)

            if not appointments_by_name:
                print(f"No appointment records found for name '{name}'")
                continue

            # Check if multiple records with different phones
            unique_phones = set(apt.get('phone', '') for apt in appointments_by_name if apt.get('phone'))

            if len(unique_phones) <= 1:
                # Only one phone or no phone, show all appointments directly
                matching_appointments = appointments_by_name
            else:
                # Multiple different phones, show appointment records and ask to select
                print(f"\nfound {len(appointments_by_name)} appointment records, but with different phones:")

                # Group by phone for display
                phone_groups = {}
                for apt in appointments_by_name:
                    phone = apt.get('phone', 'Not recorded')
                    if phone not in phone_groups:
                        phone_groups[phone] = []
                    phone_groups[phone].append(apt)

                print(f"\nPlease select the corresponding phone number ending:")
                phone_list = list(phone_groups.keys())
                for i, phone in enumerate(phone_list, 1):
                    if phone == 'Not recorded':
                        display_phone = 'Not recorded'
                    else:
                        # Only show last 4 digits, replace others with *
                        if len(phone) >= 4:
                            display_phone = '*' * (len(phone) - 4) + phone[-4:]
                        else:
                            display_phone = '*' * len(phone)
                    print(f"{i}. {display_phone} ({len(phone_groups[phone])} appointments)")

                print("0. Return")

                phone_choice = input("Please select phone number: ").strip()

                if phone_choice == '0':
                    continue

                if phone_choice.isdigit() and 1 <= int(phone_choice) <= len(phone_groups):
                    selected_phone = phone_list[int(phone_choice) - 1]
                    matching_appointments = phone_groups[selected_phone]
                else:
                    print("Invalid selection")
                    continue

            # 让用户选择要修改的appointment
            print(f"\nFound the following appointments:")
            for i, apt in enumerate(matching_appointments, 1):
                print(f"{i}. Appointment ID: {apt['appointment_id']}")
                print(f"   Doctor: {apt['doctor']}")
                print(f"   Time: {apt['appointment_time']}")
                print("-" * 30)

            if len(matching_appointments) == 1:
                choice = "1"
            else:
                choice = input("Please enter the appointment number to modify: ").strip()

            if choice.isdigit() and 1 <= int(choice) <= len(matching_appointments):
                selected_apt = matching_appointments[int(choice) - 1]
                modify_appointment_details(appointment_manager, selected_apt)
            else:
                print("Invalid selection")

        elif query_choice == '2':
            # Phone query
            phone = input("Please enter mobile phone number: ").strip()
            if not phone:
                print("Phone number cannot be empty!")
                continue

            appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)

            if not appointments_by_phone:
                print(f"No appointment records found for phone '{phone}'")
                continue

            print(f"\nFound the following appointments:")
            for i, apt in enumerate(appointments_by_phone, 1):
                print(f"{i}. Appointment ID: {apt['appointment_id']}")
                print(f"   Doctor: {apt['doctor']}")
                print(f"   Time: {apt['appointment_time']}")
                print("-" * 30)

            if len(appointments_by_phone) == 1:
                choice = "1"
            else:
                choice = input("Please enter the appointment number to modify: ").strip()

            if choice.isdigit() and 1 <= int(choice) <= len(appointments_by_phone):
                selected_apt = appointments_by_phone[int(choice) - 1]
                modify_appointment_details(appointment_manager, selected_apt)
            else:
                print("Invalid selection")

        elif query_choice == '3':
            # Appointment ID query
            appointment_id = input("Please enterAppointment ID：").strip().upper()
            if not appointment_id:
                print("Appointment ID cannot be empty!")
                continue

            appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
            if not appointment:
                print("Appointment ID not found")
                continue

            modify_appointment_details(appointment_manager, appointment)

        elif query_choice == '4':
            break
        else:
            print("Invalid option, please select again")

        if query_choice != '4':
            print("\nPress Enter to continue...")
            input()

def modify_appointment_details(appointment_manager, appointment):
    """修改appointment详情"""
    print(f"\n当前appointment信息：")
    print(f"Appointment ID: {appointment['appointment_id']}")
    print(f"Doctor: {appointment['doctor']}")
    print(f"Time: {appointment['appointment_time']}")
    print(f"Name: {appointment['name']}")
    print(f"Phone: {appointment['phone']}")
    print("-" * 30)

    while True:
        print("\n请选择要修改的内容：")
        print("1. 修改appointmentTime")
        print("2. 修改Doctor")
        print("3. Return")

        modify_choice = input("Please select (1-3): ").strip()

        if modify_choice == '1':
            new_time = input("Please enter new appointment time (supports natural language, e.g., tomorrow 3pm, 2024-12-15 14:00, next Tuesday 10am): ").strip()
            if not new_time:
                print("Time cannot be empty!")
                continue

            # 使用ChineseDateParser解析Time
            from date_parser import ChineseDateParser
            date_parser = ChineseDateParser()

            # 尝试解析Time
            parsed_time = date_parser.parse_chinese_date(new_time)

            if not parsed_time:
                print("❌ 无法解析Time格式，请尝试更明确的表述，如：")
                print("   - '明天下午3点'")
                print("   - '2024-12-15 14:00'")
                print("   - '下周二上午10点'")
                continue

            # 如果解析结果中没有具体Time，尝试提取Time部分
            if ' ' not in parsed_time:
                # 如果只解析出日期，询问具体Time
                time_part = input("Please enter具体Time（如：下午3点、14:00）：").strip()
                if time_part:
                    # 尝试解析Time部分
                    parsed_time_part = date_parser.parse_chinese_date(f"{parsed_time} {time_part}")
                    if parsed_time_part:
                        parsed_time = parsed_time_part
                    else:
                        print("❌ Time格式解析Failed")
                        continue

            print(f"🕐 解析结果：{parsed_time}")

            confirm_time = input("Confirm using this time? (y/n): ").strip().lower()
            if confirm_time not in ['y', 'yes', '是', '对', '嗯']:
                print("Time modification cancelled")
                continue

            success, result = appointment_manager.modify_appointment(
                appointment['appointment_id'],
                new_time=parsed_time
            )

            if success:
                print(f"✅ {result}")
                # Update local appointment information
                appointment = appointment_manager.find_appointment_from_csv_by_id(appointment['appointment_id'])
            else:
                print(f"❌ {result}")

        elif modify_choice == '2':
            new_doctor = input("Please enter new doctor name: ").strip()
            if not new_doctor:
                print("Doctor name cannot be empty!")
                continue

            success, result = appointment_manager.modify_appointment(
                appointment['appointment_id'],
                new_doctor=new_doctor
            )

            if success:
                print(f"✅ {result}")
                # Update local appointment information
                appointment = appointment_manager.find_appointment_from_csv_by_id(appointment['appointment_id'])
            else:
                print(f"❌ {result}")

        elif modify_choice == '3':
            break
        else:
            print("Invalid option, please select again")

def handle_query_appointment(appointment_manager):
    """处理查询appointment流程"""
    print("\n" + "="*50)
    print("Query appointment mode")
    print("=" * 50)

    while True:
        print("\nPlease select query method:")
        print("1. Query by Name")
        print("2. Query by Phone")
        print("3. Query by Appointment ID")
        print("4. Return to main menu")

        query_choice = input("Please select (1-4): ").strip()

        if query_choice == '1':
            # Name query
            name = input("Please enter person name for appointment: ").strip()
            if not name:
                print("Name cannot be empty!")
                continue

            appointments_by_name = appointment_manager.find_appointments_from_csv_by_name(name)

            if not appointments_by_name:
                print(f"No appointment records found for name '{name}'")
                continue

            # Check if multiple records with different phones
            unique_phones = set(apt.get('phone', '') for apt in appointments_by_name if apt.get('phone'))

            if len(unique_phones) <= 1:
                # Only one phone or no phone, show all appointments directly
                print(f"\nfound {len(appointments_by_name)} appointment records：")
                for apt in appointments_by_name:
                    print("-" * 40)
                    print(f"Appointment ID: {apt['appointment_id']}")
                    print(f"Doctor: {apt['doctor']}")
                    print(f"Time: {apt['appointment_time']}")
                    print(f"Name: {apt['name']}")
                    print(f"Phone: {apt['phone'] or 'Not recorded'}")
                    print(f"Created at: {apt['created_at']}")
            else:
                # Multiple different phones, show appointment records and ask to select
                print(f"\nfound {len(appointments_by_name)} appointment records, but with different phones:")

                # Group by phone for display
                phone_groups = {}
                for apt in appointments_by_name:
                    phone = apt.get('phone', 'Not recorded')
                    if phone not in phone_groups:
                        phone_groups[phone] = []
                    phone_groups[phone].append(apt)

                print(f"\nPlease select the corresponding phone number ending:")
                phone_list = list(phone_groups.keys())
                for i, phone in enumerate(phone_list, 1):
                    if phone == 'Not recorded':
                        display_phone = 'Not recorded'
                    else:
                        # Only show last 4 digits, replace others with *
                        if len(phone) >= 4:
                            display_phone = '*' * (len(phone) - 4) + phone[-4:]
                        else:
                            display_phone = '*' * len(phone)
                    print(f"{i}. {display_phone} ({len(phone_groups[phone])} appointments)")

                print("0. Return")

                phone_choice = input("Please select phone number: ").strip()

                if phone_choice == '0':
                    continue

                if phone_choice.isdigit() and 1 <= int(phone_choice) <= len(phone_groups):
                    selected_phone = phone_list[int(phone_choice) - 1]
                    selected_appointments = phone_groups[selected_phone]

                    print(f"\nAppointment records for {selected_phone}:")
                    for apt in selected_appointments:
                        print("-" * 40)
                        print(f"Appointment ID: {apt['appointment_id']}")
                        print(f"Doctor: {apt['doctor']}")
                        print(f"Time: {apt['appointment_time']}")
                        print(f"Name: {apt['name']}")
                        print(f"Phone: {apt['phone']}")
                        print(f"Created at: {apt['created_at']}")
                else:
                    print("Invalid selection")

        elif query_choice == '2':
            # Phone query
            phone = input("Please enter mobile phone number: ").strip()
            if not phone:
                print("Phone number cannot be empty!")
                continue

            appointments_by_phone = appointment_manager.find_appointments_from_csv_by_phone(phone)

            if not appointments_by_phone:
                print(f"No appointment records found for phone '{phone}'")
            else:
                print(f"\nfound {len(appointments_by_phone)} appointment records：")
                for apt in appointments_by_phone:
                    print("-" * 40)
                    print(f"Appointment ID: {apt['appointment_id']}")
                    print(f"Doctor: {apt['doctor']}")
                    print(f"Time: {apt['appointment_time']}")
                    print(f"Name: {apt['name']}")
                    print(f"Phone: {apt['phone']}")
                    print(f"Created at: {apt['created_at']}")

        elif query_choice == '3':
            # Appointment ID query
            appointment_id = input("Please enterAppointment ID：").strip().upper()
            if not appointment_id:
                print("Appointment ID cannot be empty!")
                continue

            appointment = appointment_manager.find_appointment_from_csv_by_id(appointment_id)
            if not appointment:
                print("Appointment ID not found")
            else:
                print(f"\nAppointment details:")
                print("-" * 40)
                print(f"Appointment ID: {appointment['appointment_id']}")
                print(f"Doctor: {appointment['doctor']}")
                print(f"Time: {appointment['appointment_time']}")
                print(f"Name: {appointment['name']}")
                print(f"Phone: {appointment['phone']}")
                print(f"创建Time: {appointment['created_at']}")

        elif query_choice == '4':
            break
        else:
            print("Invalid option, please select again")

        if query_choice != '4':
            print("\nPress Enter to continue...")
            input()

def ask_book_for_others(conversation, appointment_manager):
    """Ask user if they want to book appointments for others"""
    while True:
        print("\n" + "="*50)
        print("Would you like to book an appointment for someone else?")
        print("="*50)

        choice = input("Please enter your choice (yes/no): ").strip().lower()

        if choice in ['y', 'yes', '是', '对', '嗯', '好', 'ok', 'okay', 'sure', '要', '可以', '想']:
            print("\n" + "="*50)
            print("Booking for someone else")
            print("="*50)
            print("Please provide the following information for the new appointment:")
            print("- Patient name")
            print("- Contact phone number")
            print("- Appointment time")
            print("- Doctor name")
            print("="*50)

            # Start new appointment conversation for someone else
            continue_appointment_conversation(conversation, appointment_manager)
            break

        elif choice in ['n', 'no', '否', '不要', '不想', '不用', 'cancel', 'exit', 'quit']:
            print("Assistant: Returning to main menu.")
            display_main_menu()
            break
        else:
            print("I didn't understand your response. Please enter 'yes' or 'no'.")
            continue

def clean_doctor_name(doctor_name):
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

def ask_continue_modification():
    """Ask user if they want to continue modifying appointments"""
    while True:
        print("\n" + "="*50)
        print("Would you like to make another modification?")
        print("="*50)

        choice = input("Please enter your choice (yes/no): ").strip().lower()

        if choice in ['y', 'yes', '是', '对', '嗯', '好', 'ok', 'okay', 'sure', '要', '可以', '想']:
            # Continue modifying
            return True
        elif choice in ['n', 'no', '否', '不要', '不想', '不用', 'cancel', 'exit', 'quit']:
            print("Assistant: Returning to main menu.")
            display_main_menu()
            return False
        else:
            print("I didn't understand your response. Please enter 'yes' or 'no'.")
            continue

def ask_continue_cancellation():
    """Ask user if they want to continue canceling appointments"""
    while True:
        print("\n" + "="*50)
        print("Would you like to cancel another appointment?")
        print("="*50)

        choice = input("Please enter your choice (yes/no): ").strip().lower()

        if choice in ['y', 'yes', '是', '对', '嗯', '好', 'ok', 'okay', 'sure', '要', '可以', '想']:
            # Continue canceling
            return True
        elif choice in ['n', 'no', '否', '不要', '不想', '不用', 'cancel', 'exit', 'quit']:
            print("Assistant: Returning to main menu.")
            display_main_menu()
            return False
        else:
            print("I didn't understand your response. Please enter 'yes' or 'no'.")
            continue

def ask_continue_query(appointment_manager=None):
    """Ask user if they want to continue querying"""
    while True:
        print("\n" + "="*50)
        print("Would you like to make another query?")
        print("="*50)

        choice = input("Please enter your choice (yes/no): ").strip().lower()

        if choice in ['y', 'yes', '是', '对', '嗯', '好', 'ok', 'okay', 'sure', '要', '可以', '想']:
            # Continue querying
            return True
        elif choice in ['n', 'no', '否', '不要', '不想', '不用', 'cancel', 'exit', 'quit']:
            print("Assistant: Returning to main menu.")
            display_main_menu()
            return False
        else:
            print("I didn't understand your response. Please enter 'yes' or 'no'.")
            continue

def display_single_appointment(appointment, title="Appointment Details"):
    """Display formatted appointment information"""
    print("\n" + "="*50)
    print(title)
    print("="*50)
    print(f"Appointment ID: {appointment['appointment_id']}")
    print(f"Doctor: {clean_doctor_name(appointment['doctor'])}")
    print(f"Time: {appointment['appointment_time']}")
    print(f"Name: {appointment['name']}")
    print(f"Phone: {appointment['phone'] or 'Not recorded'}")
    print("="*50)

def display_main_menu():
    """Display main menu and available options"""
    print("=" * 50)
    print("Welcome to Dental Smart Appointment System")
    print("=" * 50)
    print("Hello! I'm your dental appointment assistant,")
    print("I can help you book, query, modify, or cancel dental services.")
    print("Please tell me directly what you need help with, for example:")
    print("  - \"I want to book tomorrow at 3pm\"")
    print("  - \"Check my appointment information\"")
    print("  - \"I want to change my appointment to day after tomorrow morning\"")
    print("  - \"Cancel tomorrow's appointment\"")
    print("  - \"exit\" or \"bye\" to end the conversation")
    print("\n[INFO] Booking requires: patient name, contact phone, appointment time, doctor name")
    print("=" * 50)

if __name__ == "__main__":
    main()