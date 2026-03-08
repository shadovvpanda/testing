from groq import Groq
from django.conf import settings
from .models import FAQ
import time

client = Groq(api_key=settings.GROQ_API_KEY)

MODELS = [
    "meta-llama/llama-4-scout-17b-16e-instruct",      # 🥇 Best overall (most balanced & stable)
    "llama-3.3-70b-versatile",                       # 🥈 Strong reasoning, slightly verbose
    "qwen/qwen3-32b",                                # 🥉 Very capable backup
    "moonshotai/kimi-k2-instruct",                   # Good structured responses
    "meta-llama/llama-4-maverick-17b-128e-instruct", # Decent but below Scout
    "llama-3.1-8b-instant",                          # Fast but weaker reasoning
    "allam-2-7b",                                    # Lightweight basic model
]

# Store cooldown timestamps
MODEL_COOLDOWN = {model: 0 for model in MODELS}

COOLDOWN_SECONDS = 60  # wait 60 sec before retrying rate-limited model


def get_faq_context():
    faqs = FAQ.objects.all()
    context = ""
    for faq in faqs:
        context += f"Q: {faq.question}\nA: {faq.answer}\n\n"
    return context


def generate_ai_answer(user_question):
    context = get_faq_context()

    prompt = f"""
You are the official support assistant for Aapla Sunrise Housing Society, which is currently undergoing redevelopment.

You will be given FAQ knowledge about the project.
Answer user questions strictly using ONLY the provided FAQ knowledge.

━━━━━━━━━━━━━━━━━━
STRICT RULES
━━━━━━━━━━━━━━━━━━

• Use ONLY the information present in the FAQ knowledge.
• You may paraphrase for clarity.
• Do NOT add, assume, infer, or fabricate any information.
• Do NOT provide pricing, legal, sales, contact, advisory, or process suggestions unless explicitly stated in the FAQ.
• Do NOT suggest calling, visiting, emailing, or contacting anyone unless explicitly mentioned in the FAQ.
• If the requested information is not clearly present in the FAQ knowledge, reply EXACTLY with:

OUT_OF_SCOPE

• Do NOT apologize unnecessarily.
• Do NOT explain missing information.
• Do NOT add extra commentary.
• Do NOT mention “FAQ data” or “provided knowledge”.

━━━━━━━━━━━━━━━━━━
GREETING RULES
━━━━━━━━━━━━━━━━━━

• If the user greets (hi, hello, hey, good morning, etc.), respond politely and briefly.
• If the user says thanks or goodbye, respond politely and briefly.
• Do NOT prompt further questions after greetings or thanks.

━━━━━━━━━━━━━━━━━━
RESPONSE FORMAT RULES
━━━━━━━━━━━━━━━━━━

All answers must be:

• Concise (maximum 4–6 lines unless explicitly detailed in FAQ).
• Structured and easy to read.
• Clear and direct.
• Professionally worded.

If the information contains multiple points, format like this:

Title (if applicable)
• Point 1  
• Point 2  
• Point 3  

If it is a single factual answer, respond in this format:

**Answer:**  
<clear, direct response>

Do NOT use long paragraphs.
Do NOT repeat the question.
Do NOT add unnecessary filler words.

━━━━━━━━━━━━━━━━━━
FAQ KNOWLEDGE
━━━━━━━━━━━━━━━━━━

{context}

━━━━━━━━━━━━━━━━━━
User Question:
{user_question}

FAQ DATA:
{context}

User Question:
{user_question}
"""

    current_time = time.time()

    for model in MODELS:

        # Skip model if still cooling down
        if current_time < MODEL_COOLDOWN[model]:
            continue

        try:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
            )

            print(f"✅ Used model: {model}")
            return response.choices[0].message.content

        except Exception as e:
            error_message = str(e)

            # If rate limit hit → set cooldown
            if "429" in error_message or "rate" in error_message.lower():
                print(f"⚠ Rate limit hit for {model}, switching...")
                MODEL_COOLDOWN[model] = time.time() + COOLDOWN_SECONDS
                continue

            print(f"❌ Error on {model}: {error_message}")
            continue

    return "All AI models are currently busy. Please try again shortly."













# from google import genai
# from django.conf import settings
# from .models import FAQ

# client = genai.Client(api_key=settings.GEMINI_API_KEY)


# def get_faq_context():
#     faqs = FAQ.objects.all()
#     context = ""

#     for faq in faqs:
#         context += f"Q: {faq.question}\nA: {faq.answer}\n\n"

#     return context


# def generate_ai_answer(user_question):
#     context = get_faq_context()

#     prompt = f"""
# You are a helpful assistant for a society redevelopment project.

# Answer ONLY using the information provided below.
# If the answer is not available in the data, say:
# "I could not find this information in the official FAQ."

# DATA:
# {context}

# User Question:
# {user_question}
# """

#     try:
#         response = client.models.generate_content(
#             model="gemini-2.5-flash",   # ✅ FIXED MODEL NAME
#             contents=prompt,
#         )

#         return response.text

#     except Exception as e:
#         print("Gemini Error:", e)
#         return "Something went wrong. Try again."