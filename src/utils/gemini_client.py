import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

class GeminiClient:
    def __init__(self):
        """Initialize Gemini client."""
        # Using gemini-pro-latest as default model (most stable and widely available)
        self.model = "gemini-pro-latest"
        self.client = genai.GenerativeModel(self.model) if GEMINI_API_KEY else None
    
    def generate_response(self, prompt: str, context: str = "") -> str:
        """
        Generate a response using Gemini model.
        
        Args:
            prompt (str): The user's question
            context (str): Additional context for the response
            
        Returns:
            str: Generated response
        """
        try:
            # Combine context and prompt
            full_prompt = f"{context}\n\nQuestion: {prompt}" if context else prompt
            
            # Generate response using Gemini
            if self.client:
                response = self.client.generate_content(full_prompt)
                return response.text
            else:
                return "Error: Gemini API key not configured"
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def chat(self, messages: list) -> str:
        """
        Have a chat conversation with the model.
        
        Args:
            messages (list): List of message dictionaries with 'role' and 'content'
            
        Returns:
            str: Generated response
        """
        try:
            # Prepare messages for Gemini format
            gemini_messages = []
            
            # Add conversation history
            for msg in messages:
                # Convert roles to Gemini format
                role = "user" if msg['role'] == "user" else "model"
                gemini_messages.append({
                    'role': role,
                    'parts': [msg['content']]
                })
            
            # Generate response
            if self.client:
                chat = self.client.start_chat(history=gemini_messages[:-1])  # Exclude the last message
                response = chat.send_message(gemini_messages[-1]['parts'][0])  # Send the last message
                return response.text
            else:
                return "Error: Gemini API key not configured"
        except Exception as e:
            return f"Error in chat: {str(e)}"

# Global instance
gemini_client = GeminiClient()