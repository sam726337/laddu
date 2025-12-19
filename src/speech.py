"""
This Python script provides two main functionalities:

1.  **Text-to-Speech (TTS):** It can take a string of text and convert it into spoken audio.
2.  **Speech-to-Text (STT):** It can listen to audio from your microphone and convert it into a string of text.

Here is a breakdown of how the code works:

**1. Imports:**

*   `import speech_recognition as sr`: This line imports the `speech_recognition` library, which is used for converting speech to text. We give it the shorter alias `sr` to make it easier to use.
*   `import pyttsx3`: This line imports the `pyttsx3` library, which is used for offline text-to-speech conversion.
*   `import vosk`: This line imports the `vosk` library, which is used for offline speech-to-text conversion.
*   `import json`: This line imports the `json` library, which is used to parse the output from the Vosk model.
*   `import os`: This line imports the `os` module, which provides a way to interact with the operating system, such as creating and deleting files.

**2. The `speak()` function:**

*   This function takes a single argument, `text`, which is the string you want to convert to speech.
*   `engine = pyttsx3.init()`: This initializes the `pyttsx3` engine.
*   `engine.say(text)`: This queues the text to be spoken.
*   `engine.runAndWait()`: This plays the queued speech and waits for it to finish.

**3. The `listen()` function:**

*   This function listens for audio from your microphone and tries to convert it to text.
*   `r = sr.Recognizer()`: This creates a `Recognizer` object from the `speech_recognition` library. This object is responsible for recognizing speech.
*   `with sr.Microphone(device_index=0) as source:`: This line accesses your microphone. We are specifically telling it to use the microphone at `device_index=0`, which we identified earlier as your primary microphone.
*   `audio = r.listen(source)`: This line listens for audio from the microphone and stores it in the `audio` variable.
*   `try...except`: This is an error handling block. It "tries" to recognize the speech, but if it fails, it "catches" the error and prevents the program from crashing.
*   `model = vosk.Model("vosk-model-small-en-us-0.15")`: This line loads the Vosk speech recognition model.
*   `rec = vosk.KaldiRecognizer(model, 16000)`: This line creates a `KaldiRecognizer` object, which is used to recognize speech.
*   `rec.AcceptWaveform(audio.get_raw_data())`: This line sends the captured audio to the recognizer.
*   `result = rec.Result()`: This line gets the recognition result from the recognizer.
*   `text = json.loads(result)["text"]`: This line parses the JSON result and extracts the recognized text.
*   `except sr.UnknownValueError:`: This error occurs if the speech recognition service could not understand what you said.
*   `except sr.RequestError as e:`: This error occurs if there is a problem with the connection to the speech recognition service.

**4. The `if __name__ == '__main__':` block:**

*   This is a standard Python construct. The code inside this block will only run when the script is executed directly (not when it's imported as a module into another script).
*   `speak("Hello, I am your speech assistant.")`: This line calls the `speak` function to say a welcome message.
*   `user_input = listen()`: This line calls the `listen` function to capture your speech.
*   `if user_input:`: This checks if the `listen` function returned any text (i.e., it wasn't `None`).
*   `speak(f"You said: {user_input}")`: If you said something that was recognized, this line will say it back to you.
"""

# Import the speech_recognition library and alias it as 'sr'
import speech_recognition as sr

def list_microphones():
    """
    Lists available audio input devices.
    """
    print("Available microphones:")
    for index, name in enumerate(sr.Microphone.list_microphone_names()):
        print(f'  Microphone with name "{name}" found for `Microphone(device_index={index})`')


from gtts import gTTS
import os
import pygame

def speak(text):
    """
    Converts text to speech and plays it.
    """
    tts = gTTS(text=text, lang='en')
    tts.save("temp_audio.mp3")
    pygame.mixer.init()
    pygame.mixer.music.load("temp_audio.mp3")
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()
    os.remove("temp_audio.mp3")

def listen():
    """
    Listens for speech and converts it to text.
    """
    r = sr.Recognizer()
    with sr.Microphone(device_index=0) as source:
        print("Listening...")
        audio = r.listen(source)
        try:
            text = r.recognize_google(audio)
            print(f"You said: {text}")
            return text
        except sr.UnknownValueError:
            print("Sorry, I could not understand what you said.")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None

if __name__ == '__main__':
    list_microphones()
    # Example usage
    speak("Hello, I am your speech assistant made by sameer Sir.")
    user_input = listen()
    if user_input:
        speak(f"You said: {user_input}")
