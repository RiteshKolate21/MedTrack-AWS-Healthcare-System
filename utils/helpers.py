from datetime import datetime

def format_iso_datetime(iso_str):
    """
    Formats an ISO 8601 datetime string to a human-readable format.
    Example: '2026-07-07T10:15:30.123456' -> 'Jul 7, 2026, 10:15 AM'
    """
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str)
        return dt.strftime("%b %d, %Y, %I:%M %p")
    except ValueError:
        return iso_str

def format_date_friendly(date_str):
    """
    Formats a standard YYYY-MM-DD date to a reader-friendly format.
    Example: '2026-07-07' -> 'July 07, 2026'
    """
    if not date_str:
        return ""
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%B %d, %Y")
    except ValueError:
        return date_str

def format_time_friendly(time_str):
    """
    Formats a 24-hour time string to 12-hour clock format.
    Example: '14:30' -> '02:30 PM'
    """
    if not time_str:
        return ""
    try:
        dt = datetime.strptime(time_str, "%H:%M")
        return dt.strftime("%I:%M %p")
    except ValueError:
        # Check if already 12h format
        try:
            dt = datetime.strptime(time_str, "%I:%M %p")
            return time_str
        except ValueError:
            return time_str
