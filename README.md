# YouTube SEO Analyzer 🚀📈

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![Gemini AI](https://img.shields.io/badge/AI-Google_Gemini-orange.svg)
![n8n](https://img.shields.io/badge/Orchestrator-n8n-FF6666.svg)
![Pandas](https://img.shields.io/badge/Data-Pandas-150458.svg)
![DataViz](https://img.shields.io/badge/DataViz-Matplotlib%20%7C%20Plotly-3F4F75.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

An automated, intelligent SEO data pipeline designed to collect, deeply analyze, and interpret performance metrics from any competitor YouTube channel. This system utilizes real-world YouTube Data API metrics, applies advanced statistical trend analysis with Pandas, and leverages Google's Gemini AI to autonomously generate actionable, data-driven SEO recommendations.

---

## ✨ Features & Architecture

This pipeline operates automatically via an n8n orchestrator, triggering a Python-based analytical engine.

1. **Automated Data Harvesting:** Connects to the YouTube Data API v3 to securely extract the latest 50 videos from a target competitor channel, pulling titles, publish dates, views, likes, and comments.
2. **Deep Data Analysis (Pandas):**
   - **Engagement Profiling:** Calculates true audience interaction rates `((Likes + Comments) / Views * 100)`.
   - **Trend & Drop Detection:** Analyzes view velocity using a 7-video moving average to mathematically identify viral "Spikes" and concerning "Drops".
   - **Keyword Intelligence:** Tokenizes video titles, removes common stop-words, and calculates exactly how many average views specific topics and keywords drive for the channel.
3. **Automated Data Visualization:** Silently renders publication-quality analytical graphs:
   - `youtube_keyword_performance.png`: Matplotlib bar chart of top keyword ROI.
   - `youtube_view_trends.html`: Interactive Plotly timeline of channel momentum.
   - `youtube_engagement_matrix.png`: Quadrant matrix identifying "Loyal Core" vs "Viral Reach" videos.
4. **AI-Powered Insights (Gemini):** Injects the structured statistical data into the Gemini 2.5 Flash LLM. The AI digests the exact keyword performance and trend anomalies to output a beautiful, actionable `seo_insights.md` Markdown strategy report.

---

## 🛠️ Tech Stack

- **Orchestration:** [n8n](https://n8n.io/) (Scheduled automated workflows)
- **Core Engine:** [Python 3](https://www.python.org/)
- **Data Manipulation:** [Pandas](https://pandas.pydata.org/), Collections, Regex
- **Data Visualization:** [Matplotlib](https://matplotlib.org/), [Plotly](https://plotly.com/)
- **Artificial Intelligence:** [Google Gemini API](https://ai.google.dev/) (gemini-2.5-flash)
- **Data Ingestion:** [YouTube Data API v3](https://developers.google.com/youtube/v3)

---

## 🚀 Getting Started

### 1. Installation

Clone down the repository and set up a virtual environment:
```bash
git clone https://github.com/yourusername/youtube-seo-analyzer.git
cd youtube-seo-analyzer

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

*(Note: Ensure your `requirements.txt` includes `pandas`, `matplotlib`, `plotly`, `google-api-python-client`, and `google-genai`).*

### 2. Environment Configuration

To protect your API keys, the system relies on environment variables. 
Create a `.env` file in the root directory (do **not** commit this to GitHub) and add the following:

```env
# Google Cloud Console - YouTube Data API v3 Key
YOUTUBE_API_KEY=your_youtube_api_key_here

# Google AI Studio - Gemini API Key
GEMINI_API_KEY=your_gemini_api_key_here

# The 24-character ID of the YouTube Channel you want to analyze
CHANNEL_ID=UCz8QaiQxApLq8sLNcszYyJw 
```
*(You can find any channel's ID in their YouTube URL or via their page source).*

---

## 💻 Usage & Deployment

### Manual Execution
Run the analytics pipeline manually via the command line to test your API keys and fetch fresh data:
```bash
python youtube_seo_automation.py
```
This will immediately generate local CSV/JSON raw data backups, the 3 visual charts, and the final `seo_insights.md` AI report.

### Automated Execution (n8n)
Deploy this pipeline as a set-and-forget orchestrator:
1. Open your local or cloud n8n instance.
2. Select **Add Workflow** -> **Import from File**.
3. Import the provided `n8n_workflow.json` file.
4. Double-click the "Execute Command" node and ensure the absolute path points to your `youtube_seo_automation.py` script.
5. Toggle the workflow to **Active** to run the analysis automatically every midnight.

---

## 📊 Sample Output

By default, the script will output a strategic competitor analysis document (`seo_insights.md`). The AI will provide exactly 3 actionable SEO improvements based *strictly* on the mathematical keyword and engagement data calculated by Pandas during that specific run.

## 📄 License
This project is licensed under the MIT License.
