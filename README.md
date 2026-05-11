# SmartMinutes

SmartMinutes is an AI-powered meeting assistant that converts raw meeting transcripts into structured action items with owners, deadlines, priorities, and automated email summaries.

Built to reduce manual note-taking and make meetings more actionable.

## Features

* Upload or paste meeting transcripts
* AI-generated action items
* Detects:

  * Task owners
  * Deadlines
  * Priorities
* Color-coded task summaries
* Automated email notifications
* Clean Streamlit interface
* Fast inference using Groq + LLaMA 3.3

## Tech Stack

* Python
* FastAPI
* Streamlit
* Groq API
* LLaMA 3.3

## Project Workflow

1. User uploads or pastes a meeting transcript
2. Transcript is processed using LLaMA 3.3
3. AI extracts structured tasks and priorities
4. Results are displayed in a clean UI
5. Automated summary email is sent to participants

## Installation

Clone the repository:

```bash
git clone https://github.com/Shambhavi-Gunda/SmartMinutes.git
cd SmartMinutes
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GROQ_API_KEY=your_api_key
EMAIL_ADDRESS=your_email
EMAIL_PASSWORD=your_password
```

## Run the Project

Start the FastAPI backend:

```bash
uvicorn main:app --reload
```

Run the Streamlit frontend:

```bash
streamlit run app.py
```

## Future Improvements

* Real-time meeting transcription
* Google Meet/Zoom integration
* Team dashboard
* Calendar syncing
* Multi-language support

## Example Use Case

Input:

* Raw meeting transcript

Output:

* Structured action items
* Priority labels
* Assigned owners
* Deadline tracking
* Auto-generated email summary

## Author

Shambhavi Gunda

## License

This project is open-source and available under the MIT License.
