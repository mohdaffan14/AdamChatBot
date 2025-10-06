# Adam Greeting Feature

This document explains the new greeting feature that introduces Adam to users when they first open the chatbot.

## Feature Overview

When a user opens the chatbot for the first time, Adam will automatically send a greeting message introducing himself and explaining his capabilities. This creates a more welcoming and informative user experience.

## Implementation Details

The greeting feature was implemented by adding the following code to `src/main.py`:

```python
# Add Adam's greeting if this is the first time
if not st.session_state.messages:
    adam_greeting = """Hello! I'm Adam, your AI assistant. I'm here to help you with any questions or tasks you might have. 
I can help you with a wide range of topics, from answering questions to assisting with research, 
creative writing, problem-solving, and much more. 

Some of my key capabilities include:
- Accessing and retrieving information from documents
- Performing web searches to find current information
- Providing detailed explanations on complex topics
- Assisting with creative writing and brainstorming
- Helping with technical questions and problem-solving

Feel free to ask me anything, and I'll do my best to assist you! What would you like to talk about today?"""
    
    st.session_state.messages.append({"role": "assistant", "content": adam_greeting})
```

This code checks if there are any messages in the session state. If not, it adds Adam's greeting as the first message in the conversation.

## How It Works

1. When the Streamlit app starts, it initializes the session state
2. It checks if there are any existing messages in `st.session_state.messages`
3. If the messages list is empty (first visit), it adds Adam's greeting
4. The greeting is displayed as the first message in the chat history
5. On subsequent visits or after clearing the chat, the greeting will appear again if the message history is empty

## Greeting Content

The greeting includes:
- A friendly introduction of Adam as an AI assistant
- An overview of what Adam can help with
- A bullet list of key capabilities
- An invitation for the user to start the conversation

## Testing the Feature

To test the greeting feature:
1. Open the chatbot at http://localhost:8502
2. You should see Adam's greeting message as the first message
3. To test again, you can:
   - Refresh the page (the session state will be reset)
   - Clear the chat history using any clear button if implemented
   - Close and reopen the browser

## Customization

The greeting message can be easily customized by modifying the text in the `adam_greeting` variable in `src/main.py`. You can:
- Change the tone or personality of the greeting
- Add or remove capabilities from the bullet list
- Include specific instructions for using the chatbot
- Add branding or project-specific information

## Technical Notes

- The greeting is only shown when there are no existing messages
- The greeting is stored in the session state like any other message
- The feature works with the existing chat history functionality
- No changes were made to the backend or other components