import os
import uuid
from pathlib import Path

import chromadb
import streamlit as st
from google import genai
from google.genai import types
from pypdf import PdfReader
from docx import Document

# -------------------- App configuration --------------------
st.set_page_config(
    page_title="ChromaDB Semantic Document Search",
    page_icon="🔎",
    layout="wide",
)

st.title("🔎 Semantic Document Search")
st.caption("Streamlit · Gemini API · ChromaDB · Retrieval-Augmented Generation")

EMBED_MODEL = "gemini-embedding-001"
CHAT_MODEL = "gemini-2.5-flash"
EMBED_DIM = 768
DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")

# -------------------- Gemini key --------------------
def get_api_key():
    key = os.getenv("GOOGLE_API_KEY", "")
    if key:
        return key
    try:
        return st.secrets.get("GOOGLE_API_KEY", "")
    except Exception:
        return ""

api_key = get_api_key()

if not api_key:
    st.error(
        "Gemini API key is missing. Add GOOGLE_API_KEY in "
        "Streamlit Community Cloud → App settings → Secrets."
    )
    st.markdown("[Create a Gemini API key](https://aistudio.google.com/apikey)")
    st.stop()

try:
    gemini = genai.Client(api_key=api_key)
except Exception as exc:
    st.error(f"Gemini client initialization failed: {exc}")
    st.stop()

# -------------------- ChromaDB --------------------
@st.cache_resource
def get_chroma(path):
    Path(path).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=path)

chroma = get_chroma(DB_PATH)

def get_collection(name):
    name = name.strip()
    if len(name) < 3 or len(name) > 512:
        raise ValueError("Collection name must be 3–512 characters.")
    return chroma.get_or_create_collection(
        name=name,
        metadata={"hnsw:space": "cosine"},
    )

with st.sidebar:
    st.header("⚙️ Settings")
    collection_name = st.text_input(
        "Collection name",
        value="college_documents",
        help="Use a separate collection for each subject or document group.",
    )
    st.caption(f"Embedding model: {EMBED_MODEL}")
    st.caption(f"Answer model: {CHAT_MODEL}")

try:
    collection = get_collection(collection_name)
except Exception as exc:
    st.error(f"Collection error: {exc}")
    st.stop()

# -------------------- Embedding generation --------------------
def embed_texts(texts, task_type):
    vectors = []
    for start in range(0, len(texts), 32):
        batch = texts[start:start + 32]
        result = gemini.models.embed_content(
            model=EMBED_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=EMBED_DIM,
            ),
        )
        vectors.extend([item.values for item in result.embeddings])
    return vectors

# -------------------- Document extraction --------------------
def extract_document(uploaded_file):
    suffix = Path(uploaded_file.name).suffix.lower()

    if suffix == ".txt":
        text = uploaded_file.getvalue().decode("utf-8", errors="replace")
        return [(text, "Text file")]

    if suffix == ".pdf":
        reader = PdfReader(uploaded_file)
        pages = []
        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            if text.strip():
                pages.append((text, f"Page {page_number}"))
        return pages

    if suffix == ".docx":
        doc = Document(uploaded_file)
        text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        return [(text, "DOCX document")]

    raise ValueError("Only PDF, TXT and DOCX files are supported.")

def chunk_document(page_texts, chunk_size=1200, overlap=180):
    chunks = []
    for text, page_label in page_texts:
        text = " ".join(text.split())
        if not text:
            continue
        start = 0
        while start < len(text):
            part = text[start:start + chunk_size].strip()
            if part:
                chunks.append((part, page_label))
            if start + chunk_size >= len(text):
                break
            start += chunk_size - overlap
    return chunks

# -------------------- Add / update file --------------------
def index_file(uploaded_file):
    filename = Path(uploaded_file.name).name
    pages = extract_document(uploaded_file)
    chunks = chunk_document(pages)

    if not chunks:
        raise ValueError(
            "No readable text found. Scanned/image-only PDFs need OCR first."
        )

    # Replace existing file with the same name in this collection.
    collection.delete(where={"filename": filename})

    texts = [text for text, _ in chunks]
    page_labels = [page for _, page in chunks]
    embeddings = embed_texts(texts, "RETRIEVAL_DOCUMENT")

    source_id = str(uuid.uuid4())
    ids = [str(uuid.uuid4()) for _ in texts]
    metadatas = [
        {
            "filename": filename,
            "source_id": source_id,
            "chunk_number": i + 1,
            "page": page_labels[i],
        }
        for i in range(len(texts))
    ]

    collection.add(
        ids=ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas,
    )
    return source_id, len(texts)

# -------------------- Semantic retrieval --------------------
def retrieve(query, top_k):
    count = collection.count()
    if count == 0:
        return None

    query_embedding = embed_texts([query], "RETRIEVAL_QUERY")
    return collection.query(
        query_embeddings=query_embedding,
        n_results=min(int(top_k), count),
        include=["documents", "metadatas", "distances"],
    )

def generate_answer(question, results):
    docs = results["documents"][0]
    metas = results["metadatas"][0]

    context = []
    for index, (doc, meta) in enumerate(zip(docs, metas), start=1):
        context.append(
            f"[Reference {index}: {meta.get('filename')}, "
            f"{meta.get('page')}, chunk {meta.get('chunk_number')}]\n{doc}"
        )

    prompt = f"""
You are a document question-answering assistant.
Answer the question using only the retrieved context.
Do not invent facts. If the context does not contain enough information,
say so. Explain in clear, simple English and mention relevant source files.

RETRIEVED CONTEXT:
{chr(10).join(context)}

QUESTION:
{question}
"""
    response = gemini.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt,
    )
    return response.text or "Gemini returned no text."

# -------------------- Document management --------------------
def get_stored_files():
    data = collection.get(include=["metadatas"])
    summary = {}
    for metadata in data.get("metadatas") or []:
        filename = metadata.get("filename", "Unknown")
        summary[filename] = summary.get(filename, 0) + 1
    return summary

# -------------------- User interface --------------------
tab_upload, tab_search, tab_manage = st.tabs(
    ["📤 Upload documents", "💬 Semantic search & AI answer", "🗂️ Manage documents"]
)

with tab_upload:
    st.subheader("Upload PDF, TXT or DOCX documents")
    st.write(f"Active collection: **{collection.name}**")
    st.caption("Uploading a file with the same filename replaces its previous indexed version.")

    files = st.file_uploader(
        "Select documents",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
    )

    if st.button("Process and store documents", type="primary"):
        if not files:
            st.warning("Choose at least one document.")
        else:
            progress = st.progress(0)
            for i, uploaded_file in enumerate(files):
                try:
                    with st.spinner(f"Indexing {uploaded_file.name}..."):
                        source_id, chunks = index_file(uploaded_file)
                    st.success(
                        f"{uploaded_file.name}: stored {chunks} chunks. "
                        f"Source ID: {source_id}"
                    )
                except Exception as exc:
                    st.error(f"{uploaded_file.name}: {exc}")
                progress.progress((i + 1) / len(files))

with tab_search:
    st.subheader("Ask questions using natural language")
    question = st.text_area(
        "Your question",
        placeholder="What competencies should a student gain after finishing a subject?",
        height=100,
    )
    top_k = st.slider("Number of relevant chunks", 1, 10, 4)

    if st.button("Search and generate answer", type="primary"):
        if not question.strip():
            st.warning("Enter a question.")
        else:
            try:
                with st.spinner("Searching ChromaDB and generating the answer..."):
                    results = retrieve(question.strip(), top_k)
                    if results is None:
                        st.warning("No documents in this collection. Upload documents first.")
                    else:
                        answer = generate_answer(question.strip(), results)
                        st.markdown("### 🤖 Gemini answer")
                        st.write(answer)

                        st.markdown("### 📚 Retrieved passages and references")
                        for i, document in enumerate(results["documents"][0]):
                            metadata = results["metadatas"][0][i]
                            distance = results["distances"][0][i]
                            with st.expander(
                                f"Result {i+1}: {metadata.get('filename')} · "
                                f"{metadata.get('page')} · distance {distance:.4f}"
                            ):
                                st.write(document)
                                st.caption(
                                    f"Source ID: {metadata.get('source_id')} | "
                                    f"Chunk: {metadata.get('chunk_number')}"
                                )
                        st.info(
                            "Cosine distance is not a percentage. A lower distance "
                            "indicates a closer vector match."
                        )
            except Exception as exc:
                st.error(f"Search error: {exc}")

with tab_manage:
    st.subheader("Stored documents")
    stored_files = get_stored_files()

    if stored_files:
        for filename, count in stored_files.items():
            st.write(f"📄 **{filename}** — {count} chunks")

        selected_file = st.selectbox(
            "Choose a document to delete",
            list(stored_files.keys()),
        )
        if st.button("Delete selected document"):
            try:
                collection.delete(where={"filename": selected_file})
                st.success(f"Deleted {selected_file}.")
                st.rerun()
            except Exception as exc:
                st.error(f"Delete error: {exc}")
    else:
        st.info("No documents have been indexed yet.")

    st.metric("Total chunks in collection", collection.count())

    st.divider()
    st.subheader("Available collections")
    try:
        collection_items = chroma.list_collections()
        collection_names = [
            item if isinstance(item, str) else item.name
            for item in collection_items
        ]
        st.write(sorted(collection_names) if collection_names else "No collections yet.")
    except Exception as exc:
        st.warning(f"Could not list collections: {exc}")

st.divider()
st.caption("Built with Streamlit, ChromaDB, Gemini embeddings and Gemini Flash.")
