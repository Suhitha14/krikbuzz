import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

client = Groq(api_key=GROQ_API_KEY)


def generate_commentary(delivery):
    prompt = f"""
    You are a professional cricket commentator.

    Generate one short and exciting commentary sentence
    for this delivery.

    Batter runs: {delivery.batter_runs}
    Extra runs: {delivery.extra_runs}
    Total runs: {delivery.total_runs}
    Wicket: {delivery.wicket_type or "No wicket"}

    Keep it simple and realistic.
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=100
    )

    return response.choices[0].message.content.strip()

def answer_match_question(question, match_context):

    prompt = f"""
    You are an intelligent cricket match assistant.

    Use the following match information to answer the user's question.

    Match Information:
    {match_context}

    User Question:
    {question}

    Instructions:
    - Give a clear and simple answer.
    - Use only the provided match information.
    - Do not invent statistics or player information.
    - If the information is unavailable, say so.
    - Keep the answer short and relevant.
    """

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3,
        max_tokens=150
    )

    return response.choices[0].message.content.strip()