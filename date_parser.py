#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

try:
    import dateparser
    HAS_DATEPARSER = True
except ImportError:
    HAS_DATEPARSER = False
    print("Warning: dateparser not found. Install with: pip install dateparser")

class EnglishDateParser:
    """English Date Parser - supports various English date formats"""

    def __init__(self):
        self.now = datetime.now()

        # Time period mappings
        self.time_periods = {
            'morning': '09:00',
            'am': '10:00',
            'forenoon': '10:00',
            'noon': '12:00',
            'afternoon': '15:00',
            'pm': '15:00',
            'evening': '18:00',
            'night': '19:00'
        }

        # Weekday mappings
        self.weekdays = {
            'monday': 0, 'mon': 0,
            'tuesday': 1, 'tue': 1, 'tues': 1,
            'wednesday': 2, 'wed': 2,
            'thursday': 3, 'thu': 3, 'thur': 3, 'thurs': 3,
            'friday': 4, 'fri': 4,
            'saturday': 5, 'sat': 5,
            'sunday': 6, 'sun': 6
        }

        # Month mappings
        self.months = {
            'january': 1, 'jan': 1,
            'february': 2, 'feb': 2,
            'march': 3, 'mar': 3,
            'april': 4, 'apr': 4,
            'may': 5,
            'june': 6, 'jun': 6,
            'july': 7, 'jul': 7,
            'august': 8, 'aug': 8,
            'september': 9, 'sep': 9, 'sept': 9,
            'october': 10, 'oct': 10,
            'november': 11, 'nov': 11,
            'december': 12, 'dec': 12
        }

    def parse_english_date(self, date_text: str) -> Optional[str]:
        """
        Parse English date expressions and return YYYY-MM-DD HH:MM format
        """
        if not date_text:
            return None

        date_text = date_text.strip().lower()

        # First try dateparser library if available
        if HAS_DATEPARSER:
            try:
                parsed = dateparser.parse(
                    date_text,
                    settings={
                        'PREFER_DATES_FROM': 'future',
                        'RELATIVE_BASE': self.now
                    }
                )
                if parsed:
                    # If no time specified, use default time
                    if parsed.hour == 0 and parsed.minute == 0:
                        parsed = parsed.replace(hour=10, minute=0)
                    return parsed.strftime('%Y-%m-%d %H:%M')
            except:
                pass

        # Handle month names first
        month_date = self._parse_month_date(date_text)
        if month_date:
            time_str = self._parse_time_part(date_text)
            if not time_str:
                time_str = "10:00"
            return f"{month_date} {time_str}"

        # Fallback to custom parsing
        if self._is_standard_format(date_text):
            return self._normalize_standard_format(date_text)

        # Handle relative dates
        target_date = self._parse_relative_date(date_text)
        if not target_date:
            return None

        # Parse time part
        time_str = self._parse_time_part(date_text)
        if not time_str:
            time_str = "10:00"  # Default time

        return f"{target_date} {time_str}"

    def _is_standard_format(self, text: str) -> bool:
        """Check if text contains standard date formats"""
        # Match YYYY-MM-DD, YYYY/MM/DD, MM-DD, MM/DD, etc.
        patterns = [
            r'\d{4}-\d{1,2}-\d{1,2}',
            r'\d{4}/\d{1,2}/\d{1,2}',
            r'\d{1,2}-\d{1,2}',
            r'\d{1,2}/\d{1,2}'
        ]
        return any(re.search(pattern, text) for pattern in patterns)

    def _normalize_standard_format(self, text: str) -> Optional[str]:
        """Normalize standard date formats"""
        # Extract date part
        date_match = re.search(r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})', text)
        if date_match:
            date_str = date_match.group(1).replace('/', '-')
            # Complete date format
            parts = date_str.split('-')
            if len(parts[1]) == 1:
                parts[1] = '0' + parts[1]
            if len(parts[2]) == 1:
                parts[2] = '0' + parts[2]
            date_str = '-'.join(parts)
        else:
            # Handle MM-DD or MM/DD format (current year)
            date_match = re.search(r'(\d{1,2}[-/]\d{1,2})', text)
            if not date_match:
                return None
            month_day = date_match.group(1).replace('/', '-')
            parts = month_day.split('-')
            if len(parts[0]) == 1:
                parts[0] = '0' + parts[0]
            if len(parts[1]) == 1:
                parts[1] = '0' + parts[1]
            date_str = f"{self.now.year}-{parts[0]}-{parts[1]}"

        # Extract time part
        time_str = self._parse_time_part(text)
        if not time_str:
            time_str = "10:00"

        return f"{date_str} {time_str}"

    def _parse_relative_date(self, text: str) -> Optional[str]:
        """Parse relative dates"""
        text_lower = text.lower()

        # Today
        if any(word in text_lower for word in ['today', 'tonight']):
            return self.now.strftime('%Y-%m-%d')

        # Tomorrow
        if any(word in text_lower for word in ['tomorrow', 'tmrw', 'tmw']):
            tomorrow = self.now + timedelta(days=1)
            return tomorrow.strftime('%Y-%m-%d')

        # Day after tomorrow
        if any(word in text_lower for word in ['day after tomorrow', 'day after tmrw']):
            after_tomorrow = self.now + timedelta(days=2)
            return after_tomorrow.strftime('%Y-%m-%d')

        # This week (day names)
        for week_name, week_num in self.weekdays.items():
            if f'this {week_name}' in text_lower or week_name in text_lower:
                current_weekday = self.now.weekday()
                target_weekday = week_num
                days_ahead = target_weekday - current_weekday
                if days_ahead < 0:
                    days_ahead += 7
                target_date = self.now + timedelta(days=days_ahead)
                return target_date.strftime('%Y-%m-%d')

        # Next week (day names)
        for week_name, week_num in self.weekdays.items():
            if f'next {week_name}' in text_lower:
                current_weekday = self.now.weekday()
                target_weekday = week_num
                days_ahead = (target_weekday - current_weekday) + 7
                if days_ahead <= 0:
                    days_ahead += 7
                target_date = self.now + timedelta(days=days_ahead)
                return target_date.strftime('%Y-%m-%d')

        # Handle days from now
        days_match = re.search(r'(\d+)\s+days?\s+(from\s+)?now', text_lower)
        if days_match:
            days = int(days_match.group(1))
            target_date = self.now + timedelta(days=days)
            return target_date.strftime('%Y-%m-%d')

        # Handle "in X days"
        days_match = re.search(r'in\s+(\d+)\s+days?', text_lower)
        if days_match:
            days = int(days_match.group(1))
            target_date = self.now + timedelta(days=days)
            return target_date.strftime('%Y-%m-%d')

        return None

    def _parse_month_date(self, text: str) -> Optional[str]:
        """Parse dates with month names"""
        text_lower = text.lower()

        # Look for month name + day pattern
        for month_name, month_num in self.months.items():
            # Pattern: "december 15", "dec 15th", "15th of december"
            patterns = [
                rf'{month_name}\s+(\d{{1,2}})(?:st|nd|rd|th)?',
                rf'(\d{{1,2}})(?:st|nd|rd|th)?\s+of\s+{month_name}'
            ]

            for pattern in patterns:
                match = re.search(pattern, text_lower)
                if match:
                    day = int(match.group(1))
                    year = self.now.year

                    # If the date has passed this year, assume next year
                    try:
                        date_obj = datetime(year, month_num, day)
                        if date_obj < self.now:
                            year += 1
                    except ValueError:
                        continue

                    return f"{year}-{month_num:02d}-{day:02d}"

        return None

    def _parse_time_part(self, text: str) -> Optional[str]:
        """Parse time part"""
        # Priority: specific time format HH:MM
        time_match = re.search(r'(\d{1,2})[:](\d{1,2})', text)
        if time_match:
            hour = int(time_match.group(1))
            minute = int(time_match.group(2))

            # Determine AM/PM
            if any(period in text for period in ['pm', 'afternoon', 'evening', 'night']) and hour <= 12:
                if hour != 12:  # Keep 12 PM as 12
                    hour += 12
            elif any(period in text for period in ['am', 'morning']) and hour == 12:
                hour = 0  # 12 AM is 0 in 24-hour format

            return f"{hour:02d}:{minute:02d}"

        # Look for time period + specific hour
        for period, default_time in self.time_periods.items():
            if period in text:
                # Check if there's a specific hour
                hour_match = re.search(r'(\d{1,2})\s*(?:o\'?clock)?', text)

                if hour_match:
                    hour = int(hour_match.group(1))

                    # Adjust based on time period
                    if period in ['morning', 'am', 'forenoon'] and hour > 12:
                        hour -= 12
                    elif period in ['afternoon', 'pm', 'evening', 'night'] and hour <= 12:
                        if period in ['afternoon', 'pm'] and hour == 12:
                            hour = 12  # Keep 12 PM as 12
                        elif hour != 12:  # Convert other PM times to 24-hour format
                            hour += 12

                    return f"{hour:02d}:00"
                else:
                    return default_time

        # Look for hour-only format
        hour_match = re.search(r'(\d{1,2})\s*(?:o\'?clock)?', text)
        if hour_match:
            hour = int(hour_match.group(1))

            # Determine AM/PM
            if any(period in text for period in ['pm', 'afternoon', 'evening', 'night']) and hour <= 12:
                if hour != 12:
                    hour += 12
            elif any(period in text for period in ['am', 'morning']) and hour == 12:
                hour = 0

            return f"{hour:02d}:00"

        return None

def test_date_parser():
    """Test English date parser"""
    parser = EnglishDateParser()

    test_cases = [
        "this thursday 2pm",
        "tomorrow 10am",
        "next monday 3:30pm",
        "tonight 7pm",
        "2024-12-15 14:00",
        "december 15 3pm",
        "friday morning",
        "day after tomorrow",
        "in 3 days 2pm",
        "today at noon",
        "next week wednesday",
        "12/17 at 3pm",
        "saturday afternoon"
    ]

    print("English Date Parser Test:")
    print("=" * 50)
    for test in test_cases:
        result = parser.parse_english_date(test)
        print(f"Input: {test:<30} -> Output: {result}")

# Keep backward compatibility - alias old method name
ChineseDateParser = EnglishDateParser

if __name__ == "__main__":
    test_date_parser()