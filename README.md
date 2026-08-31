# AI-Powered Document Q&A System

A full-stack Retrieval-Augmented Generation (RAG) application that ingests PDF documents, processes them using local vector embeddings, and answers user queries using a local LLM via Ollama.

---

## 🛠️ Tech Stack

* **Frontend**: HTML5, CSS3, JavaScript (Served via Nginx)
* **Backend**: Python 3.11, Flask, Flask-CORS
* **LLM & Embeddings**: LangChain, `langchain-ollama`, Ollama
* **Vector Store & Parsing**: FAISS (`faiss-cpu`), PyPDF2 / PyPDF
* **Database**: MongoDB (`pymongo`)
* **Infrastructure**: Docker & Docker Compose

---

## 🏗️ Project Structure

```text
.
├── backend/
│   ├── app.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html
│   └── Dockerfile
├── docker-compose.yml
└── README.md

```

---

## ⚡ Prerequisites

1. **Docker & Docker Compose** installed on your system.
2. **Ollama** installed and running on your host machine.
3. Pull your preferred model and embedding model prior to starting:
```bash
ollama pull llama3

```



> **Note**: The backend connects to Ollama running on your host machine using `http://host.docker.internal:11434`.

---

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone [https://github.com/Saif0420/ai-document-qa.git](https://github.com/Saif0420/ai-document-qa.git)
cd ai-document-qa

```

### 2. Configure Environment (Optional)

Create a `.env` file in the root directory if environment variables are required:

```env
OLLAMA_BASE_URL=[http://host.docker.internal:11434](http://host.docker.internal:11434)
MONGO_URI=mongodb://localhost:27017/

```

### 3. Build & Run Containers

Launch the application using Docker Compose:

```bash
docker compose up --build -d

```

To view live container logs:

```bash
docker compose logs -f

```

---

## 📍 Service Endpoints

* **Frontend Web Interface**: `http://localhost:80` (or `http://localhost`)
* **Backend API**: `http://localhost:5000`
* **Ollama Endpoint**: `http://localhost:11434`

---

## 🛠️ Maintenance & Troubleshooting

* **Stop the services**:
```bash
docker compose down

```


* **Rebuild containers from scratch**:
```bash
docker compose up --build --no-cache

```


* **Inspect running backend container**:
```bash
docker compose exec backend ps aux

```



---

## 📜 License

Distributed under the MIT License.

```

```