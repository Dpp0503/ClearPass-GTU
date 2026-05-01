# ClearPass-GTU

## About the Project
ClearPass-GTU is a fully automated, end-to-end pipeline designed to help Gujarat Technological University (GTU) students prepare for their exams efficiently. The project automates the tedious process of gathering past exam papers, extracting and organizing the questions, and generating comprehensive study materials.

It works by fetching past GTU exam papers and the relevant syllabus, extracting and cleaning the question text, and applying semantic deduplication to group similar questions together. Finally, it uses an automated browser session to interact with Google Gemini AI, generating a structured, in-depth, syllabus-grounded study guide in Markdown format.

## How It Is Made
The pipeline is built using Python and is orchestrated through a PowerShell script. It consists of several distinct stages:

1. **Downloading (`download.py`)**: Fetches the relevant GTU exam paper PDFs for a given subject code across multiple exam seasons/years.
2. **Extraction (`extract.py`)**: Reads the downloaded PDF files and extracts the raw text from them.
3. **Parsing (`parser.py`)**: Processes the raw text to identify, isolate, and format individual exam questions.
4. **Text Normalization (`text_normalization.py`)**: Cleans the parsed questions by removing unnecessary artifacts (like question numbers and bullet points) and fixing text formatting.
5. **Semantic Deduplication (`semantics.py`)**: Uses a machine learning model (`all-mpnet-base-v2`) to generate embeddings for each question and calculates cosine similarity. Highly similar questions are grouped together to eliminate duplicates.
6. **AI Guide Generation (`bot.py`)**: Automates a Chromium browser session to interact with the Google Gemini web interface. It feeds the syllabus and the deduplicated questions to the AI, prompting it to generate detailed, exam-ready answers. The output is saved as a comprehensive Markdown study guide.

The entire workflow can be executed sequentially using a master script (e.g., `run_pipeline_3160707.ps1`).

## Libraries Used
The project leverages several powerful Python libraries to accomplish its tasks:

- **[`requests`](https://pypi.org/project/requests/)**: Used for making HTTP requests to download the exam papers from the web.
- **[`pdfplumber`](https://pypi.org/project/pdfplumber/)**: Used for accurate text extraction from the GTU exam and syllabus PDF files.
- **[`playwright`](https://pypi.org/project/playwright/)**: Used for robust browser automation. It drives a headless/headed Chromium instance to interact with the Gemini AI web app, bypassing standard API limitations.
- **[`sentence-transformers`](https://pypi.org/project/sentence-transformers/)**: Used for generating semantic embeddings of the questions (specifically utilizing the `all-mpnet-base-v2` model) to understand the meaning behind the text.
- **[`scikit-learn`](https://scikit-learn.org/)**: Used for its `cosine_similarity` metric to compare the sentence embeddings and group duplicate questions together.

## Running as an Agent Skill
This project is configured to run automatically as an AI Agent skill/workflow. The automation rules are defined in `.agents/workflows/gtu_pipeline.md`.

### How to Run
To trigger the automated pipeline, you can simply ask the AI Agent:
> "Run the GTU pipeline for subject code `<subject_code>` and years `<years>`."

Alternatively, you can invoke the slash command directly in your prompt: `/gtu_pipeline`

### What to Take Care Of (Prerequisites)
Before running the pipeline via an Agent, ensure the following are set up:

1. **Virtual Environment & Dependencies**: The Python environment must be accessible by the agent, and all packages listed in `pdf_mcp_server/libraries.txt` must be installed.
2. **Browser Authentication State (`D:/auth/auth.json`)**: The guide generator (`bot.py`) relies on a pre-authenticated browser session to interact with Google Gemini. A valid Playwright authentication state file **must** exist at `D:/auth/auth.json`.
3. **Session Expiry**: Periodically manually verify that the session in `D:/auth/auth.json` hasn't expired. If Gemini prompts for a login, the automated UI script will fail to generate the guide.
4. **Valid Subject Details**: Ensure you have a valid GTU subject code (e.g., `3160714`) and standard year formats (e.g., `W2022, S2023`). The agent will ask for these if they are not provided upfront.
5. **Rate Limits & Anti-Bot**: Because `bot.py` uses browser automation, excessive consecutive requests may trigger CAPTCHAs or rate limits from Google. The script includes random delays to mitigate this, but monitor the process if running bulk subjects.
