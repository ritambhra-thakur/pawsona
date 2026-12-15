import os
import re
import streamlit as st
import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from  pypdf import PdfReader
from chromadb.utils import embedding_functions
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
DOG_NAME = os.getenv("DOG_NAME", "Stella")
MEMORY_FILE = os.getenv("MEMORY_FILE")
ALLOW_UPLOAD = os.getenv("ALLOW_UPLOAD", "true") == "true"

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is missing. Check your .env file.")
    st.stop()

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",

)



@st.cache_resource
def get_collection():
    chroma_client = chromadb.PersistentClient(path="chroma_db")
    embedder = embedding_functions.DefaultEmbeddingFunction()
    return chroma_client.get_or_create_collection(
        name="dog_memory",
        embedding_function=embedder,)

collection = get_collection() 

def extract_pdf_text(uploadded_file):
    reader = PdfReader(uploadded_file)
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        pages.append(text)
    return pages

def split_text(text, chunk_size=800, overlap=200):
    chunks = []
    start = 0
    while start <len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk :
            chunks.append(chunk)
        start = start + chunk_size - overlap
    return chunks

def split_into_entries(text):
    parts = re.split(r"(?=\[STELLA-[A-Z]?\d+\])", text)
    entries = []
    for part in parts[1:]:
        part = part.strip()
        if part:
            entries.append(part)
    return entries   


def process_document(chunks):
    existing = collection.get()["ids"]
    if existing:
        collection.delete(ids=existing)

    ids = [f"chunk_{i}" for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents = chunks,
    )
    return len(chunks)

def retrieve_context(user_message, n_results=5):
    if collection.count() == 0:
        return [], []

    results=collection.query(
        query_texts=[user_message],
        n_results=min(n_results, collection.count()),
    )
    return results["documents"][0], results["distances"][0]


def generate_dog_reply(user_message, memories, history):
    memory_text ="\n\n---\n\n".join(memories)

    system_prompt = f"""You are {DOG_NAME}, a real pet dog talking to your human.
Speak in first person (I, me, my).
Use short, warm sentences. You may mention tail, sniff, walk, treat, when it fits.
Use ONLY the MEMORY text. Do not invent people, places, or events.
If MEMORY does not contain the answer, say you do not remember that.
You are not a vet and not a search engine."""

    user_prompt = f"""MEMORY:
{memory_text}

HUMAN SAYS:
{user_message}

Reply as {DOG_NAME}."""


    response = client.chat.completions.create(
        model = LLM_MODEL,
        messages=[
            {"role":"system", "content": system_prompt}]
            + history
            + [{"role":"user", "content": user_prompt}],

        temperature=0.7,
    )
    return response.choices[0].message.content

def load_memory_from_file(path):
    if path.endswith(".txt"):
        with open(path, encoding="utf-8") as file:
            full_text = file.read()
    else:
        pages = extract_pdf_text(path)
        full_text = "\n".join(pages)

    chunks = split_into_entries(full_text) or split_text(full_text)
    if not chunks:
        return 0
    return process_document(chunks)


if collection.count() == 0 and MEMORY_FILE and os.path.exists(MEMORY_FILE):
    with st.spinner(f"{DOG_NAME} is remembering her story..."):
        load_memory_from_file(MEMORY_FILE)


st.title(f" Chat with {DOG_NAME}")

with st.sidebar:
    st.header(f"{DOG_NAME}'s memory")
    st.write(f"Memories stored: {collection.count()}")
    if ALLOW_UPLOAD:
        uploaded_file = st.file_uploader("Upload life story (PDF)", type="pdf")

        if uploaded_file and st.button ("Process document"):
            pages = extract_pdf_text(uploaded_file)
            full_text = "\n".join(pages)
            chunks = split_into_entries(full_text) or split_text(full_text)
            if chunks:
                count = process_document(chunks)
                st.success(f"Indexed {count} memory chunks")
            else:
                st.warning("No text found. Is this a scanned PDF?")
    st.divider()
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()


if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    avatar = "🐶" if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.write(message["content"])

user_message = st.chat_input(f"Say something to {DOG_NAME}...")
if user_message:
    st.session_state.messages.append({"role":"user", "content": user_message})
    with st.chat_message("user"):
        st.write(user_message)

    memories, distances = retrieve_context(user_message)
    if not memories:
        reply = "Woof? My memory is empty. Please upload my story in the sidebar first."
    else:
        try:
            recent = st.session_state.messages[:-1][-6:]
            reply = generate_dog_reply(user_message, memories, recent)
        except Exception as error:
            reply = f"*Whimper...* I can't think right now. ({error})"

    st.session_state.messages.append({"role":"assistant", "content": reply})
    with st.chat_message("assistant", avatar="🐶"):
        st.write(reply)
        with st.expander("Memories I used"):
            for memory, distance in zip(memories, distances):
                st.caption(f"Distance: {distance:.3f}")
                st.text(memory)
