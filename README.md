# Streamlit Community Cloud deployment

## Files
- `app.py`: Streamlit semantic search application
- `requirements.txt`: Python dependencies
- `.streamlit/config.toml`: Streamlit settings

## Deploy
1. Create a GitHub repository.
2. Upload `app.py`, `requirements.txt`, and the `.streamlit` folder.
3. Open https://share.streamlit.io/ and sign in with GitHub.
4. Select **Create app**, then choose your repository, branch (`main`), and main file path (`app.py`).
5. Open **Advanced settings → Secrets** and enter:
   ```toml
   GOOGLE_API_KEY = "YOUR_GEMINI_API_KEY"
   ```
6. Deploy.

Get a Gemini API key: https://aistudio.google.com/apikey

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Features
PDF/TXT/DOCX upload, text chunking, Gemini document/query embeddings,
ChromaDB vector storage, multiple collections, semantic search, Gemini
RAG question answering, source references, document replacement and deletion.

## Important storage note
The app uses a local ChromaDB PersistentClient folder (`./chroma_db`).
Streamlit Community Cloud's local app filesystem should be treated as
ephemeral: files/database contents may not survive app sleeping, rebooting,
or redeployment. This is suitable for a demo. For durable multi-user
production storage, use a persistent hosted database/storage service and
configure backups/access control.

Scanned PDFs need OCR before upload. Cosine distance is a distance metric,
not a calibrated similarity percentage.
