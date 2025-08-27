import base64
import requests
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler
from datetime import datetime
from sklearn.metrics.pairwise import cosine_similarity
import spotipy
from spotipy.oauth2 import SpotifyOAuth
import os
from dotenv import load_dotenv

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Step 1: Get Spotify API Access Token ---

# IMPORTANT: Replace with your own Client ID and Client Secret
CLIENT_ID = os.getenv('CLIENT_ID')
CLIENT_SECRET = os.getenv('CLIENT_SECRET')

# Base64 encode the client ID and client secret
client_credentials = f"{CLIENT_ID}:{CLIENT_SECRET}"
client_credentials_base64 = base64.b64encode(client_credentials.encode())

# Request the access token
token_url = 'https://accounts.spotify.com/api/token'
headers = {
    'Authorization': f'Basic {client_credentials_base64.decode()}'
}
data = {
    'grant_type': 'client_credentials'
}
response = requests.post(token_url, data=data, headers=headers)

if response.status_code == 200:
    access_token = response.json()['access_token']
    print("Access token obtained successfully.")
else:
    print("Error obtaining access token.")
    print(response.json())
    exit()

# --- Step 2: Fetch Playlist Data ---

def get_trending_playlist_data(playlist_id, access_token):
    '''Fetches and processes track data from a given Spotify playlist.'''
    sp = spotipy.Spotify(auth=access_token)
    playlist_tracks = sp.playlist_tracks(playlist_id, fields='items(track(id, name, artists, album(id, name, release_date), popularity, explicit, external_urls))')

    music_data = []
    for track_info in playlist_tracks['items']:
        track = track_info['track']
        if not track or not track['id']:
            continue

        track_id = track['id']
        audio_features = sp.audio_features(track_id)[0]

        track_data = {
            'Track Name': track['name'],
            'Artists': ', '.join([artist['name'] for artist in track['artists']]),
            'Album Name': track['album']['name'],
            'Album ID': track['album']['id'],
            'Track ID': track_id,
            'Popularity': track['popularity'],
            'Release Date': track['album']['release_date'],
            'Duration (ms)': audio_features['duration_ms'] if audio_features else None,
            'Explicit': track.get('explicit', None),
            'External URLs': track.get('external_urls', {}).get('spotify', None),
            'Danceability': audio_features['danceability'] if audio_features else None,
            'Energy': audio_features['energy'] if audio_features else None,
            'Key': audio_features['key'] if audio_features else None,
            'Loudness': audio_features['loudness'] if audio_features else None,
            'Mode': audio_features['mode'] if audio_features else None,
            'Speechiness': audio_features['speechiness'] if audio_features else None,
            'Acousticness': audio_features['acousticness'] if audio_features else None,
            'Instrumentalness': audio_features['instrumentalness'] if audio_features else None,
            'Liveness': audio_features['liveness'] if audio_features else None,
            'Valence': audio_features['valence'] if audio_features else None,
            'Tempo': audio_features['tempo'] if audio_features else None,
        }
        music_data.append(track_data)

    return pd.DataFrame(music_data)

# --- Step 3: Process Data and Build Recommender ---

playlist_id = '37i9dQZF1DX76Wlfdnj7AP'
music_df = get_trending_playlist_data(playlist_id, access_token)

# Drop rows with missing release dates if any
music_df.dropna(subset=['Release Date'], inplace=True)

# Normalize the music features
scaler = MinMaxScaler()
music_features_cols = ['Danceability', 'Energy', 'Key', 'Loudness', 'Mode', 'Speechiness', 'Acousticness', 'Instrumentalness', 'Liveness', 'Valence', 'Tempo']
music_features = music_df[music_features_cols].values
music_features_scaled = scaler.fit_transform(music_features)

def calculate_weighted_popularity(release_date):
    '''Calculates a weight for a song based on its release date.'''
    try:
        release_date = datetime.strptime(release_date, '%Y-%m-%d')
        time_span = datetime.now() - release_date
        weight = 1 / (time_span.days + 1)
        return weight
    except (ValueError, TypeError):
        # Handle cases with different date formats or invalid dates
        return 0.1 # Return a default low weight

def content_based_recommendations(input_song_name, num_recommendations=5):
    '''Generates recommendations based on song audio features.'''
    if input_song_name not in music_df['Track Name'].values:
        print(f"\n'{input_song_name}' not found in the dataset. Please enter a valid song name.")
        return pd.DataFrame()

    input_song_index = music_df[music_df['Track Name'] == input_song_name].index[0]
    similarity_scores = cosine_similarity([music_features_scaled[input_song_index]], music_features_scaled)
    similar_song_indices = similarity_scores.argsort()[0][::-1][1:num_recommendations + 1]

    return music_df.iloc[similar_song_indices][['Track Name', 'Artists', 'Album Name', 'Release Date', 'Popularity']]

def hybrid_recommendations(input_song_name, num_recommendations=5, alpha=0.5):
    '''Generates hybrid recommendations based on content and weighted popularity.'''
    if input_song_name not in music_df['Track Name'].values:
        print(f"\n'{input_song_name}' not found in the dataset. Please enter a valid song name.")
        return pd.DataFrame()

    content_based_rec = content_based_recommendations(input_song_name, num_recommendations)

    # Calculate weighted popularity for all songs
    music_df['Weighted Popularity'] = music_df.apply(
        lambda row: row['Popularity'] * calculate_weighted_popularity(row['Release Date']), axis=1
    )

    # Sort content-based recommendations by weighted popularity
    if not content_based_rec.empty:
        # Merge to get the weighted popularity for the recommended songs
        rec_with_popularity = pd.merge(content_based_rec, music_df[['Track Name', 'Weighted Popularity']], on='Track Name', how='left')
        # Sort by the new weighted popularity score
        hybrid_recs = rec_with_popularity.sort_values(by='Weighted Popularity', ascending=False)
    else:
        hybrid_recs = pd.DataFrame()

    return hybrid_recs.drop(columns=['Weighted Popularity'])

# --- Step 4: Get Recommendations ---

def get_recommendations(input_song_name, num_recommendations=5):
    recommendations = hybrid_recommendations(input_song_name, num_recommendations=num_recommendations)
    return recommendations

if __name__ == "__main__":
    # This block will only run when the script is executed directly
    # You can use it for testing the recommender logic independently
    if music_df.empty:
        print("Could not fetch any music data. Exiting.")
    else:
        test_song = "I'm Good (Blue)"
        recommendations = get_recommendations(test_song)
        print(f"\nHybrid recommended songs for '{test_song}':")
        if not recommendations.empty:
            print(recommendations)
        else:
            print("Could not generate recommendations.")
