# FRIDAY – Local LLM Chatbot

A simple chatbot that runs a Large Language Model **fully on my own laptop**, with no cloud AI API.
Built with **Ollama** (local inference) and **Streamlit** (web UI) for the Enyx Digital AI Engineering Intern technical assessment.

- Model: **Qwen3 1.7B** (`qwen3:1.7b`, 4-bit `Q4_K_M`)
- Works **offline** after the model is downloaded once
- Research, testing and performance results: see [RESEARCH.md](RESEARCH.md)
- 🎥 **Demo video:** https://youtu.be/LplpnBnEsjs?si=WKCtoZnFjg65MCJI

---

## Features

- Send messages and receive AI-generated responses
- Conversation history shown in the chat
- **New chat**: starts a fresh conversation and resets the system prompt to the default
- **Clear chat**: deletes the messages but keeps the current system prompt
- Loading indicator ("Thinking...") while the model is generating
- Customizable **system prompt** in the sidebar
- Conversation memory: the model understands follow-up questions
- Long-history management: only the system prompt + the last 9 messages are sent to the model
- Response time and tokens/second shown under every answer
- Error handling: Ollama not running, model errors, unexpected errors, empty messages, messages that are too long

## Tech Stack

| Part            | Tool                              | Version used                          |
| --------------- | --------------------------------- | ------------------------------------- |
| Language        | Python                            | 3.15.2                                |
| Local inference | Ollama                            | TODO: run `ollama version is 0.40.21` |
| Model           | Qwen3 1.7B (`qwen3:1.7b`, Q4_K_M) |
| UI              | Streamlit                         | 1.68.0                                |
| Ollama client   | `ollama` Python library           | 0.6.5                                 |

## Hardware Tested On

- CPU: AMD Ryzen 5 7535HS
- GPU: NVIDIA GeForce RTX 2050 (4 GB VRAM)
- RAM: 8 GB
- OS: Windows 11

## Installation

### 1. Install Ollama and download the model

1. Download and install Ollama from https://ollama.com
2. Open a terminal and download the model (about 1.4 GB, needed only once):
   ```
   ollama pull qwen3:1.7b
   ```

### 2. Get the code

```
git clone https://github.com/Arikh24/Local_Chatbot.git
cd Local_Chatbot
```

### 3. Create a virtual environment and install packages

```
python -m venv venv
.\venv\Scripts\Activate.ps1        # Windows PowerShell
# source venv/bin/activate         # macOS / Linux
pip install -r requirements.txt
```

If PowerShell blocks the activate script, run once:
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Running the App

1. Make sure Ollama is running (Ollama app open in the taskbar, or `ollama serve` in a terminal).
2. Start the chatbot:
   ```
   streamlit run app.py
   ```
3. The browser opens at `http://localhost:8501`.

Note: the **first** message after starting takes about 10 seconds because the model is loaded into GPU memory. Later messages take about 1–2 seconds.

## Configuration

Settings are constants at the top of `app.py`:

| Setting         | Default                                        | Meaning                                                                      |
| --------------- | ---------------------------------------------- | ---------------------------------------------------------------------------- |
| `MODEL`         | `qwen3:1.7b`                                   | ollama version is 0.40.21                                                    |
| `SYSTEM_PROMPT` | `You are a helpful assistant. Answer briefly.` | Default system prompt                                                        |
| `MAX_HISTORY`   | `9`                                            | Number of recent messages sent to the model (4 Q&A pairs + current question) |
| `MAX_CHARS`     | `4000`                                         | Maximum length of one user message                                           |

## Project Structure

```
Local_Chatbot/
├── app.py              # Streamlit chatbot
├── test_ollama.py      # Small script to test the model and measure speed
├── requirements.txt    # Python packages
├── README.md
├── RESEARCH.md         # Research, design decisions, testing and performance
└── screenshots/        # Prompt experiment and test screenshots
```

## Troubleshooting

| Problem                                  | Fix                                                                      |
| ---------------------------------------- | ------------------------------------------------------------------------ |
| "Cannot connect to Ollama"               | Start Ollama (open the app or run `ollama serve`)                        |
| `Model error: model "..." not found`     | Run `ollama pull qwen3:1.7b`                                             |
| First answer is very slow                | Normal: the model is loading. Next answers are fast                      |
| `ModuleNotFoundError`                    | Activate the virtual environment, then `pip install -r requirements.txt` |
| `python app.py` shows warnings and no UI | Use `streamlit run app.py`                                               |

## Offline Use

After `ollama pull qwen3:1.7b` and `pip install -r requirements.txt`, the app needs no internet.
All inference runs locally through Ollama at `http://localhost:11434`.
