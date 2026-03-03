# YouTube Competitor SEO Automation Pipeline

## Project Overview

This project presents an automated SEO data pipeline designed to collect, analyze, and interpret performance metrics from a competitor YouTube channel. The system utilizes real-world data, applies advanced trend analysis, and leverages Artificial Intelligence to generate actionable SEO recommendations.

## 1. Data Source and Configuration

The primary data source for this system is the **YouTube Data API v3**.

- **Rationale:** The public Data API allows for competitive analysis of _any_ public channel (unlike the Analytics API, which necessitates private OAuth login).
- **Target Channel Analyzed during Development:** The project was developed and tested using the public channel **Firstpost** (Channel ID: `UCz8QaiQxApLq8sLNcszYyJw`).
- **Keys Utilized:** The system relies on a YouTube Data API Key and a Google Gemini API Key.
- **Metrics Harvested:** The algorithm extracts Video Titles (for Keyword Extraction), Publish Dates (for calculating Time-Series Trends), Total Views, Likes, and Comments across the 50 most recent uploads.

## 2. System Workflow

The pipeline operates as a localized Python analysis engine, fully automated by an n8n workflow.

1.  **Automation Trigger (n8n):** An n8n "Schedule Trigger" is configured to execute the workflow periodically (e.g., daily at midnight).
2.  **Data Ingestion:** The n8n application triggers the `youtube_seo_automation.py` script. The script establishes a connection with Google servers, fetches the targeted channel data, and exports raw datasets as `youtube_seo_data.json` and `youtube_seo_data.csv`.
3.  **Data Analysis (Pandas):** The script executes complex calculations using the `pandas` and `NLTK-style` libraries:
    - **Trend Detection:** Calculates 7-video moving averages to algorithmically flag sudden viewership "Spikes" and "Drops".
    - **Engagement Profiling:** Calculates a standardized interaction rate `((Likes + Comments) / Views * 100)`.
    - **Keyword Intelligence:** Tokenizes text, removes common stopwords, and calculates the exact average viewership driven by specific topics/keywords.
4.  **Data Visualization:** The script locally renders three visual graphs: keyword performance (PNG), viewership trendlines (Interactive HTML), and engagement matrices (Interactive HTML).
5.  **AI Integration (Gemini):** The Python script passes the calculated Pandas data structures into the Gemini 2.5 Flash LLM. The AI is specifically prompted to formulate an elegant Markdown report detailing _exactly_ three strategic SEO suggestions.
6.  **Pipeline Completion:** n8n retrieves the final generated `seo_insights.md` document.

## 3. Execution and Review Instructions

### Prerequisites

- A local installation of Python 3.
- Required dependencies: `pip install pandas matplotlib plotly google-api-python-client google-genai`
- A local installation of n8n.

### Running the System

The system is currently hardcoded with the API Keys and Channel ID listed in Section 1 to ensure a completely zero-touch deployment.

1.  **To run the system as-is:** Execute the provided `youtube_seo_automation.py` via the command line (`python youtube_seo_automation.py`). This will autonomously fetch data from "Firstpost", run the calculations, generate the charts, and produce the AI Markdown report.
2.  **Analyzing a Different Channel:** To evaluate a different SEO competitor, simply open `youtube_seo_automation.py` in any text editor. Locate the `CHANNEL_ID` variable on line 18 and replace it with any 24-character YouTube Channel ID (e.g., `UCBJycsmduvYEL83R_U4JriQ` for MKBHD). Re-run the script to receive tailored analytics for that specific creator.
3.  **Deploying the Automation Engine:** Import the included `n8n_workflow.json` into an n8n dashboard workspace. Update the "Execute Command" node to point to the absolute path of the Python script on the host machine, and activate the toggle to enable scheduled, unattended executions.
