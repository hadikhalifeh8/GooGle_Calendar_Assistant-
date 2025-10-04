from auth import get_calendar_service
from datetime import datetime, timedelta
import pytz




def to_iso8601(dt_str):
    """Convert 'YYYY-MM-DD HH:MM' or 'YYYY-MM-DDTHH:MM' to ISO8601 with +03:00"""
    try:
        # Handle 'YYYY-MM-DD HH:MM' format
        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M")
    except ValueError:
        # Handle 'YYYY-MM-DDTHH:MM' format
        dt = datetime.strptime(dt_str, "%Y-%m-%dT%H:%M")
    return dt.isoformat() + "+03:00"




def add_event(title, start_time, end_time, description=""):
    service = get_calendar_service()
    
    tz = pytz.timezone("Asia/Beirut")
    
        # If inputs are datetime objects, localize them
        
 # Convert float timestamp to datetime
    if isinstance(start_time, (float, int)):
        start_time = datetime.fromtimestamp(start_time)
    elif isinstance(start_time, str):
        start_time = datetime.fromisoformat(start_time)

    if isinstance(end_time, (float, int)):
        end_time = datetime.fromtimestamp(end_time)
    elif isinstance(end_time, str):
        end_time = datetime.fromisoformat(end_time)
        
        
    # Localize and convert to RFC3339 (ISO 8601) format
    start_dt = tz.localize(start_time).isoformat()
    end_dt = tz.localize(end_time).isoformat()
    
    event = {
        "summary": title, 
        "description": description,
        "start": {"dateTime": start_dt, "timeZone": "Asia/Beirut"},
        "end": {"dateTime": end_dt, "timeZone": "Asia/Beirut"},
    }
    event_result = service.events().insert(calendarId="primary", body=event).execute()
    
    return f"✅ Event created!\nID: {event_result['id']}\nLink: {event_result.get('htmlLink')}"





# def update_event(event_id, title=None, start_time=None, end_time=None, description=None):
#     service = get_calendar_service()
#     event = service.events().get(calendarId="primary", eventId=event_id).execute()
    
#     if title:
#         event["summary"] = title
#     if description:
#         event["description"] = description
#     if start_time:
#         event["start"]["dateTime"] = start_time
#     if end_time:
#         event["end"]["dateTime"] = end_time
    
#     updated_event = service.events().update(calendarId="primary", eventId=event_id, body=event).execute()
#     # return update_event   
#     return f"✅ Event updated: {updated_event.get('htmlLink')}"
###################################################################################################



def update_event(title: str, new_start_time=None, new_end_time=None, description: str = None):
    service = get_calendar_service()
    tz = pytz.timezone("Asia/Beirut")

    # Define a reasonable search range: today to 1 year ahead
    now = datetime.now(tz)
    one_year_later = now + timedelta(days=365)

    # Convert search range to RFC3339
    time_min = now.isoformat()
    time_max = one_year_later.isoformat()

    # Search events by title within the range
    events_result = service.events().list(
        calendarId="primary",
        timeMin=time_min,
        timeMax=time_max,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = events_result.get("items", [])
    if not events:
        return f"📭 No events found with title containing '{title}'."

    # Find the event by title (case-insensitive)
    event_to_update = None
    for event in events:
        if title.lower() in event.get("summary", "").lower():
            event_to_update = event
            break

    if not event_to_update:
        return f"❌ No event with title containing '{title}' found."

    # Helper to convert input to localized datetime string
    def convert_to_rfc3339(dt):
        if dt is None:
            return None
        if isinstance(dt, float) or isinstance(dt, int):  # timestamp from Gradio
            dt = datetime.fromtimestamp(dt)
        if isinstance(dt, str):
            dt = datetime.fromisoformat(dt)
        if dt.tzinfo is None:  # naive datetime
            dt = tz.localize(dt)
        return dt.isoformat()

    # Update only provided fields
    if new_start_time:
        event_to_update["start"]["dateTime"] = convert_to_rfc3339(new_start_time)
    if new_end_time:
        event_to_update["end"]["dateTime"] = convert_to_rfc3339(new_end_time)
    if description:
        event_to_update["description"] = description

    updated_event = service.events().update(
        calendarId="primary",
        eventId=event_to_update["id"],
        body=event_to_update
    ).execute()

    return f"✅ Event updated: {updated_event.get('htmlLink')}"




#############################################################################################




def view_events():
    service = get_calendar_service()
    now = datetime.utcnow().isoformat() + "Z"

    view_all_events = service.events().list(
        calendarId="primary",
        timeMin=now,           
        maxResults=10,         
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = view_all_events.get("items", [])
    if not events:
        return "📭 No upcoming events."

    output = []
    for event in events:
        start = event["start"].get("dateTime", event["start"].get("date"))
        output.append(f"{event['id']} | {event.get('summary', 'No Title')} - {start}")
    return "\n".join(output)



# def delete_event(title: str):
#     service = get_calendar_service()
#     service.events().delete(calendarId="primary", eventId=title).execute()
#     return f"🗑️ Event {title} deleted."

def delete_event(title: str):
    service = get_calendar_service()
    tz = pytz.timezone("Asia/Beirut")

    # Define a search range (today to 1 year ahead)
    now = datetime.now(tz)
    one_year_later = now + timedelta(days=365)

    events_result = service.events().list(
        calendarId="primary",
        timeMin=now.isoformat(),
        timeMax=one_year_later.isoformat(),
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = events_result.get("items", [])
    # If calendar has no events in that range(today to 1 year ahead)
    if not events:
        return f"📭 No events found to delete with title '{title}'."

    # Search event by title (case-insensitive)
    event_to_delete = None
    for event in events:
        if title.lower() in event.get("summary", "").lower():
            event_to_delete = event
            break
    # There might be events in your calendar, but none of them match the title you want to delete
    if not event_to_delete:
        return f"❌ No event found with title containing '{title}'."

    # Delete the event using its eventId
    service.events().delete(
        calendarId="primary",
        eventId=event_to_delete["id"]
    ).execute()

    return f"🗑️ Event '{event_to_delete['summary']}' deleted successfully."




# def filter_events(date:str, start_time:str ="00:00", end_time:str="23:59"):
#     service = get_calendar_service()
    
#     start_date = f"{date}T{start_time}:00Z"
#     end_date = f"{date}T{end_time}:00Z"
    
#     events_between_result = service.events().list(
#         calendarId="primary",
#         timeMin=start_date,
#         timeMax=end_date,
#         singleEvents=True,
#         orderBy="startTime"
#     ).execute()
    
#     events = events_between_result.get("items", [])
#     if not events:
#         return f"📭 No events found between {start_date} and {end_date}."
    
#     output = []
#     for event in events:
#         start = event["start"].get("dateTime", event["start"].get("date"))
#         summary = event.get("summary", "No Title")
#         output.append(f"📌 {summary} | {start}")
    
#     return "\n".join(output)

#############################################################################################

def filter_events(date: str, start_time: str = "00:00", end_time: str = "23:59"):
    service = get_calendar_service()
    tz = pytz.timezone("Asia/Beirut")
    today = datetime.now(tz).date()

    # normalize input
    date_lower = str(date).lower().strip().replace('"', '').replace("'", "")

    if date_lower == "today":
        filter_date = today
    elif date_lower == "tomorrow":
        filter_date = today + timedelta(days=1)
    else:
        filter_date = datetime.strptime(date, "%Y-%m-%d").date()

    # build datetime objects
    start_dt = tz.localize(datetime.combine(filter_date, datetime.strptime(start_time, "%H:%M").time()))
    end_dt = tz.localize(datetime.combine(filter_date, datetime.strptime(end_time, "%H:%M").time()))

    start_date = start_dt.isoformat()
    end_date = end_dt.isoformat()

    events_result = service.events().list(
        calendarId="primary",
        timeMin=start_date,
        timeMax=end_date,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = events_result.get("items", [])
    if not events:
        return f"📭 No events found on {filter_date} between {start_time} and {end_time}."

    output = [f"These are all the events scheduled for {date_lower}:"]
    for event in events:
        start = event["start"].get("dateTime", event["start"].get("date"))
        summary = event.get("summary", "No Title")
        output.append(f"📌 {summary} | {start}")

    return "\n".join(output)
        
    
    
    
    ##############################################################################################

# def filter_events(date: str = "today", start_time: str = "00:00", end_time: str = "23:59"):
#     service = get_calendar_service()
#     tz = pytz.timezone("Asia/Beirut")

#     today = datetime.now(tz).date()

#     # Determine the actual filter date
#     date_lower = str(date).lower()
#     if date_lower == "today":
#         filter_date = today
#     elif date_lower == "tomorrow":
#         filter_date = today + timedelta(days=1)
#     else:
#         try:
#             filter_date = datetime.strptime(date, "%Y-%m-%d").date()
#         except ValueError:
#             return "❌ Invalid date format. Use YYYY-MM-DD, 'today', or 'tomorrow'."

#     # Build datetime objects
#     start_dt = tz.localize(datetime.strptime(f"{filter_date} {start_time}", "%Y-%m-%d %H:%M"))
#     end_dt = tz.localize(datetime.strptime(f"{filter_date} {end_time}", "%Y-%m-%d %H:%M"))

#     # Convert to RFC3339 format
#     start_rfc3339 = start_dt.isoformat()
#     end_rfc3339 = end_dt.isoformat()

#     # Query events
#     events_result = service.events().list(
#         calendarId="primary",
#         timeMin=start_rfc3339,
#         timeMax=end_rfc3339,
#         singleEvents=True,
#         orderBy="startTime"
#     ).execute()

#     events = events_result.get("items", [])

#     if not events:
#         return f"📭 No events found on {filter_date} between {start_time} and {end_time}."

#     output = []
#     for event in events:
#         start = event["start"].get("dateTime", event["start"].get("date"))
#         summary = event.get("summary", "No Title")
#         output.append(f"📌 {summary} | {start}")

#     return "\n".join(output)