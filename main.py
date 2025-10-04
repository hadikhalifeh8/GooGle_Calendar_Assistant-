import gradio as gr
from agent import agent
from calendar_tools import add_event, update_event, delete_event, view_events, filter_events



# 🧠 Agent Mode
# def chat_with_agent(user_input):
#     return agent.run(user_input)

def chat_with_agent(user_input):
    result = agent.invoke({"messages": [("user", user_input)]})
    # LangGraph returns a structured dict, so extract the assistant's last message
    return result["messages"][-1].content

# def form_add_event(title, start_time, end_time, description):
#     # If gr.DateTime returns datetime objects, convert them
#     if isinstance(start_time, datetime):
#         start_time = start_time.isoformat()
#     if isinstance(end_time, datetime):
#         end_time = end_time.isoformat()

#     return add_event(title, start_time, end_time, description)


def form_add_event(title, start_time, end_time, description):
    # start = f"{start_time}:00+03:00"
    # end = f"{end_time}:00+03:00"
    return add_event(title, start_time, end_time, description)



def form_update_event( title, start_time, end_time, description):
    # start = f"{date}T{start_time}:00+03:00" if date and start_time else None
    # end = f"{date}T{end_time}:00+03:00" if date and end_time else None
    return update_event(title, start_time, end_time, description)



def form_delete_event(title):
    if not title or title.strip() == "":
        return "⚠️ Event title is required to delete an event."
    try:
        return delete_event(title)
    except Exception as e:
        return f"❌ Error deleting event: {e}"


def form_view_events():
    return view_events()



def form_filter_events(date, start_time, end_time):
    if not date or not start_time or not end_time:
        return "⚠️ Date, start time, and end time are required to filter events."
    return filter_events(date, start_time, end_time)
    




# 🎨 Gradio Interface
with gr.Blocks() as demo:
    gr.Markdown("# 📅 Google Calendar Assistant (LangChain + Gradio)")

    with gr.Tab("🤖 Chat Mode"):
        chatbot = gr.Chatbot()
        msg = gr.Textbox(placeholder="Try: Add a meeting tomorrow at 10am")
        clear = gr.Button("Clear")

        def respond(message, chat_history):
            bot_response = chat_with_agent(message)
            chat_history.append((message, bot_response))
            return "", chat_history

        msg.submit(respond, [msg, chatbot], [msg, chatbot])
        clear.click(lambda: None, None, chatbot, queue=False)

    with gr.Tab("📋 Form Mode"):
        gr.Markdown("### Add Event")
        with gr.Row():
            title = gr.Textbox(label="Title")
            # date = gr.Textbox(label="Date (YYYY-MM-DD)")
            start_time = gr.DateTime(label="Start Time (YYYY-MM-DD HH:MM)")
            end_time = gr.DateTime(label="End Time (YYYY-MM-DD HH:MM)")
        description = gr.Textbox(label="Description")
        add_btn = gr.Button("➕ Add Event")
        add_output = gr.Textbox(label="Result")
        add_btn.click(form_add_event, [title, start_time, end_time, description], add_output)
        

        gr.Markdown("### Update Event")
        with gr.Row():
            # update_id = gr.Textbox(label="Event ID")
            new_title = gr.Textbox(label="New Title")
            new_start = gr.DateTime(label="New Start Time (HH:MM)")
            new_end = gr.DateTime(label="New End Time (HH:MM)")
        new_desc = gr.Textbox(label="New Description")
        update_btn = gr.Button("✏️ Update Event")
        update_output = gr.Textbox(label="Result")
        update_btn.click(form_update_event, [new_title, new_start, new_end, new_desc], update_output)

        gr.Markdown("### Delete Event")
        del_title = gr.Textbox(label="Event Title")
        del_btn = gr.Button("🗑️ Delete Event")
        del_output = gr.Textbox(label="Result")
        del_btn.click(form_delete_event, del_title, del_output)

        gr.Markdown("### View Events")
        view_btn = gr.Button("📖 Show Events")
        view_output = gr.Textbox(label="Upcoming Events")
        view_btn.click(form_view_events, None, view_output)
        
        
        gr.Markdown("### Filter Events")
        with gr.Row():
            date_in = gr.Textbox(label="Date (YYYY-MM-DD)")
            start_in = gr.Textbox(label="Start Time (HH:MM)")
            end_in = gr.Textbox(label="End Time (HH:MM)")
        filter_btn = gr.Button("🔍 Filter Events")
        filter_output = gr.Textbox(label="Result")
        filter_btn.click(form_filter_events, [date_in, start_in, end_in], filter_output)
            
            
            
            
        

demo.launch()
