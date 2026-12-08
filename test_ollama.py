import ollama
import time

MODEL = "qwen3:1.7b"   # tomar chosen model er nam (Task A te ja choose korecho)

messages = [
    {"role": "system", "content": "You are a helpful tutor. Answer briefly."},   # model ke ki bhabe behave korte bolbe
    {"role": "user", "content": "What is java?"},     # tomar proshno
]

start = time.time()
response = ollama.chat(model=MODEL, messages=messages, think=False)
elapsed = time.time() - start

print("Answer:", response.message.content)
print("Time:", round(elapsed, 2), "seconds")

tok_per_sec = response.eval_count / (response.eval_duration / 1_000_000_000)
print("Tokens/sec:", round(tok_per_sec, 2))