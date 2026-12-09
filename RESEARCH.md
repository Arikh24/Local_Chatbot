# Research and Technical Documentation

**Project:** FRIDAY – Local LLM Chatbot
**Author:** Arikh
**Repository:** https://github.com/Arikh24/Local_Chatbot

---

## 1. Model Research and Selection

### Hardware constraint
- GPU: NVIDIA RTX 2050 with **4 GB VRAM**, 8 GB system RAM.
- A model runs fastest when it fits **completely in GPU memory**. With 4 GB VRAM, a 4-bit model of about 1–3B parameters is the practical limit.

### Models compared
Both models were run with Ollama on the same laptop, with the same question ("What is Java?"). Numbers are from the second (warm) run.

| | Llama 3.2 3B (`llama3.2:3b`) | Qwen3 1.7B (`qwen3:1.7b`) |
|---|---|---|
| Parameters | 3B | 1.7B (Ollama reports 2.0B including embeddings) |
| Quantization | 4-bit | 4-bit (Q4_K_M) |
| Memory used (`ollama ps`) | 2.9 GB | 1.7 GB |
| CPU / GPU split | 20% CPU / 80% GPU | **100% GPU** |
| Generation speed | 19.17 tokens/s | **62.19 tokens/s** |
| Answer quality (my rating) | 4/5 | 4/5 |
| Notes | Did not fully fit in 4 GB VRAM | Has a "thinking" mode that adds many extra tokens; disabled with `think=False` |

Other small models I looked at (from online guides): `gemma3:1b` (~0.8 GB), `phi4-mini` 3.8B (~2.5 GB), `qwen3:4b` (~2.5 GB).

### Decision: Qwen3 1.7B
- Both models gave similar quality on a simple question (4/5).
- Qwen3 1.7B is small enough to fit **100% in GPU memory**, so it is about **3x faster** (62 vs 19 tokens/s).
- **Trade-off:** a smaller model knows less and makes more mistakes on hard questions. Its thinking mode must be turned off for fast chat replies.
- Limitation of this comparison: quality was judged on only a few questions.

### Inference framework: Ollama
| Option | Why / why not |
|---|---|
| **Ollama (chosen)** | Simple Windows installer, uses the NVIDIA GPU automatically, one command to download a model, official Python library, runs a local server (`localhost:11434`) |
| llama.cpp | Very fast and flexible, but needs manual build/setup and model file management |
| LM Studio | Easy GUI, but it is mainly a desktop chat app; I wanted to build my own app |
| Hugging Face `transformers` | Very flexible, but large downloads and harder to fit into 4 GB VRAM without extra quantization setup |

---

## 2. How the Application Works

```
User (browser, Streamlit UI)
   │  types a message
   ▼
app.py
   ├─ validates input (empty? too long?)
   ├─ adds message to st.session_state.messages (full history)
   ├─ builds messages_to_send = [system prompt] + last 9 messages
   ├─ calls ollama.chat(model="qwen3:1.7b", messages=..., think=False)
   │        │
   │        ▼
   │   Ollama local server (localhost:11434) → Qwen3 1.7B on the GPU
   │        │
   │        ▼
   ├─ shows the answer + response time + tokens/second
   └─ saves the answer in history
```

- **Streamlit reruns the whole script** on every interaction, so the chat history is stored in `st.session_state`, which survives reruns.
- **The LLM is stateless.** It remembers nothing by itself. Memory works because the app sends the conversation history with every request.

## 3. Design Decisions

| Decision | Reason |
|---|---|
| Streamlit for the UI | Pure Python, built-in chat components; fastest to build with my Python level |
| `think=False` | Qwen3's thinking text made simple answers ~10x longer and slower |
| Sliding window memory (`MAX_HISTORY = 9`) | Ollama runs the model with a 4096-token context. Sending only the system prompt + last 9 messages (4 Q&A pairs + current question) keeps requests within the limit and fast. Odd number so the window always starts with a user message |
| System prompt kept separate from the window | Trimming never removes the system prompt, so the model keeps its instructions |
| New chat vs Clear chat | The assessment does not define the difference. **Clear chat** keeps the current custom system prompt; **New chat** resets everything to the default |
| Remove the user message if the model call fails | Keeps history consistent (no two user messages in a row) |
| `MAX_CHARS = 4000` | ~1 token ≈ 4 English characters, so 4000 characters ≈ 1000 tokens. This leaves room for the system prompt, history and answer in 4096 tokens. Too-long messages get a warning instead of being silently cut by Ollama |

## 4. Prompt Engineering

The system prompt can be edited in the sidebar. I tested three prompts with the same three questions (Clear chat before each prompt). Screenshots are in `screenshots/`.

**Prompts:**
1. Default: `You are a helpful assistant. Answer briefly.`
2. Teacher: `You are a friendly teacher explaining to a 10-year-old. Use very simple words and one real-life example.`
3. Python-only: `You are a Python tutor. Only answer Python questions. For anything else, reply exactly: "Sorry, I can only help with Python." Answer in at most 3 bullet points.`

| Prompt | "What is recursion?" | "What is the capital of Australia?" | "How many letter r are in strawberry?" |
|---|---|---|---|
| 1. Default | Short, correct | Canberra (correct) | **"1 r" – wrong** (correct: 3) |
| 2. Teacher | Simple and long, offered a "recursion game" | Canberra, but described it as "a big city in the middle of Australia" (**inaccurate**) | Spelled the word letter by letter and answered **3 (correct)**, but gave **wrong letter positions** |
| 3. Python-only | Exactly 3 bullet points | Refused with the exact required text | **Did not refuse** (not a Python question) and answered **"1 r" – wrong** |

**How the prompts affected responses**
- The system prompt strongly controls **style, length and format**: prompt 1 gave short answers, prompt 2 long and friendly ones with emojis, prompt 3 followed the bullet format and the refusal rule.
- **Incorrect responses:** the model said "strawberry" has 1 "r". LLMs read **tokens** (e.g. "straw" + "berry"), not single letters, so counting letters is hard for them. With prompt 2 the model spelled the word out first and got the right count, which shows that step-by-step reasoning can improve accuracy, although its reasoning (letter positions) was still wrong.
- A small 1.7B model follows instructions **inconsistently**: prompt 3 refused one off-topic question but answered another.
- After "New chat", when I asked about the previous conversation, the model correctly had no memory of it but still **made up an answer** (hallucination) instead of saying it did not know.

## 5. Performance

**Setup:** Qwen3 1.7B (2.0B parameters total, Q4_K_M 4-bit, ~1.4 GB on disk, 1.7 GB in memory, 100% GPU, context 4096 at runtime / 40960 maximum) on AMD Ryzen 5 7535HS, NVIDIA RTX 2050 4 GB, 8 GB RAM, Windows 11.

Measured inside the app (time from sending the request to receiving the full answer; tokens/s = `eval_count / eval_duration`):

| Run | Type | Response time | Tokens/second |
|---|---|---|---|
| 1 | Cold start (first request after loading) | 9.67 s | 51.4 |
| 2 | Warm | 1.02 s | 67.6 |
| 3 | Warm | 1.27 s | 65.7 |
| 4 | Warm | 1.54 s | 66.1 |
| 5 | Warm | 3.03 s | 66.4 |
| **Average (warm)** | | **1.72 s** | **66.5** |

**Observations**
- Tokens/second stays almost constant (~66), so **response time mainly depends on answer length** (run 5 had a longer answer).
- The **first request is much slower** (~10 s) because the model is loaded into GPU memory. Ollama also unloads the model after 5 minutes without requests, which causes another cold start.

**Suggested improvement**
1. **Warm-up on startup:** send one small request when the app starts (with a "Loading model..." message), and set `keep_alive="30m"` so Ollama keeps the model in memory. Users would then never wait for the ~10 s cold start.
2. **Streaming responses** (`stream=True`): total time stays the same, but the user sees the first words immediately.

## 6. Testing

| # | Scenario | Steps | Expected | Actual | Problem found / Fix |
|---|---|---|---|---|---|
| 1 | Normal conversation | "What is recursion?" | Correct short answer | Correct short answer, ~1–1.5 s | – |
| 2 | Follow-up (memory) | "What is Python?" → "Who created it?" | Model understands "it" = Python | Understood correctly | – |
| 3 | Empty message | Send only spaces | App should not send it to the model | **Before fix:** model replied "I'm here to help! Let me know how I can assist you." **After fix:** warning "Please type a message." | Added `.strip()` check before sending |
| 4 | Long message | Paste a full Wikipedia article + "Summarize this in 3 lines." | App handles it without crashing; input should fit the context window | Warning "Message is too long (N characters)" | Added `MAX_CHARS = 4000` check |
| 5 | Model connection failure | Quit Ollama, send a message | Friendly error, no crash | "Cannot connect to Ollama. Please make sure Ollama is running." | **Bug found:** the failed user message stayed in history, so after restarting Ollama there were two user messages in a row. Fixed by removing it with `messages.pop()` |
| 6 | New chat isolation | Chat → New chat → "What did I ask before?" | No memory of old chat | No memory, but model invented an answer | Model limitation (hallucination), documented |
| 7 | History trimming | `MAX_HISTORY = 3`, "My name is Arikh." → 2 other questions → "What is my name?" | Model forgets the name | Model forgot the name (trimming works) | Shows the trade-off of the sliding window; reset to `MAX_HISTORY = 9` after the test |
| 8 | Wrong model name | `MODEL = "abc"`, send "hi" | Model error message, no crash | Red "Model error: ..." message (model not found), no crash | Handled by `except ollama.ResponseError` |

## 7. How I Used AI Tools

I used **Claude (Anthropic)** as a mentor during development. I asked it to:
- explain the assessment and LLM concepts (tokens, context window, system prompt, quantization) in simple Bangla,
- give one task at a time with a step-by-step plan and code skeletons,
- review my code and point out bugs,
- give bigger hints or full corrected code when I was stuck (for example indentation errors and the final input-validation code),
- draft the tables and structure of this documentation from my own test results.

I ran every test myself, and the measurements, screenshots and experiment results are from my own laptop. I reviewed all AI-provided code and can explain each line.

**Significant prompts used (translated from Banglish):**
1. *"Act as my patient AI/LLM mentor. I have never worked with LLMs. Read the assessment and explain in simple Bangla what they want, which concepts I need, make a 2-day hourly plan, and for each task give: what and why, the concept, steps, a code skeleton or hint but not the full solution. I will write the code and you review it. Give hints when I'm stuck, not direct answers."*
2. *"The code is showing an error, check it and give me the full code."* (used when indentation and duplicate-line errors appeared after adding input validation)

## 8. Problems Encountered and Solutions

| Problem | Solution |
|---|---|
| First request took 46 s – 2 min to process a short prompt | Found it was a one-time warm-up; later requests were fast. Documented and suggested warm-up + `keep_alive` |
| Qwen3 printed long "Thinking..." text | Used `--think=false` in the terminal and `think=False` in code |
| Python was not installed; typing `python` installed 3.15.2 through the Windows Python install manager | Checked that all packages (including `pyarrow`) install on 3.15 |
| Packages installed globally because the virtual environment was not active | Recreated the venv inside the project folder and checked for `(venv)` before installing |
| VS Code found an unrelated Git repository in a parent folder ("unsafe repository") | Ran `git init` inside the project folder to create its own repository; did not touch the parent repo |
| Indentation errors after pasting code | Fixed alignment of `if/else` and `try` blocks |
| Hardcoded speed numbers instead of calculating them | Calculated `elapsed` and `tokens/s` in code from `time.time()` and Ollama's `eval_count` / `eval_duration` |
| Streamlit warning when a widget has both a default value and a Session State value | Initialized `system_prompt` in `st.session_state` and removed `value=` from the text area |

## 9. Known Limitations and Possible Improvements

**Limitations**
- A 1.7B model makes factual mistakes, cannot count letters reliably, follows instructions inconsistently and sometimes hallucinates.
- The sliding window drops old messages, so the model forgets information from early in a long conversation.
- Chat history is lost on page refresh or app restart (kept only in `st.session_state`).
- The length limit counts characters, not real tokens.
- No streaming: the user waits for the full answer.
- Cold start of ~10 s on the first message.
- Tested only on one Windows laptop; model quality judged on a small number of questions.

**Possible improvements**
- Warm-up request + `keep_alive` (see Performance).
- Streaming responses.
- Summarize old messages instead of dropping them.
- Save and restore conversations (e.g. JSON file).
- Count tokens instead of characters.
- Let the user choose the model and generation settings (temperature) in the sidebar.

## 10. References

- Ollama: https://ollama.com
- Ollama model library – Qwen3: https://ollama.com/library/qwen3
- Ollama docs – Thinking: https://docs.ollama.com/capabilities/thinking
- Ollama Python library: https://github.com/ollama/ollama-python
- Streamlit chat elements: https://docs.streamlit.io/develop/api-reference/chat
- Streamlit Session State: https://docs.streamlit.io/develop/api-reference/caching-and-state/st.session_state
- Best Ollama models for 4 GB VRAM (PromptQuorum): https://www.promptquorum.com/prompt-bites/best-ollama-models-4gb-vram
- Best Ollama models 2026 (MorphLLM): https://www.morphllm.com/best-ollama-models
