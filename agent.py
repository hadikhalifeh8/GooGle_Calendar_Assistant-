# agent.py
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from calendar_tools import add_event, update_event, delete_event, view_events, filter_events
from langchain.tools import StructuredTool
import os
load_dotenv()
import google.generativeai as genai

# genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# List models
# for m in genai.list_models():
#     print(m.name)



# ✅ Define tools with StructuredTool (multi-arg is fine in LangGraph)
tools = [
    StructuredTool.from_function(
        add_event,
        name="add_calendar_event",
        description="Add a new event to Google Calendar. Provide title, start_time, end_time, and optional description."
    ),
    StructuredTool.from_function(
        update_event,
        name="update_calendar_event",
        description="Update an existing event in Google Calendar by ID."
    ),
    StructuredTool.from_function(
        view_events,
        name="view_calendar_events",
        description="View upcoming events in Google Calendar."
    ),
    StructuredTool.from_function(
        delete_event,
        name="delete_calendar_event",
        description="Delete an event from Google Calendar by ID."
    ),
        StructuredTool.from_function(
        filter_events,
        name="filter_calendar_events",
        description="Filter events in Google Calendar by date or date and time."
    ),
]

# ✅ Use Gemini LLM
llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# ✅ Build LangGraph ReAct agent
agent = create_react_agent(llm, tools)
