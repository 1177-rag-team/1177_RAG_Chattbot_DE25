

# VårdBotten
VårdBotten is a Swedish-language chatbot that helps people navigate Swedish healthcare and understand letters such as appointment notices, referrals, and test-result notifications. It uses information from 1177.se and explains it in plain Swedish.

## Features
| Feature | What it does |
| --- | --- |
| Chatbot | Searches 1177 content to answer questions about how Swedish healthcare works and provides links to 1177. |
| Letter explainer | Reads a photo of a healthcare letter with local OCR, redacts detected personal details, and explains what the letter is about, when something is scheduled, and what to do next. |
| Speech to text | Lets users ask a question by voice using Azure AI Speech. |
| Read aloud | Uses Azure AI Speech to read answers aloud. |

## Screenshots
**Chat** – the answer is based on 1177.se, links to the page it used and can be read aloud (Lyssna).

<p align="center">
  <img src="docs/screenshots/chat_answer.png" alt="VårdBotten answering a question with a link to 1177.se" width="900">
</p>

**Evals in Logfire** – every prompt version is tested on fake questions; rule checks and an LLM judge score each answer.

<p align="center">
  <img src="docs/screenshots/logfire_evals.png" alt="Logfire eval results for chatbot-rag-v2: pass/fail per case and check" width="900">
</p>

## Architecture
Streamlit sends text, images, and audio to the FastAPI backend. Images and audio are encoded as Base64 in the JSON request.

| Endpoint | How it works |
| --- | --- |
| `POST /chat` | Checks for emergency keywords, searches LanceDB for relevant 1177 content, and uses a PydanticAI agent with an NVIDIA-hosted model to generate an answer. |
| `POST /letter/explain` | Extracts Swedish text with Tesseract, redacts detected personal details, and uses the letter agent to produce a structured explanation. |
| `POST /speech/transcribe` | Sends audio to Azure AI Speech for transcription and redacts detected personal details from the transcript. |
| `POST /speech/synthesize` | Converts answer text into audio using Azure AI Speech. |
| `GET /health` | Checks that the backend is responding. |

### Data pipeline
Firecrawl collects national pages from 1177 and saves each page as JSON with `url`, `title`, and `text`. The ingestion script splits the Markdown into sections, creates embeddings with Cohere's `embed-multilingual-v3.0`, and stores the chunks in the `chunks_1177` LanceDB table.

## Safety and privacy
- The chatbot explains healthcare information and navigation. It does not provide diagnoses.
- When the emergency keyword check matches, the backend returns a predefined 112 message before calling the language model. If the knowledge base has no sufficiently relevant result, it returns a predefined fallback.
- The app filters its source list to 1177 links.
- The chat history is held in Streamlit session memory. LanceDB stores indexed 1177 pages.
- The app uses regular expressions and a Swedish named-entity recognition model to redact detected personal identifiers from chat and letter inputs before sending them to the language model. It also checks the generated answers.
- The app disables prompt and response content capture in its Logfire instrumentation. The evaluation runner uses synthetic examples and can record them in Logfire.

## Project structure
```text
backend/
├── src/
│   ├── backend/         FastAPI, retrieval, agents, privacy, OCR, and speech
│   ├── data/raw/        Scraped 1177 pages
│   ├── knowledge_base/  LanceDB index
│   ├── scrape.py        Collects 1177 pages
│   └── ingestion.py     Chunks and embeds the pages
├── evals/run_evals.py   Chat and letter evaluations
└── tests/              Backend unit tests

frontend/src/
├── assets/bot_image.jpg    Logo and chat avatar
└── frontend/
    ├── app.py              Streamlit entry point: page setup and layout
    ├── constants.py        App name, texts, suggestions, and logo path
    ├── chat_logic.py       Handles questions, letters, and voice input
    ├── api_client.py       Calls the FastAPI endpoints
    ├── ui/
    │   ├── chat.py         Chat messages and the Lyssna button
    │   └── sidebar.py      Side panel: warning, help card, privacy note
    ├── theme/
    │   ├── colors.py       Color names and codes
    │   └── styles.py       CSS that applies the colors
    └── .streamlit/
        └── config.toml     Locks the app to light mode
infra/                      Terraform: provisions the Azure resources once
├── providers.tf            Azure provider
├── input-variables.tf      Names, regions, and secret variables
├── random.tf               Random suffix for the registry name
├── resource-group.tf       rg-vardbotten
├── acr.tf                  Container registry and the identity allowed to pull images
├── api.tf                  Container Apps environment and the backend app
├── web.tf                  Frontend app
└── output.tf               Names, registry login, and URLs used by CD

.github/workflows/
├── ci.yaml                 CI on pull requests: lint, unit tests, evals, Docker smoke test
└── cd.yaml                 CD on merge to main: build, push to ACR, update Container Apps

dockerfiles/                Backend and frontend Dockerfiles
docker-compose.yaml         Runs both services together
.dockerignore               Keeps secrets, caches, tests, and evals out of the images
.pre-commit-config.yaml     Runs ruff on every git commit
docs/screenshots/           Images used in this README
```

The project uses Python 3.13 and a `uv` workspace with separate backend and frontend packages.

## Getting started

### 1. Configure environment variables
Create a `.env` file in the repository root and keep it out of Git.

| Variable | Used for | Where to get it |
| --- | --- | --- |
| `NVIDIA_API` | Language model | NVIDIA Build |
| `COHERE_API_KEY` | Embeddings for ingestion and search | Cohere dashboard |
| `FIRECRAWL_API_KEY` | Refreshing the scraped pages | Firecrawl |
| `AZURE_SPEECH_KEY`, AZURE_SPEECH_REGION | Voice input and read-aloud features | Your Azure Speech resource under Keys and Endpoint |
| `LOGFIRE_TOKEN` | Optional tracing and eval reporting | A write token from your Logfire project |

### 2. Install dependencies
From the repository root, run:

```bash
uv sync --all-packages
```

### 3. Build or refresh the knowledge base

If the LanceDB table is already present, you can start the app. To rebuild it from the saved JSON pages, run ingestion. Run the scraper first only when you need to fetch or refresh the raw pages.

```
bash
uv run --all-packages backend/src/scrape.py
uv run --all-packages backend/src/ingestion.py
```

The exploration notebook shows how to inspect the raw pages, chunks, and search results. The retrieval threshold is MAX_DISTANCE in backend/src/backend/constants.py.

### 4a. Run locally

Start FastAPI from the repository root in one terminal:

```
bash
uv run --all-packages uvicorn backend.api:app --reload --env-file .env
```

In a second terminal, start Streamlit from the repository root:

```
bash
cd frontend/src/frontend
uv run --all-packages streamlit run app.py
```

Open the Streamlit app or the FastAPI docs.

For local letter uploads, install Tesseract with Swedish language data. Set `TESSERACT_CMD` if the Tesseract executable is outside your `PATH`. The Swedish redaction model downloads on first use when named-entity recognition is enabled.

### 4b. Run with Docker
With `.env` and the knowledge base in place, run from the repository root:

``` bash
docker compose up --build
```

The frontend uses port `8501` and the backend uses port `8000`. The backend image includes Tesseract and Swedish language data.

## Tests, evals, and prompt versions


Run these commands from the repository root:

```bash
uv run --all-packages pytest backend/tests
uv run ruff check .
uv run --all-packages backend/evals/run_evals.py
```

The evaluation script uses the configured model and knowledge base. It prints results locally and can send them to Logfire when `LOGFIRE_TOKEN` is configured.

Prompt versions live in `backend/src/backend/prompts.py`. To evaluate a specific local RAG prompt version, set `PROMPT_VERSION_RAG`:

```bash
PROMPT_VERSION_RAG=v1 uv run --all-packages backend/evals/run_evals.py
```

A configured Logfire prompt override takes precedence over the local version. The resolved version appears on the chat and letter spans.

## CI/CD with GitHub Actions
We open feature pull requests into `dev`, then promote reviewed changes from `dev` to `main`. Every pull request runs **CI** (`.github/workflows/ci.yaml`): linting, unit tests, a Docker smoke test and evaluations with an LLM judge. Every merge into `main` runs **CD** (`.github/workflows/cd.yaml`): it builds the images, pushes them to Azure Container Registry and updates the Azure Container Apps. The Azure resources themselves are provisioned once with Terraform (`infra/`).

**CI** – a pull request into `main`: lint → unit tests → evals + Docker smoke test, all green.

<p align="center">
  <img src="docs/screenshots/ci_pipeline.png" alt="GitHub Actions CI run: lint, unit-tests, evals and docker-test all passed" width="900">
</p>

**CD** – after the merge: build → push to Azure Container Registry → log in to Azure → deploy to Azure Container Apps.

<p align="center">
  <img src="docs/screenshots/cd_deploy.png" alt="GitHub Actions CD run: images built, pushed and deployed to Azure Container Apps" width="900">
</p>

## Manual Azure deployment
With an existing Azure Container Registry and an authenticated Azure CLI session, replace `yourregistryname` with your registry name and run:

```bash
ACR_NAME=yourregistryname
ACR_SERVER="$(az acr show --name "$ACR_NAME" --query loginServer --output tsv)"

az acr login --name "$ACR_NAME"
docker compose build

docker tag backend:v1 "$ACR_SERVER/backend:v1"
docker push "$ACR_SERVER/backend:v1"

docker tag frontend:v1 "$ACR_SERVER/frontend:v1"
docker push "$ACR_SERVER/frontend:v1"
```

Create a backend and a frontend Azure Container App using the two images. Configure API keys as secrets on the backend, use target ports `8000` and `8501`, and set the frontend's `API_URL` to the backend's HTTPS endpoint. See the [Azure Container Registry guide](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-get-started-azure-cli) for image publishing.
