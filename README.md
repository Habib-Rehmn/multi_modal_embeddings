# MultiModal RAG Studio

<p align="center">
  <strong>Ingest text, PDFs, images, audio, and video. Search them with Gemini Embedding 2. Ask grounded questions with Gemini LLM APIs.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Web_App-009688?style=for-the-badge&logo=fastapi&logoColor=white">
  <img alt="Gemini" src="https://img.shields.io/badge/Gemini-Embeddings_%2B_LLM-8E75B2?style=for-the-badge&logo=google&logoColor=white">
  <img alt="ChromaDB" src="https://img.shields.io/badge/ChromaDB-Vector_Search-FF6B6B?style=for-the-badge">
  <img alt="SQLite" src="https://img.shields.io/badge/SQLite-Metadata-003B57?style=for-the-badge&logo=sqlite&logoColor=white">
</p>

<p align="center">
  <a href="app/project-demo.mp4">
    <img src="docs/assets/demo-preview.png" alt="MultiModal RAG Studio demo preview" width="900">
  </a>
</p>

<p align="center">
  <a href="app/project-demo.mp4"><strong>Watch the full project demo video</strong></a>
</p>

<p align="center">
  <img src="docs/assets/demo.gif" alt="Short animated demo of MultiModal RAG Studio" width="900">
</p>

## What It Does

MultiModal RAG Studio is a local FastAPI application for building a searchable multimodal knowledge base. Upload files, let the ingestion pipeline chunk and enrich them, store embeddings in ChromaDB, then search or ask RAG questions across every indexed modality.

It is designed for experiments with Gemini multimodal embeddings, Gemini generation models, and practical retrieval workflows over mixed media.

## Highlights

| Capability | Description |
| --- | --- |
| Multimodal ingestion | Upload TXT, MD, PDF, PNG, JPG, MP3, WAV, MP4, and MOV files. |
| Gemini enrichment | Caption images, transcribe audio, summarize video segments, and embed content. |
| Vector search | Store embeddings in ChromaDB and search by text or file query. |
| RAG answers | Ask questions over retrieved evidence with file, page, and timestamp context. |
| Media processing | Use FFmpeg to split audio/video, extract thumbnails, and normalize media chunks. |
| Local metadata | Track uploaded files and ingestion jobs in SQLite. |
| Usable UI | Dashboard, ingestion jobs, search, RAG chat, and library views. |

## Architecture

```mermaid
flowchart LR
    U[User Uploads] --> A[FastAPI App]
    A --> D[(SQLite Metadata)]
    A --> P{Media Processor}

    P --> T[Text Chunks]
    P --> PDF[PDF Text + Page Images]
    P --> IMG[Image Captions]
    P --> AUD[Audio Segments]
    P --> VID[Video Segments + Thumbnails]

    AUD --> F[FFmpeg / FFprobe]
    VID --> F

    T --> G[Gemini Embedding 2]
    PDF --> G
    IMG --> L[Gemini LLM Enrichment]
    AUD --> L
    VID --> L
    L --> G

    G --> C[(ChromaDB Collection)]
    C --> S[Cross-Modal Search]
    C --> R[RAG Context]
    R --> M[Gemini LLM Answer]
```

## How The Pipeline Works

1. The user uploads a file through the ingestion page.
2. The app stores the original file in `data/uploads`.
3. The correct processor is selected from the detected media type.
4. Text and PDFs are chunked into retrieval-sized passages.
5. Images are captioned with Gemini.
6. Audio and video are split with FFmpeg so each segment can be searched independently.
7. Gemini creates transcripts, captions, or segment summaries.
8. Gemini Embedding 2 creates vectors for each chunk.
9. ChromaDB stores vectors, documents, and metadata.
10. Search and RAG use Chroma results as grounded evidence.

## Project Structure

```text
multimodal-rag-studio/
├── app/
│   ├── main.py                 # FastAPI application entrypoint
│   ├── config.py               # Environment-driven settings
│   ├── db/                     # SQLite models and session setup
│   ├── processors/             # Text, PDF, image, audio, video processors
│   ├── routes/                 # Page and API routes
│   ├── services/               # Gemini, Chroma, ingestion, search, RAG services
│   ├── static/                 # CSS and browser assets
│   ├── templates/              # Jinja UI templates
│   └── utils/                  # FFmpeg, file, and Chroma helpers
├── data/
│   ├── uploads/                # Uploaded source files
│   ├── processed/              # Generated media chunks
│   ├── thumbnails/             # Generated previews
│   └── app.db                  # SQLite app database
├── docs/assets/                # README preview image and demo GIF
├── requirements.txt
└── README.md
```

## Tech Stack

| Layer | Tools |
| --- | --- |
| Web app | FastAPI, Uvicorn, Jinja2 |
| Embeddings | Gemini Embedding 2 |
| Generation | Gemini LLM APIs |
| Vector store | ChromaDB |
| Metadata store | SQLite, SQLAlchemy |
| PDF processing | PyMuPDF |
| Image processing | Pillow |
| Audio/video processing | FFmpeg, FFprobe |

## Quick Start

### 1. Create and activate the Python environment

```bash
cd /home/habib-tlc/Desktop/multimodal-rag-studio
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

If the existing `venv` is already valid, you can skip creating it and only activate it.

### 2. Install FFmpeg

Audio and video ingestion requires both `ffmpeg` and `ffprobe`.

```bash
sudo apt update
sudo apt install ffmpeg
```

Verify:

```bash
ffmpeg -version
ffprobe -version
```

### 3. Configure environment variables

Create or update `.env`:

```env
APP_NAME=MultiModal RAG Studio
APP_ENV=development

GEMINI_API_KEY=your_gemini_api_key
GEMINI_EMBED_MODEL=your_gemini_embedding_model
GEMINI_LLM_MODEL=your_gemini_generation_model

CHROMA_HOST=localhost
CHROMA_PORT=8001
CHROMA_COLLECTION=multimodal_rag_studio

EMBEDDING_DIM=768
SQLITE_URL=sqlite:///./data/app.db

UPLOAD_DIR=./data/uploads
PROCESSED_DIR=./data/processed
THUMBNAIL_DIR=./data/thumbnails

TEXT_CHUNK_SIZE=1400
TEXT_CHUNK_OVERLAP=250
AUDIO_SEGMENT_SECONDS=150
VIDEO_SEGMENT_SECONDS=60
TOP_K_DEFAULT=8
MIN_RELEVANCE_SCORE=0.60
MAX_UPLOAD_MB=200
```

Do not commit real API keys.

### 4. Start ChromaDB

Open terminal 1:

```bash
source venv/bin/activate
chroma run --path ./data/chroma --host localhost --port 8001
```

### 5. Start the app

Open terminal 2:

```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open the app:

```text
http://127.0.0.1:8000/
```

API docs:

```text
http://127.0.0.1:8000/docs
```

## Using The App

### Ingest files

Go to `/ingest`, upload supported files, and watch job progress. Failed jobs show the real error message so setup issues are easier to debug.

### Search

Go to `/search` and run either:

- Text query search, such as `people playing basketball`
- File query search, where an uploaded query file is embedded and compared

Use the media filter when you know the target type. For example, choose `Video` for visual scene searches to avoid unrelated PDF or text matches.

### Ask RAG questions

Go to `/rag`, ask a question, and the app retrieves relevant chunks before calling Gemini for a grounded answer.

### Browse indexed files

Go to `/library` to inspect uploaded files and indexed records.

## Important Notes

- ChromaDB must be running before ingestion, search, or RAG operations.
- FFmpeg is required for audio and video ingestion.
- Search uses a configurable relevance cutoff. Raise `MIN_RELEVANCE_SCORE` for stricter results or lower it if too few results appear.
- If you change `EMBEDDING_DIM` or embedding model behavior, recreate the Chroma collection to avoid mixed vector dimensions.
- The app stores local generated files under `data/`.

## Troubleshooting

### Video ingestion fails with `ffprobe` missing

Install FFmpeg:

```bash
sudo apt install ffmpeg
```

Then restart Uvicorn and retry ingestion.

### Search returns unrelated results

Use a media filter first. If weak results still appear, increase:

```env
MIN_RELEVANCE_SCORE=0.65
```

Restart the app after changing `.env`.

### Chroma connection errors

Start Chroma on the same host and port as `.env`:

```bash
chroma run --path ./data/chroma --host localhost --port 8001
```

### Gemini errors

Check that `GEMINI_API_KEY`, `GEMINI_EMBED_MODEL`, and `GEMINI_LLM_MODEL` are valid for your Gemini account.

## Demo Assets

The README preview assets were generated from:

```text
app/project-demo.mp4
```

Generated assets:

```text
docs/assets/demo-preview.png
docs/assets/demo.gif
```

## Roadmap Ideas

- Add authentication for shared deployments.
- Add batch re-indexing and collection reset tools.
- Add per-modality score thresholds.
- Add result grouping by source file.
- Add OCR for image-heavy scanned PDFs.
- Add Docker Compose for FastAPI plus ChromaDB.

## License

Add your preferred license before publishing the repository.
