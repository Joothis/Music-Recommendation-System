
import base64
import requests
import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime
from sklearn.metrics.pairwise import cosine_similarity
import spotipy
import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import webbrowser
from threading import Timer

# Load environment variables from .env file
load_dotenv()

# --- Spotify API Authentication ---
CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')
access_token = None

def get_spotify_token():
    global access_token
    client_credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
    client_credentials_base64 = base64.b64encode(client_credentials.encode())
    token_url = 'https://accounts.spotify.com/api/token'
    headers = {'Authorization': f'Basic {client_credentials_base64.decode()}'}
    data = {'grant_type': 'client_credentials'}
    response = requests.post(token_url, data=data, headers=headers)
    if response.status_code == 200:
        access_token = response.json()['access_token']
        print("Access token obtained successfully.")
    else:
        print("Error obtaining access token.")
        access_token = None

# --- Music Data Fetching and Processing ---
music_df = pd.DataFrame()
music_features_scaled = None

def get_trending_playlist_data(playlist_id, token):
    sp = spotipy.Spotify(auth=token)
    try:
        playlist_tracks = sp.playlist_tracks(playlist_id, fields='items(track(id, name, artists, album(id, name, release_date), popularity, explicit, external_urls))', market='US')
        music_data = []
        for track_info in playlist_tracks['items']:
            track = track_info['track']
            if not track or not track['id']: continue
            track_id = track['id']
            audio_features_list = sp.audio_features(track_id)
            if not audio_features_list: continue
            audio_features = audio_features_list[0]
            if not audio_features: continue

            music_data.append({
                'Track Name': track['name'], 'Artists': ', '.join([a['name'] for a in track['artists']]),
                'Album Name': track['album']['name'], 'Album ID': track['album']['id'], 'Track ID': track_id,
                'Popularity': track['popularity'], 'Release Date': track['album']['release_date'],
                'Duration (ms)': audio_features.get('duration_ms'), 'Explicit': track.get('explicit'),
                'External URLs': track.get('external_urls', {}).get('spotify'),
                'Danceability': audio_features.get('danceability'), 'Energy': audio_features.get('energy'),
                'Key': audio_features.get('key'), 'Loudness': audio_features.get('loudness'),
                'Mode': audio_features.get('mode'), 'Speechiness': audio_features.get('speechiness'),
                'Acousticness': audio_features.get('acousticness'),
                'Instrumentalness': audio_features.get('instrumentalness'),
                'Liveness': audio_features.get('liveness'), 'Valence': audio_features.get('valence'),
                'Tempo': audio_features.get('tempo'),
            })
        return pd.DataFrame(music_data)
    except Exception as e:
        print(f"An error occurred while fetching playlist data: {e}")
        return pd.DataFrame()

def preprocess_data():
    global music_df, music_features_scaled
    print("Attempting to preprocess data...")
    if access_token:
        playlist_id = '37i9dQZF1DXcBWIGoYBM5M'
        print(f"Fetching data from playlist: {playlist_id}")
        music_df = get_trending_playlist_data(playlist_id, access_token)
        if not music_df.empty:
            music_df.dropna(subset=['Release Date'], inplace=True)
            scaler = MinMaxScaler()
            music_features_cols = ['Danceability', 'Energy', 'Key', 'Loudness', 'Mode', 'Speechiness', 'Acousticness', 'Instrumentalness', 'Liveness', 'Valence', 'Tempo']
            # Ensure all feature columns exist and are numeric
            for col in music_features_cols:
                if col not in music_df.columns:
                    music_df[col] = 0 # Add missing column with default value
                music_df[col] = pd.to_numeric(music_df[col], errors='coerce')
            music_df.dropna(subset=music_features_cols, inplace=True)
            
            if not music_df.empty:
                music_features = music_df[music_features_cols].values
                music_features_scaled = scaler.fit_transform(music_features)
                print("Music data preprocessed successfully.")
            else:
                print("Music dataframe is empty after cleaning.")
        else:
            print("Failed to fetch music data.")

# --- Recommendation Logic ---
def calculate_weighted_popularity(release_date):
    try:
        release_date = datetime.strptime(release_date, '%Y-%m-%d')
        time_span = datetime.now() - release_date
        return 1 / (time_span.days + 1)
    except (ValueError, TypeError):
        return 0.1

def content_based_recommendations(input_song_index, num_recommendations=5):
    similarity_scores = cosine_similarity([music_features_scaled[input_song_index]], music_features_scaled)
    similar_song_indices = similarity_scores.argsort()[0][::-1][1:num_recommendations + 1]
    return music_df.iloc[similar_song_indices]

def hybrid_recommendations(input_song_name, num_recommendations=5):
    if input_song_name not in music_df['Track Name'].values:
        return pd.DataFrame()
    input_song_index = music_df[music_df['Track Name'] == input_song_name].index[0]
    content_rec = content_based_recommendations(input_song_index, num_recommendations)
    
    if content_rec.empty:
        return pd.DataFrame()

    content_rec['Weighted Popularity'] = content_rec.apply(
        lambda row: row['Popularity'] * calculate_weighted_popularity(row['Release Date']), axis=1
    )
    return content_rec.sort_values(by='Weighted Popularity', ascending=False)

# --- Flask Web Server ---
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    song_name = data.get('song_name')
    if not song_name:
        return jsonify({'error': 'Song name is required.'}), 400
    if music_df.empty:
        return jsonify({'error': 'Music data not loaded. Check backend logs.'}), 500
    
    recommendations = hybrid_recommendations(song_name)
    if recommendations.empty:
        return jsonify([]) # Return empty list if no recommendations
        
    return recommendations.to_json(orient='records')

def open_browser():
      webbrowser.open_new('http://127.0.0.1:5000/')

if __name__ == '__main__':
    get_spotify_token()
    preprocess_data()
    Timer(1, open_browser).start()
    app.run(port=5000, debug=False)
