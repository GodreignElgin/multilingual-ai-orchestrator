# ============================================
# STEP 1 — INSTALL DEPENDENCIES
# ============================================

!pip -q install sentence-transformers transformers torch accelerate

# ============================================
# STEP 2 — IMPORT LIBRARIES
# ============================================

from sentence_transformers import SentenceTransformer, util
from transformers import pipeline
import torch

# ============================================
# STEP 3 — LOAD EMBEDDING MODEL
# ============================================

# Multilingual semantic embedding model
embedding_model = SentenceTransformer(
    'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'
)

print("Embedding model loaded.")

# ============================================
# STEP 4 — LOAD SMALL MULTILINGUAL LLM
# ============================================

# Lightweight multilingual instruction model
generator = pipeline(
    "text-generation",
    model="Qwen/Qwen2.5-0.5B-Instruct",
    device_map="auto"
)

print("Generation model loaded.")

# ============================================
# STEP 5 — CREATE GREETING INTENT EXAMPLES
# ============================================

greeting_examples = [
    "hello",
    "hi",
    "hey",
    "good morning",
    "good evening",
    "nice to meet you",
    "greetings",
    "hola",
    "bonjour",
    "namaste",
    "नमस्ते",
    "hola amigo",
    "bonjour monsieur"
]

# Convert all greeting examples into embeddings
greeting_embeddings = embedding_model.encode(
    greeting_examples,
    convert_to_tensor=True
)

print("Greeting embeddings created.")

# ============================================
# STEP 6 — GREETING DETECTION FUNCTION
# ============================================

def is_greeting(user_input, threshold=0.60):

    # Convert user input into embedding
    input_embedding = embedding_model.encode(
        user_input,
        convert_to_tensor=True
    )

    # Compare against greeting embeddings
    cosine_scores = util.cos_sim(
        input_embedding,
        greeting_embeddings
    )

    # Get best similarity score
    best_score = torch.max(cosine_scores).item()

    print(f"Similarity Score: {best_score:.4f}")

    return best_score >= threshold

# ============================================
# STEP 7 — RESPONSE GENERATION FUNCTION
# ============================================

def generate_greeting_reply(user_input):

    prompt = f"""
You are a multilingual assistant.

The user message is a greeting.

Reply warmly and naturally in the SAME language as the user.

User: {user_input}

Assistant:
"""

    output = generator(
        prompt,
        max_new_tokens=40,
        temperature=0.7,
        do_sample=True
    )

    generated_text = output[0]["generated_text"]

    # Extract assistant reply
    reply = generated_text.split("Assistant:")[-1].strip()

    return reply

# ============================================
# STEP 8 — MAIN AGENT FUNCTION
# ============================================

def multilingual_greeting_agent(user_input):

    print(f"\nUser Input: {user_input}")

    greeting_detected = is_greeting(user_input)

    if greeting_detected:

        print("Greeting detected.\n")

        reply = generate_greeting_reply(user_input)

        print("Assistant Reply:")
        print(reply)

    else:

        print("Not detected as greeting.")

# ============================================
# STEP 9 — TEST THE SYSTEM
# ============================================

multilingual_greeting_agent("Hello there")

multilingual_greeting_agent("Hola amigo")

multilingual_greeting_agent("Bonjour monsieur")

multilingual_greeting_agent("नमस्ते दोस्त")

multilingual_greeting_agent("What is the weather today?")

multilingual_greeting_agent("こんにちは。")

multilingual_greeting_agent("今日の天気はどうですか？")

multilingual_greeting_agent("你好")

multilingual_greeting_agent("שלום")

multilingual_greeting_agent("გამარჯობა")


multilingual_greeting_agent("प्रणाम")

!pip -q install scikit-learn matplotlib seaborn

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

import seaborn as sns
import matplotlib.pyplot as plt

test_inputs = [
    "hello",
    "hey there",
    "good morning",
    "hola amigo",
    "bonjour",
    "नमस्ते",
    "nice to meet you",

    "what is the weather today",
    "calculate 5+5",
    "who are you",
    "tell me a joke",
    "python programming"
]

# 1 = greeting
# 0 = non-greeting

ground_truth = [
    1,1,1,1,1,1,1,
    0,0,0,0,0
]

predictions = []

for text in test_inputs:

    pred = is_greeting(text)

    predictions.append(int(pred))

accuracy = accuracy_score(ground_truth, predictions)
precision = precision_score(ground_truth, predictions)
recall = recall_score(ground_truth, predictions)
f1 = f1_score(ground_truth, predictions)

print(f"Accuracy  : {accuracy:.4f}")
print(f"Precision : {precision:.4f}")
print(f"Recall    : {recall:.4f}")
print(f"F1 Score  : {f1:.4f}")

print(classification_report(
    ground_truth,
    predictions,
    target_names=["Non-Greeting", "Greeting"]
))

cm = confusion_matrix(ground_truth, predictions)

plt.figure(figsize=(6,5))

sns.heatmap(
    cm,
    annot=True,
    fmt='d',
    cmap='Blues',
    xticklabels=["Non-Greeting", "Greeting"],
    yticklabels=["Non-Greeting", "Greeting"]
)

plt.xlabel("Predicted")
plt.ylabel("Actual")
plt.title("Confusion Matrix")

plt.show()

evaluation_pairs = [

    {
        "input": "Hello",
        "expected": "Hello! Nice to meet you."
    },

    {
        "input": "Hola amigo",
        "expected": "¡Hola! Encantado de verte."
    },

    {
        "input": "Bonjour",
        "expected": "Bonjour! Ravi de vous rencontrer."
    },

    {
        "input": "नमस्ते",
        "expected": "नमस्ते! आपसे मिलकर खुशी हुई।"
    }
]

scores = []

for sample in evaluation_pairs:

    user_input = sample["input"]
    expected = sample["expected"]

    generated = generate_greeting_reply(user_input)

    emb1 = embedding_model.encode(
        expected,
        convert_to_tensor=True
    )

    emb2 = embedding_model.encode(
        generated,
        convert_to_tensor=True
    )

    similarity = util.cos_sim(emb1, emb2).item()

    scores.append(similarity)

    print("="*50)
    print(f"Input      : {user_input}")
    print(f"Expected   : {expected}")
    print(f"Generated  : {generated}")
    print(f"Similarity : {similarity:.4f}")

average_similarity = sum(scores) / len(scores)

print(f"\nAverage Semantic Similarity: {average_similarity:.4f}")

!pip -q install openai-whisper transformers sentencepiece
!apt -qq install ffmpeg -y

import whisper

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

from google.colab import files

stt_model = whisper.load_model("medium")

print("Whisper model loaded.")

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

model_name = "facebook/nllb-200-distilled-600M"

tokenizer = AutoTokenizer.from_pretrained(model_name)

model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

print("NLLB model loaded.")

stt_model = whisper.load_model("medium")

print("Whisper model loaded.")

uploaded = files.upload()

audio_file = "tamil.mp3"

result = stt_model.transcribe(audio_file)

tamil_text = result["text"]

print("Detected Tamil Text:")
print(tamil_text)

result = stt_model.transcribe(
    "/content/tamil.mp3",
    task="translate"
)

print(result["text"])



