# 🔍 Gemini-Powered Semantic Document Search Application

### Intelligent Document Retrieval Using Generative AI and Vector Database Technology

![Python](https://img.shields.io/badge/Python-3.x-blue)
![Streamlit](https://img.shields.io/badge/Framework-Streamlit-red)
![Gemini](https://img.shields.io/badge/AI-Google%20Gemini-blue)
![ChromaDB](https://img.shields.io/badge/Vector%20Database-ChromaDB-green)

## 📌 Project Overview

The **Gemini-Powered Semantic Document Search Application** is an AI-based application that helps users search and retrieve meaningful information from documents using natural-language questions.

Unlike traditional keyword-based search, this application understands the semantic meaning and context of queries. It uses Google Gemini embeddings to convert text into vector representations and ChromaDB to store and retrieve relevant information.

The application provides an interactive web interface using Streamlit, allowing users to upload documents, ask questions, and receive AI-generated answers with relevant source references.

## 🎯 Problem Statement

Traditional document search systems depend on exact keyword matching. They may fail to retrieve relevant information when users express the same concept using different words.

This project solves this problem by implementing semantic search using vector embeddings and AI-powered question answering.

## ✨ Key Features

- Upload PDF, TXT, DOCX and CSV documents.
- Extract text from uploaded documents.
- Split documents into smaller text chunks.
- Generate vector embeddings using Google Gemini.
- Store document embeddings in ChromaDB.
- Retrieve relevant information using semantic similarity search.
- Generate contextual answers using Gemini.
- Display retrieved document content and source references.
- Support multiple document collections.
- Manage and delete indexed documents.
- Interactive Streamlit user interface.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Streamlit | Web application interface |
| Google Gemini API | Text embeddings and answer generation |
| ChromaDB | Vector database and similarity search |
| PyPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| Pandas | CSV processing |
| Google Colab | Development and execution |

## 🏗️ System Architecture

```text
          USER
            |
            v
     STREAMLIT INTERFACE
            |
            v
      DOCUMENT UPLOAD
   PDF | TXT | DOCX | CSV
            |
            v
      TEXT EXTRACTION
            |
            v
       TEXT CHUNKING
            |
            v
    GEMINI EMBEDDINGS API
            |
            v
        CHROMADB
      VECTOR STORAGE
            |
            v
       USER QUESTION
            |
            v
    QUERY EMBEDDING
            |
            v
    SEMANTIC SIMILARITY
          SEARCH
            |
            v
    RETRIEVED CONTEXT
            |
            v
      GEMINI LLM
    ANSWER GENERATION
            |
            v
     ANSWER + SOURCES
```

## ⚙️ Application Workflow

1. The user uploads documents through the Streamlit application.
2. The system extracts text from the uploaded files.
3. Extracted text is divided into smaller chunks.
4. Gemini generates vector embeddings for each chunk.
5. ChromaDB stores the embeddings, text and metadata.
6. The user enters a natural-language question.
7. The application generates an embedding for the question.
8. ChromaDB retrieves the most relevant document chunks.
9. Gemini generates an answer using the retrieved context.
10. The application displays the answer and source references.

## 💻 Installation and Execution

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd student-database-document
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Gemini API Key

Get your API key from Google AI Studio:

https://aistudio.google.com/apikey

For local development, create a `.env` file:

```text
GOOGLE_API_KEY=YOUR_GEMINI_API_KEY
```

Never upload `.env` or your actual API key to GitHub.

### 4. Run the Application

```bash
streamlit run app.py
```

### 5. Access the Application

Open the local URL displayed in your terminal:

```text
http://localhost:8501
```
## Screenshots
<img width="1876" height="872" alt="01 -Gemini Semantic Document Search" src="https://github.com/user-attachments/assets/c69f2326-7dba-4dff-9650-f34d9a139172" />
<img width="1875" height="832" alt="02 -Question Answering Interface" src="https://github.com/user-attachments/assets/82182642-43e1-46ad-860d-1e95b0b9c46a" />



## 🧪 Sample Use Case: Student Database Search

The application can search student information stored in uploaded CSV and TXT documents.

**Example questions:**

- Which students have Python skills?
- Find students with CGPA above 9.0.
- Who has experience in machine learning?
- Which students completed internships?
- Who has worked with ChromaDB?

The system retrieves relevant student records and generates contextual answers.

## 📁 Project Structure

```text
student-database-document/
│
├── app.py
├── student_database.ipynb
├── requirements.txt
├── README.md
└── .gitignore
```

## 🚀 Future Enhancements

- Add user authentication and authorization.
- Support additional document formats.
- Improve retrieval accuracy using reranking techniques.
- Integrate persistent cloud vector storage.
- Add document summarization.
- Support multilingual document search.
- Add analytics and search history.

## 🎓 Learning Outcomes

Through this project, I gained practical experience in:

- Generative AI and Large Language Models.
- Vector embeddings and semantic search.
- ChromaDB vector database management.
- Retrieval-Augmented Generation (RAG).
- Document processing and text chunking.
- API integration and Streamlit application development.

## 👩‍💻 Author

**AI & ML Engineering Student**

Interested in Artificial Intelligence, Machine Learning, Generative AI, and intelligent application development.

## 📄 License

This project is intended for educational and learning purposes.
