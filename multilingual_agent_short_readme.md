# Multilingual AI Agent Project

## Project Overview

This project implements a multilingual AI system that performs three major tasks:

1. Multilingual greeting detection and response generation.
2. Evaluation of the multilingual agent.
3. Speech-to-text and translation from native language to English.

The system combines multilingual embeddings, LLM-based response generation, evaluation metrics, and speech translation models.

---

## Colab Notebook Link

https://colab.research.google.com/drive/1ObWyos62KHIaaAERKem7Swi_bu0FTBaM?usp=sharing

---

# Task 1 — Multilingual Greeting Agent

## Objective

The goal of this task was to create a multilingual AI agent that:

- Accepts input in multiple languages.
- Detects whether the input is a greeting.
- Generates a welcome message in the same language.

Supported languages include:

- English (US)
- English (UK)
- Hindi
- Spanish
- French

---

## General Approach

Instead of building separate logic for every language, we used a multilingual semantic embedding approach.

This allowed the system to understand the meaning of greetings across different languages using a single model.

---

## Multilingual Embedding Model

We used:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

### Why this was a good approach

This model converts text from multiple languages into semantic vector embeddings.

Because of this:

- Greetings with similar meanings stay close in vector space.
- The system can understand greetings even if wording changes.
- One model works across many languages.

### Why we did not use separate language-specific models

Using different models for every language would:

- Increase complexity.
- Require language detection first.
- Make scaling difficult.
- Increase memory usage.

The multilingual embedding model solved all of these problems with a single unified approach.

---

## Multilingual Generation Model

We used:

`Qwen/Qwen2.5-0.5B-Instruct`

This model was used to generate greeting replies in the same language as the user.

It was chosen because:

- It supports multilingual text generation.
- It is lightweight.
- It works well in Google Colab.
- It follows instructions effectively.

---

## Greeting Examples (Step 5)

We created multilingual greeting examples such as:

- Hello
- Hola
- Bonjour
- नमस्ते

These examples were converted into embeddings and used as semantic references for greeting detection.

---

## Greeting Detection Logic (Step 6)

When a user message is received:

1. The input is converted into an embedding.
2. Cosine similarity is computed with greeting embeddings.
3. If similarity crosses a threshold, the message is classified as a greeting.

This approach is more flexible than keyword matching.

---

## Testing (Step 9)

The system was tested with multiple languages including:

- English
- Spanish
- French
- Hindi
- Japanese
- Chinese

We also tested non-greeting sentences to verify that the system correctly rejects unrelated inputs.

---

# Task 2 — Evaluation

## Two Types of Evaluation

We performed two evaluations:

1. Greeting Detection Evaluation
2. Semantic Similarity Evaluation

---

## Part A — Greeting Detection Evaluation

We evaluated the greeting classifier using:

- Accuracy
- Precision
- Recall
- F1 Score
- Confusion Matrix

### Simple Meaning of the Metrics

- Accuracy → Overall correctness.
- Precision → How many detected greetings were actually greetings.
- Recall → How many real greetings were successfully detected.
- F1 Score → Balance between precision and recall.

---

## Classification Report

The classification report provides:

- Precision
- Recall
- F1-score
- Support

for both greeting and non-greeting classes.

This helps measure the quality of the classifier.

---

## Part B — Semantic Similarity Evaluation

In this evaluation:

1. The model generates a response.
2. The generated response is compared with the expected response.
3. Semantic similarity is computed using embeddings.

This approach is useful because LLM outputs can vary in wording while still having the same meaning.

---

# Task 3 — Speech-to-Text + Translation

## Objective

The goal of this task was to:

- Convert speech into text.
- Translate native language speech into English.

---

## Speech Recognition Model

We used:

`Whisper Medium`

Whisper was used because it supports:

- Multilingual speech recognition.
- Automatic language understanding.
- Speech translation.

---

## Translation Model

We used:

`facebook/nllb-200-distilled-600M`

### Why NLLB was used

NLLB supports translation across many languages, including Indian languages.

It is useful for multilingual translation tasks and works well for low-resource languages.

---

## Speech-to-Text Transcription (Step 5)

We used Whisper transcription to:

- Read the uploaded audio file.
- Convert speech into native language text.

In our implementation, Tamil speech was transcribed into Tamil text.

---

## Translation to English (Step 6)

We used Whisper translation mode to:

- Convert native language speech directly into English.

This created a complete speech-to-English translation pipeline.

---

# Conclusion

This project demonstrates:

- Multilingual semantic understanding.
- AI-based multilingual response generation.
- Evaluation techniques for AI systems.
- Speech recognition and translation.

The system shows how multilingual AI models can be combined to build practical conversational and speech-processing applications.
