import os
import re

import chromadb
from chromadb.utils import embedding_functions

MEMORY_FILE = os.getenv("MEMORY_FILE", "data/stella.txt")


def split_into_entries(text):
    parts = re.split(r"(?=\[STELLA-[A-Z]?\d+\])", text)
    entries = []
    for part in parts[1:]:
        part = part.strip()
        if part:
            entries.append(part)
    return entries


with open(MEMORY_FILE, encoding="utf-8") as file:
    text = file.read()

entries = split_into_entries(text)
print(f"Found {len(entries)} entries in {MEMORY_FILE}")

chroma_client = chromadb.PersistentClient(path="chroma_db")
collection = chroma_client.get_or_create_collection(
    name="dog_memory",
    embedding_function=embedding_functions.DefaultEmbeddingFunction(),
)

existing = collection.get()["ids"]
if existing:
    collection.delete(ids=existing)

batch_size = 10
for start in range(0, len(entries), batch_size):
    batch = entries[start:start + batch_size]
    ids = [f"chunk_{i}" for i in range(start, start + len(batch))]
    collection.add(ids=ids, documents=batch)
    print(f"Stored entries {start} to {start + len(batch) - 1}")

print(f"Done. Stella remembers {collection.count()} entries.")