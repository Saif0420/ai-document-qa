from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from dotenv import load_dotenv
import os
import PyPDF2
import io
from langchain_ollama import OllamaLLM, OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS

load_dotenv()

app = Flask(__name__)
CORS(app)

client = MongoClient(os.getenv("MONGO_URI"))
db = client["document_qa"]
documents_collection = db["documents"]

llm = OllamaLLM(model=os.getenv("MODEL_NAME"))
embeddings = OllamaEmbeddings(model="nomic-embed-text")

vector_store = None

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})

@app.route("/upload", methods=["POST"])
def upload():
    global vector_store

    if "file" not in request.files:
        return jsonify({"success": False, "message": "No file provided"}), 400

    file = request.files["file"]

    if not file.filename.endswith(".pdf"):
        return jsonify({"success": False, "message": "Only PDF files are supported"}), 400

    pdf_reader = PyPDF2.PdfReader(io.BytesIO(file.read()))
    text = ""
    for page in pdf_reader.pages:
        text += page.extract_text()

    if not text.strip():
        return jsonify({"success": False, "message": "Could not extract text from PDF"}), 400

    documents_collection.insert_one({
        "filename": file.filename,
        "text": text,
    })

    text_splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_text(text)

    vector_store = FAISS.from_texts(chunks, embeddings)

    return jsonify({"success": True, "message": "Document uploaded and processed successfully", "chunks": len(chunks)})

@app.route("/ask", methods=["POST"])
def ask():
    global vector_store

    if vector_store is None:
        return jsonify({"success": False, "message": "No document uploaded yet"}), 400

    data = request.get_json()
    question = data.get("question")
    session_id = data.get("session_id")

    if not question:
        return jsonify({"success": False, "message": "Question is required"}), 400

    docs = vector_store.similarity_search(question, k=3)
    context = "\n".join([doc.page_content for doc in docs])

    prompt = f"""Use the following context to answer the question. If you cannot find the answer in the context, say so.

Context:
{context}

Question: {question}

Answer:"""

    answer = llm.invoke(prompt)

    if session_id:
        db["chat_history"].insert_one({
            "session_id": session_id,
            "question": question,
            "answer": answer,
            "timestamp": __import__("datetime").datetime.utcnow()
        })

    return jsonify({"success": True, "answer": answer})

@app.route("/documents", methods=["GET"])
def get_documents():
    docs = list(documents_collection.find({}, {"_id": 0, "filename": 1}))
    return jsonify({"success": True, "data": docs})

@app.route("/history/<session_id>", methods=["GET"])
def get_history(session_id):
    history = list(db["chat_history"].find(
        {"session_id": session_id},
        {"_id": 0, "question": 1, "answer": 1, "timestamp": 1}
    ))
    return jsonify({"success": True, "data": history})

@app.route("/history/<session_id>", methods=["DELETE"])
def clear_history(session_id):
    db["chat_history"].delete_many({"session_id": session_id})
    return jsonify({"success": True, "message": "Chat history cleared"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)