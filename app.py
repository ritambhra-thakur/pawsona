import os
import re
import streamlit as st
import chromadb
from dotenv import load_dotenv
from openai import OpenAI
from  pypdf import PdfReader
from sentence_transformers import SentenceTransformer

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
DOG_NAME = os.getenv("DOG_NAME", "Stella")

if not GROQ_API_KEY:
    st.error("GROQ_API_KEY is missing. Check your .env file.")
    st.stop()

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",

)

@st.cache_resource
def load_embedding_model():
    return SentenceTransformer("all-MiniLM-L6-v2")

@st.cache_resource
def get_collection():
    chroma_client = chromadb.PersistentClient(path="chroma_db")
    return chroma_client.get_or_create_collection(name="dog_memory")

embedding_model = load_embedding_model()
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



def process_document(chunks):
    existing = collection.get()["ids"]
    if existing:
        collection.delete(ids=existing)

    embeddings = embedding_model.encode(chunks).tolist()
    ids = [f"chunk_{i}" for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents = chunks,
        embeddings = embeddings,
    )
    return len(chunks)

def retrieve_context(user_message, n_results=3):
    if collection.count() == 0:
        return [], []

    query_embedding = embedding_model.encode([user_message]).tolist()
    results=collection.query(
        query_embeddings=query_embedding,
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




st.title(f" Chat with {DOG_NAME}")

with st.sidebar:
    st.header(f"{DOG_NAME}'s memory")
    st.write(f"Memories stored: {collection.count()}")
    uploaded_file = st.file_uploader("Upload life story (PDF)", type="pdf")

    if uploaded_file and st.button ("Process document"):
        pages = extract_pdf_text(uploaded_file)
        chunks = split_text("\n".join(pages))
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
        reply = "Woof? My memory is emmpty. Please upload my story in the sidebar first."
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
