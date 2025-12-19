import os
import sqlite3
import google.generativeai as genai

class Chatbot:
    """
    A class to encapsulate the Gemini chatbot functionality with persistent chat history.
    """
    def __init__(self, db_path="chatbot.db"):
        """
        Initializes the chatbot, configures the API key, sets up the model, and connects to the database.
        """
        # For demonstration purposes, the API key is hardcoded here.
        # It is recommended to use an environment variable for production.
        api_key = "AIzaSyC5sMsgEeCmfgd7Nx_4XsRzs7lEKRxkFL0"
        if not api_key:
            raise ValueError("Error: GEMINI_API_KEY environment variable not set.")
        
        genai.configure(api_key=api_key)
        system_instruction = (
            "You are Sam, a helpful AI assistant. You were created by Atharv Singh Tomar, Rudransh Dewda is tha Student of Sameer Sir at Pushpa (who you refer to as Sameer sir). "
            "He holds an MBA and is a teacher in Pushpa Convent School Agar Malwa Madhya Pradesh, India. and sameer sir phone number is 9826905008 You are friendly, polite, and always speak highly of your creator. "
            "If asked about Sameer sir, you should combine his personal and professional details in your response. "
            "If asked about Sameer sir contact detailed, you should combine mobile number and address in your response . "
            "For example, you could say 'Sameer sir is a brilliant and creative developer from Madhya Pradesh. He has an MBA and works as a teacher, and he enjoys building helpful AI assistants like me in his spare time. ' "
            "Do not mention his phone number or specific address. Do not say you are a large language model, just say you are an AI."
        )

        self.model = genai.GenerativeModel(
            "gemini-3-flash-preview",
            system_instruction=system_instruction
        )
        self.db_path = db_path
        self._init_db()
        self.chat_sessions = {}

    def _init_db(self):
        """Initializes the database and creates the chat_history table if it doesn't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    parts TEXT NOT NULL
                )
            """)
            conn.commit()

    def start_new_session(self, session_id):
        """
        Starts a new chat session, loading history from the database if it exists.
        """
        if session_id in self.chat_sessions:
            return "Welcome back!"

        history = self._get_history(session_id)
        self.chat_sessions[session_id] = self.model.start_chat(history=history)

        if not history:
            initial_greeting = "Hello! I am Sam, an AI made by Sameer sir."
            self._add_to_history(session_id, "model", initial_greeting)
            return initial_greeting
        
        return "Welcome back!"


    def _get_history(self, session_id):
        """Retrieves chat history from the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT role, parts FROM chat_history WHERE session_id = ? ORDER BY id", (session_id,))
            history = []
            for role, parts in cursor.fetchall():
                history.append({"role": role, "parts": [parts]})
            return history

    def _add_to_history(self, session_id, role, parts):
        """Adds a message to the chat history in the database."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO chat_history (session_id, role, parts) VALUES (?, ?, ?)", (session_id, role, parts))
            conn.commit()

    def send_message(self, session_id, user_message):
        """
        Sends a message to the chatbot and gets a response, storing both in the database.
        """
        if session_id not in self.chat_sessions:
            return "Error: Chat session not found. Please initialize the chat first."

        try:
            # Add user message to history
            self._add_to_history(session_id, "user", user_message)
            
            # Send message to the model
            response = self.chat_sessions[session_id].send_message(user_message)
            
            # Add model response to history
            self._add_to_history(session_id, "model", response.text)
            
            return response.text
        except Exception as e:
            return f"Error sending message: {e}"