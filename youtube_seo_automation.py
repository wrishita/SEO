import os
import json
import csv
import re
from collections import Counter
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import plotly.graph_objects as go
from googleapiclient.discovery import build
from google import genai

YOUTUBE_API_KEY = ""
GEMINI_API_KEY = ""
CHANNEL_ID = "" 

def get_public_youtube_data():
    if YOUTUBE_API_KEY == "YOUR_YOUTUBE_API_KEY_HERE":
        print("ERROR: Please update the YOUTUBE_API_KEY in the script first.")
        return None

    youtube = build('youtube', 'v3', developerKey=YOUTUBE_API_KEY)
    print(f"Fetching public data for channel ID: {CHANNEL_ID}...")

    try:
        channel_response = youtube.channels().list(
            part="snippet,statistics,contentDetails",
            id=CHANNEL_ID
        ).execute()
    except Exception as e:
        print(f"Error fetching channel data: {e}")
        return None

    if not channel_response.get("items"):
        print("Channel not found. Please check the Channel ID.")
        return None

    channel_info = channel_response["items"][0]
    channel_title = channel_info["snippet"]["title"]
    channel_stats = channel_info["statistics"]
    uploads_playlist_id = channel_info["contentDetails"]["relatedPlaylists"]["uploads"]

    videos_data = []
    if uploads_playlist_id:
        playlist_response = youtube.playlistItems().list(
            part="snippet",
            playlistId=uploads_playlist_id,
            maxResults=50
        ).execute()

        video_ids = [item["snippet"]["resourceId"]["videoId"] for item in playlist_response.get("items", [])]

        if video_ids:
            videos_response = youtube.videos().list(
                part="snippet,statistics",
                id=",".join(video_ids)
            ).execute()

            for video in videos_response.get("items", []):
                videos_data.append({
                    "videoId": video["id"],
                    "title": video["snippet"]["title"],
                    "publishedAt": video["snippet"]["publishedAt"],
                    "viewCount": int(video["statistics"].get("viewCount",  0)),
                    "likeCount": int(video["statistics"].get("likeCount", 0)),
                    "commentCount": int(video["statistics"].get("commentCount", 0))
                })

    return {
        "channel_name": channel_title,
        "channel_statistics": channel_stats,
        "recent_videos": videos_data
    }

def extract_top_keywords(df, top_n=10):
    stop_words = set(['the', 'and', 'to', 'of', 'a', 'in', 'is', 'for', 'on', 'with', 'as', 'at', 'by', 'an', 'this', 'how', 'why', 'what', 'it', 'be', 'are', 'not', 'that', 'from', 'you', 'i', 'my', 'we', 'vs', 'live', 'in', '-', '|'])
    
    all_words = []
    for title in df['title']:
        clean_title = re.sub(r'[^\w\s]', '', title.lower())
        words = clean_title.split()
        filtered_words = [word for word in words if word not in stop_words and not word.isdigit() and len(word) > 2]
        all_words.extend(filtered_words)
        
    keyword_counts = Counter(all_words).most_common(top_n)
    
    keyword_performance = []
    for keyword, count in keyword_counts:
        mask = df['title'].str.lower().str.contains(r'\b' + re.escape(keyword) + r'\b', regex=True, na=False)
        avg_views = df[mask]['viewCount'].mean()
        keyword_performance.append({
            'keyword': keyword,
            'frequency': count,
            'avg_views': int(avg_views) if pd.notna(avg_views) else 0
        })
        
    return pd.DataFrame(keyword_performance)

def analyze_and_visualize(data):
    if not data or not data.get('recent_videos'):
        print("No video data to analyze.")
        return None

    print("Running Advanced Pandas Data Analysis...")
    df = pd.DataFrame(data['recent_videos'])
    
    df['publishedAt'] = pd.to_datetime(df['publishedAt'])
    df = df.sort_values(by='publishedAt').reset_index(drop=True)
    
    df['engagementRate'] = ((df['likeCount'] + df['commentCount']) / df['viewCount'] * 100).fillna(0).round(2)

    df['moving_avg_views'] = df['viewCount'].rolling(window=7, min_periods=1).mean()
    
    df['publishedAt_str'] = df['publishedAt'].astype(str)

    df['is_drop'] = df['viewCount'] < (df['moving_avg_views'] * 0.5)
    drops_df = df[df['is_drop']][['title', 'publishedAt_str', 'viewCount', 'moving_avg_views']]
    
    df['is_spike'] = df['viewCount'] > (df['moving_avg_views'] * 2.0)
    spikes_df = df[df['is_spike']][['title', 'publishedAt_str', 'viewCount', 'moving_avg_views']]

    keywords_df = extract_top_keywords(df, top_n=15)
    
    analysis_summary = {
        "channel_averages": {
            "view_count": int(df['viewCount'].mean()),
            "engagement_rate": float(df['engagementRate'].mean())
        },
        "top_performing_keywords": keywords_df.to_dict(orient='records'),
        "recent_spikes": spikes_df.to_dict(orient='records'),
        "recent_severe_drops": drops_df.to_dict(orient='records')
    }

    print("Generating Visualizations...")
    
    plt.figure(figsize=(12, 7))
    if not keywords_df.empty:
        kw_sorted = keywords_df.sort_values('avg_views', ascending=True)
        bars = plt.barh(kw_sorted['keyword'], kw_sorted['avg_views'], color='#2ca02c')
        plt.xlabel('Average Views per Video')
        plt.title('Top Keywords vs. Average View Performance')
        for bar, freq in zip(bars, kw_sorted['frequency']):
            plt.text(bar.get_width(), bar.get_y() + bar.get_height()/2, f' Used {freq}x', 
                     va='center', ha='left', fontsize=9)
        plt.tight_layout()
        plt.savefig('youtube_keyword_performance.png')
        print("Saved: youtube_keyword_performance.png")
    else:
        plt.close()

    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(x=df['publishedAt'], y=df['viewCount'], mode='lines+markers', name='Actual Views', marker=dict(color='blue', opacity=0.5)))
    fig_line.add_trace(go.Scatter(x=df['publishedAt'], y=df['moving_avg_views'], mode='lines', name='7-Video Moving Avg', line=dict(color='red', width=3)))
    
    drop_points = df[df['is_drop']]
    if not drop_points.empty:
        fig_line.add_trace(go.Scatter(x=drop_points['publishedAt'], y=drop_points['viewCount'], mode='markers', name='Significant Drop', marker=dict(color='black', size=10, symbol='x')))

    fig_line.update_layout(title='Viewership Trends & Moving Average (Last 50 Videos)', xaxis_title='Publish Date', yaxis_title='Views')
    fig_line.write_html("youtube_view_trends.html")
    print("Saved: youtube_view_trends.html")

    median_views = df['viewCount'].median()
    median_eng = df['engagementRate'].median()
    
    plt.figure(figsize=(10, 7))
    plt.scatter(df['viewCount'], df['engagementRate'], alpha=0.6, c='purple', s=df['commentCount'].clip(upper=1000)/5 + 20)
    
    plt.axvline(x=median_views, color='gray', linestyle='--')
    plt.axhline(y=median_eng, color='gray', linestyle='--')

    max_view = df['viewCount'].max()
    max_eng = df['engagementRate'].max()

    plt.annotate('Top Performers\n(High View, High Eng)', 
                 xy=(median_views + (max_view - median_views)/4, median_eng + (max_eng - median_eng)/4), xycoords='data', 
                 xytext=(1.05, 0.8), textcoords='axes fraction',
                 arrowprops=dict(arrowstyle="->", color='green', lw=1.5),
                 color='green', fontweight='bold', va='center', ha='left')

    plt.annotate('Loyal Core\n(Low View, High Eng)', 
                 xy=(median_views * 0.5, median_eng + (max_eng - median_eng)/4), xycoords='data', 
                 xytext=(-0.35, 0.8), textcoords='axes fraction',
                 arrowprops=dict(arrowstyle="->", color='blue', lw=1.5),
                 color='blue', fontweight='bold', va='center', ha='right')

    plt.annotate('Viral Reach\n(High View, Low Eng)', 
                 xy=(median_views + (max_view - median_views)/4, median_eng * 0.5), xycoords='data', 
                 xytext=(1.05, 0.2), textcoords='axes fraction',
                 arrowprops=dict(arrowstyle="->", color='orange', lw=1.5),
                 color='orange', fontweight='bold', va='center', ha='left')
    
    plt.xlabel('Total Views')
    plt.ylabel('Engagement Rate (%)')
    plt.title('Engagement Matrix: Views vs. Interaction Rate')
    plt.subplots_adjust(left=0.25, right=0.75)
    plt.savefig('youtube_engagement_matrix.png', bbox_inches='tight')
    plt.close()

    return analysis_summary

def analyze_with_ai(data, pandas_analysis):
    if GEMINI_API_KEY == "YOUR_GEMINI_API_KEY_HERE":
        print("ERROR: Please update the GEMINI_API_KEY in the script first.")
        return None

    os.environ["GEMINI_API_KEY"] = GEMINI_API_KEY
    client = genai.Client()

    prompt = f"""
    You are an elite YouTube SEO strategist and Data Analyst. I plotted deep trend and keyword data for the channel "{data.get('channel_name')}".

    Here is the Pandas deep analysis summary:
    {json.dumps(pandas_analysis, indent=2)}

    Please provide a concise but deep competitor analysis. Your output MUST include:
    1. **Keyword Analysis**: Which specific keywords or topics from the data are reliably driving above-average views?
    2. **Trend & Drop Report**: Note any significant drops identified. What types of videos caused them? What caused the spikes?
    3. **Strategy Recommendations**: EXACTLY 2-3 specific, actionable SEO/Content improvements a competing channel should implement based strictly on interpreting this data.
    
    Format the output elegantly in Markdown. Do not hallucinate; stick to the provided JSON data.
    """

    print("Generating AI insights with Gemini...")
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as e:
        print(f"Error generating insights: {e}")
        return None

def main():
    data = get_public_youtube_data()
    if not data:
        return
    
    with open('youtube_seo_data.json', 'w') as f:
        json.dump(data, f, indent=2)

    if data.get('recent_videos'):
        df = pd.DataFrame(data['recent_videos'])
        df.to_csv('youtube_seo_data.csv', index=False)
        print("Saved raw 50-video dataset (JSON & CSV)")

    pandas_analysis = analyze_and_visualize(data)

    insights = analyze_with_ai(data, pandas_analysis)
    if insights:
        with open('seo_insights.md', 'w', encoding='utf-8') as f:
            f.write(insights)
        print("Automation completed successfully.")
    else:
        print("Automation failed during AI analysis.")

if __name__ == "__main__":
    main()
