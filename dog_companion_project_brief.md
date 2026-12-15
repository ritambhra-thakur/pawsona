# Pet Dog Companion Chatbot — Project Brief

**Audience:** beginner Python developer  
**Style of help:** you write the code; the assistant explains one step at a time, waits for you to finish, then gives the next step  
**Related completed project:** PDF RAG chatbot in `rag_chatboat`

This document has two jobs:

1. Record **how the first project was built**, so the same teaching method can be used again.
2. Describe the **next project**: an LLM that talks as your real pet dog, using a document you upload about that dog’s life.

---

## 1. How we built the first project (same help you will get next time)

### 1.1 Teaching rules we followed

- The assistant **did not** write the full app for you.
- Work was split into **small steps**.
- After each step you ran the code and reported success or the error.
- Errors were explained in plain language, then you fixed them yourself.
- Secrets (API keys) stayed in `.env` and were never meant to be pasted into chat.

Use this message when you start the next project:

> I am a beginner Python developer. Do not build the project for me. Guide me step by step, wait for me to finish each step, and help me fix errors. The project brief is in `dog_companion_project_brief.md`.

### 1.2 What the first app does

You built a **document RAG chatbot**:

1. Upload a PDF.
2. Extract text page by page.
3. Split text into overlapping chunks.
4. Turn chunks into embeddings with `all-MiniLM-L6-v2` (runs on your computer).
5. Store chunks in ChromaDB.
6. For a question, find the closest chunks.
7. Send those chunks + the question to an LLM.
8. Show the answer and the retrieved sources.

**Stack you ended with**

| Piece | Choice |
|--------|--------|
| Language | Python 3.12 (venv) |
| UI | Streamlit |
| PDF text | PyPDF |
| Embeddings | Sentence Transformers, local |
| Vector DB | ChromaDB |
| LLM API | Groq (OpenAI-compatible SDK) |
| Secrets | `.env` + `python-dotenv` |

Hugging Face Inference Providers was the original plan from the PDF guide. Chat calls returned **402 (payment required)** on a free Hugging Face account, so the LLM was switched to **Groq**. Embeddings stayed local and free.

### 1.3 Steps we actually took

| Step | What you did | What “done” looked like |
|------|----------------|-------------------------|
| 1 | Create/activate venv | `(venv)` in the terminal |
| 1b | Install Python 3.12 with Homebrew | `python --version` → 3.12.x (3.9.6 was too old) |
| 2 | `pip install streamlit chromadb sentence-transformers pypdf openai python-dotenv` | `requirements.txt` created |
| 3 | Hugging Face token + `.env` + `.gitignore` | Keys not committed |
| 4 | `app.py` imports, env load, embedding model, Chroma client | Streamlit page: setup OK |
| 5 | `extract_pdf_text` + `split_text` | Upload PDF → page count + first chunk preview |
| 6 | `process_document` (embed + store) | “Indexed N text chunks” |
| 7 | `retrieve_context` | Search showed matching chunk text + distance |
| 8 | `generate_answer` + Groq | Answer text from the PDF context |

### 1.4 Problems you hit (keep these in mind)

These are normal beginner issues. The next project will likely hit some of the same ones.

| Problem | Cause | Fix you learned |
|---------|--------|-----------------|
| `from openapi import OpenAI` | Wrong package name | `from openai import OpenAI` |
| `os.getenv("HF_Token")` | Env names are case-sensitive | Use `HF_TOKEN` exactly |
| Chroma `PersistentClient` crash on reload | Streamlit reruns the script | Wrap Chroma in `@st.cache_resource` |
| `chanks = []` vs `chunks.append` | Typo | Same variable name everywhere |
| IndentationError | Mixed spaces inside a function | 4 spaces for every line in the function |
| `query_embedding=` | Wrong Chroma argument | `query_embeddings=` (plural) |
| Hugging Face 400 | Old/unavailable model ID | Use a model the provider actually serves |
| Hugging Face 402 | Free plan has no chat credits | Groq (or local Ollama) instead |
| Groq 404 `llama-3.1-8b-instant` | Model retired (Aug 2026) | `openai/gpt-oss-20b` |
| `.env` change had no effect | Streamlit already loaded old env | Restart with `Ctrl+C` then `streamlit run app.py` |

### 1.5 How the next sessions should run

1. Open a **new empty folder** for the dog project (do not mix it into `rag_chatboat` unless you choose to copy files on purpose).
2. Paste the starter message from section 1.1.
3. The assistant gives **Step 1 only**.
4. You run it, then reply “done” or paste the error.
5. Repeat until the dog chat works.

Suggested step order for the dog project is in **section 5**.

---

## 2. Next project: talk to your existing pet dog

### 2.1 Idea in one sentence

Upload a document about **your real dog’s life**. The app retrieves facts from that document, then the LLM replies **in first person as that dog** (as if the dog is talking to you).

This is still RAG. The new part is **persona**: the model must sound like *your* dog, not a generic chatbot.

### 2.2 Who it is for

You, talking to a companion that remembers:

- the dog’s name, breed, age, habits
- how you met
- favorite food, toys, walks, people, places
- funny stories and daily routines
- health notes you choose to include
- how the dog “feels” about you

### 2.3 What success looks like

You should be able to:

1. Upload a PDF (or text file) of the dog’s journey.
2. Click **Process document**.
3. Type something a human would say to their dog, for example:  
   “Do you remember the first day I brought you home?”
4. Get a reply that:
   - is in the **dog’s voice** (I / me / my tail)
   - uses **facts from your document** (names, places, events)
   - says it does not remember if the fact is **not** in the document (instead of inventing a new life story)

### 2.4 What this project is not

- Not a live camera or microphone to the real dog.
- Not veterinary advice. Health text in the PDF is memory, not a diagnosis.
- Not training a new neural network. You reuse embeddings + a hosted or local LLM, like the first app.

---

## 3. Suggested contents of the dog document

The quality of the chat depends on this file more than on extra Python. Write it in simple language. A PDF or `.txt` both work; PDF matches the first project.

Use headings. Include **your dog’s real details**. Example outline:

1. **Identity**  
   Name, nickname, breed/mix, sex, color, size, birthday or age, unique marks.

2. **How we met**  
   Shelter, breeder, street, date, who named them, first night home.

3. **Family and home**  
   People in the house, other pets, favorite human, sleeping spot.

4. **Personality**  
   Brave / shy / clingy / food-driven. What they do when you return. Sounds they make.

5. **Daily routine**  
   Wake time, walks, meals, play, bedtime.

6. **Favorites**  
   Food, treats, toys, games, park, sofa, car rides. Things they dislike (bath, vacuum, thunder).

7. **Life timeline**  
   Short dated stories: first walk, first beach, moving house, a funny accident, a scary vet visit, a proud moment.

8. **How I speak as this dog** (important for the prompt)  
   Write 5–10 sample lines in the dog’s voice, for example:  
   “I wait at the door when I hear your scooter.”  
   Keep it consistent: simple sentences, warm, a bit playful, not a formal essay.

9. **Rules for the chatbot** (optional page)  
   “Never claim I can go to the park today. I only talk about memories in this document.”  
   “If the human asks something I would not know, say I only remember what is in my story.”

**Tips**

- Prefer specific memories (“the red ball under the bed”) over vague praise (“I am a good dog”).
- One story per short paragraph so chunking keeps events together.
- Do not put passwords or other people’s private data in the PDF.
- If the PDF is a **scan/photo**, PyPDF may extract no text. Use a text-based PDF or a `.txt` file.

---

## 4. How the dog app should work

Same two pipelines as the RAG chatbot, with a different prompt.

### 4.1 Ingestion (upload once)

1. You upload the dog-journey document.
2. App extracts text.
3. App chunks text (keep overlap so stories are not cut in half).
4. App embeds chunks and stores them in ChromaDB (a collection named e.g. `dog_memory`).

### 4.2 Chat (every message)

1. You type a message as the human.
2. App embeds the message and retrieves the closest memory chunks.
3. App builds a prompt:
   - **System:** “You are {dog name}. Speak in first person as this dog. Use only the memory below. If it is not in memory, say you don’t remember. Stay kind and in character.”
   - **User:** retrieved memories + the human’s latest line.
4. LLM replies as the dog.
5. UI shows chat bubbles (human vs dog), not only a single search box.

### 4.3 What is new vs the first project

| First project | Dog project |
|---------------|-------------|
| Neutral Q&A assistant | First-person dog persona |
| “Answer from the PDF” | “Remember and speak as this dog” |
| Show sources to the user | Sources can be hidden in an expander (debug) |
| One question / one answer is enough | Chat history in `st.session_state` |
| Any PDF | One dedicated “life story” document |

Optional later extras (only after the basic chat works):

- Dog name and photo in the sidebar
- Clear memory / re-upload document
- Simple dog-like phrases (“woof” used sparingly, not every sentence)
- Save chat history to a file
- Support `.txt` as well as PDF

---

## 5. Step-by-step build plan (assistant guides; you type)

Copy this checklist into the new project chat.

### Step 1 — Folder and Python 3.12 venv

New folder, e.g. `dog_companion`.  
`python3.12 -m venv venv` then `source venv/bin/activate`.  
Done when `python --version` is 3.12.x.

### Step 2 — Install packages

Same as before:

```bash
pip install streamlit chromadb sentence-transformers pypdf openai python-dotenv
pip freeze > requirements.txt
```

### Step 3 — Secrets

`.env`:

```env
GROQ_API_KEY=your_groq_key
LLM_MODEL=openai/gpt-oss-20b
DOG_NAME=YourDogsName
```

`.gitignore`: `.env`, `venv/`, `__pycache__/`, `chroma_db/`

Restart Streamlit after every `.env` change.

### Step 4 — Config only

`app.py`: load env, Groq client (`https://api.groq.com/openai/v1`), cached embedding model, cached Chroma collection `dog_memory`.  
Temporary Streamlit title: “Dog companion — setup OK”.

### Step 5 — Extract + chunk

Reuse `extract_pdf_text` and `split_text`. Test with your dog PDF. Confirm pages and a chunk preview.

### Step 6 — Embed + store

`process_document` into `dog_memory`. Done when you see “Indexed N chunks”.

### Step 7 — Retrieve

`retrieve_context(user_message)`. Test search with a fact you know is in the PDF. Confirm the right story comes back.

### Step 8 — Dog voice (LLM)

`generate_dog_reply(user_message, chunks)`:

- system prompt = persona + “use only memory”
- user prompt = memory + human message
- Groq chat completion

Test: a question whose answer **is** in the PDF, and one whose answer **is not**. The second should be “I don’t remember,” not a made-up story.

### Step 9 — Chat UI

Streamlit `st.chat_message` + `st.session_state.messages`.  
Upload in the sidebar. Main area is the conversation. Optional expander for retrieved memories.

### Step 10 — Polish (optional)

Clear collection on re-upload so old chunks do not mix. Show dog name in the title. Catch API errors and show a short message.

---

## 6. Prompt sketch (you will type this in Step 8)

Adapt names and tone to your dog.

**System**

```text
You are {DOG_NAME}, a real pet dog talking to your human.
Speak in first person (I, me, my).
Use short, warm sentences. You may mention tail, sniff, walk, treat, when it fits.
Use ONLY the MEMORY text. Do not invent people, places, or events.
If MEMORY does not contain the answer, say you do not remember that.
You are not a vet and not a search engine.
```

**User**

```text
MEMORY:
{retrieved chunks}

HUMAN SAYS:
{the typed message}

Reply as the dog.
```

---

## 7. Files for the new project

```text
dog_companion/
  app.py
  .env
  .gitignore
  requirements.txt
  chroma_db/          (created automatically; gitignored)
```

Keep the dog-journey PDF **outside git** if it contains private family details, or put it in a `data/` folder that is gitignored.

---

## 8. Limits (same class of issues as the first app)

- Scanned PDFs need OCR; otherwise extraction is empty.
- Re-uploading without deleting old IDs duplicates memories.
- The model can still slip out of character; tighten the system prompt if that happens.
- Groq model IDs change over time. If you get 404, open [Groq models](https://console.groq.com/docs/models) and put a current chat model ID in `.env`.
- Never commit `.env`.

---

## 9. Start here when you are ready

1. Write the dog-journey document using section 3.  
2. Create folder `dog_companion`.  
3. Open a new Cursor chat in that folder.  
4. Send:

> Beginner Python developer. Do not write the whole project for me. Guide me step by step like the RAG chatbot. Follow `dog_companion_project_brief.md`. Start at Step 1 only (folder + venv). Wait for me before Step 2.

---

## 10. Short recap

- The first project taught you RAG: extract → chunk → embed → store → retrieve → LLM.
- The dog project **reuses that pipeline** and changes the **prompt and UI** so the LLM is your dog, grounded in your document.
- Help should stay **step by step**, with you typing the code and reporting each result.
