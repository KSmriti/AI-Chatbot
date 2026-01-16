import nltk
from nltk.chat.util import Chat, reflections
from transformers import AutoModelForQuestionAnswering, AutoTokenizer, pipeline
import re
import wikipediaapi
import google.generativeai as genai

# Tokenizing text
nltk.download('punkt')

# Define patterns and responses for the chatbot
patterns = [
    (r'What is your name?', ['I am your AI tutor chatbot.']),
    (r'Hello', ['Hello!', 'Hi there!', 'Greetings!', 'Nice to meet you!']),
    (r'How are you?', ['I am doing great, thank you!', 'I am fine, thank you!']),
    (r'(.*) Newton(.*) First Law(.*)', ["Newton's First Law states that an object at rest stays at rest and an object in motion stays in motion unless acted upon by an external force."]),
    (r'(.*) three states of matter(.*)', ["The three main states of matter are solid, liquid, and gas."]),
    (r'(.*) structure of (an|the)? atom(.*)', ["An atom consists of a nucleus containing protons and neutrons, surrounded by electrons in orbitals."]),
    (r'(.*) chemical formula of water(.*)', ["The chemical formula of water is H2O, consisting of two hydrogen atoms and one oxygen atom."]),
    (r'(.*) photosynthesis(.*)', ["Photosynthesis is the process by which green plants convert sunlight, water, and carbon dioxide into energy (glucose) and oxygen."]),
    (r'(.*)', ["I can only answer science-related questions. Try asking about physics, chemistry, or biology."]),
]


# Create a Chatbot instance
nltk_chatbot = Chat(patterns, reflections)

# Load BERT for Science Question Answering
model_name = "deepset/roberta-base-squad2"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForQuestionAnswering.from_pretrained(model_name)
qa_pipeline = pipeline("question-answering", model=model, tokenizer=tokenizer)

# Provide Science Context for BERT
science_context = """
### Physics ###
Newton's First Law states that an object at rest stays at rest and an object in motion stays in motion unless acted upon by an external force.
Newton's Second Law states that force equals mass times acceleration (F = ma).
Newton's Third Law states that for every action, there is an equal and opposite reaction.
Gravity is a force that attracts objects toward one another, and its strength depends on mass and distance.
The speed of light in a vacuum is approximately 299,792,458 meters per second.

### Chemistry ###
Water's chemical formula is H2O, meaning it consists of two hydrogen atoms and one oxygen atom.
The periodic table organizes elements based on their atomic number and properties.
A chemical reaction occurs when substances interact to form new substances with different properties.
Acids have a pH less than 7, bases have a pH greater than 7, and neutral substances have a pH of 7.
Photosynthesis is a process in which plants convert carbon dioxide, water, and sunlight into glucose and oxygen.

### Biology ###
Cells are the basic building blocks of life, and they can be prokaryotic or eukaryotic.
DNA (Deoxyribonucleic Acid) carries genetic instructions for growth, development, and reproduction.
Mitosis is the process by which a cell divides into two identical daughter cells.
Evolution is the process by which organisms change over time due to natural selection.
The human heart has four chambers: the left atrium, right atrium, left ventricle, and right ventricle.

### Earth & Space Science ###
The Earth orbits the Sun once every 365.25 days, causing seasons.
The Moon affects Earth's tides due to gravitational forces.
A black hole is a region in space with gravitational pull so strong that nothing can escape it.
The universe is expanding, as discovered by Edwin Hubble.
Plate tectonics explains the movement of Earth's lithospheric plates, leading to earthquakes and volcanic activity.
"""

wiki_wiki = wikipediaapi.Wikipedia("en")
def fetch_wikipedia_summary(query):
    """Fetch the first few lines of a Wikipedia page related to the query."""
    page = wiki_wiki.page(query)

    if page.exists():
        return page.summary[:500]  # Return first 500 characters for brevity
    else:
        return "I couldn't find relevant information. Try asking something else."

# Set up Gemini API key
genai.configure(api_key="AIzaSyA6AzDW7n4kej_P7X4gss3pFZgwkQwIxdg")

# Function to get response from Gemini
def get_gemini_response(user_input):
    try:
        model = genai.GenerativeModel("gemini-pro")
        response = model.generate_content(user_input)
        return response.text
    except Exception as e:
        return "Sorry, I couldn't process your request."


def preprocess_question(user_input):
    """Preprocess question to make it more understandable for BERT"""
    user_input = user_input.lower().strip()
    user_input = re.sub(r"what's", "what is", user_input)
    user_input = re.sub(r"state ", "explain ", user_input)  # Converts "state Newton's Law" → "explain Newton's Law"
    return user_input


def get_chatbot_response(user_input):
    user_input = preprocess_question(user_input)

    # 1. Check rule-based NLTK chatbot
    nltk_response = nltk_chatbot.respond(user_input)
    if nltk_response and "I can only answer" not in nltk_response:
        return nltk_response  

    # 2. Use BERT model for question answering
    response = qa_pipeline(question=user_input, context=science_context)
    if response["score"] > 0.5:
        return response["answer"]

    # 3. If BERT fails, fetch from Wikipedia
    wiki_response = fetch_wikipedia_summary(user_input)
    if "I couldn't find relevant information" not in wiki_response:
        return wiki_response

    # 4. If Wikipedia fails, use Gemini
    return get_gemini_response(user_input)