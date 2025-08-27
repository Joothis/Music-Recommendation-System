# 🎵 Music Recommendation System

![Python](https://img.shields.io/badge/python-3.9-blue.svg)
![Flask](https://img.shields.io/badge/flask-2.0-green.svg)
![Spotify API](https://img.shields.io/badge/Spotify-API-black.svg?logo=spotify)

A simple yet powerful music recommendation system that uses the Spotify API to suggest songs based on a hybrid of content-based filtering and popularity.

---

## ✨ Features

- **Hybrid Recommendations**: Combines song audio features (like danceability, energy) with weighted popularity for relevant suggestions.
- **Spotify Integration**: Fetches real-time track data directly from Spotify's massive library.
- **Web Interface**: A clean and modern web UI to interact with the recommendation engine.
- **Easy Setup**: Runs as a single, self-contained web application.

---

## 📸 Screenshot

*A preview of the application's user interface.*

![App Screenshot](image.png)  
*Note: Replace the URL with a real screenshot of the running application.*

---

## ⚙️ How It Works

The recommendation engine follows a hybrid approach:

1.  **Data Collection**: Fetches a list of popular tracks and their detailed audio features from a specified Spotify playlist.
2.  **Content-Based Filtering**: When you input a song, the system calculates the cosine similarity between your song's audio features (danceability, energy, tempo, etc.) and all other songs in the dataset. This finds songs that sound musically similar.
3.  **Popularity Weighting**: To ensure recommendations are fresh and relevant, a weighted popularity score is calculated. This score gives more weight to newer releases, boosting their recommendation potential.
4.  **Hybrid Sorting**: The musically similar songs from the content-based filter are then sorted by their weighted popularity score. This ensures the final recommendations are not just similar, but also current and popular.

---

## 📂 Project Structure

```
. 
├── .env                # Stores secret API keys (created from .env.example)
├── .env.example        # Example for the .env file
├── .gitignore          # Files and folders to be ignored by Git
├── LICENSE             # Project license file
├── main.py             # Main application file (Flask backend and recommendation logic)
├── README.md           # This readme file
├── requirements.txt    # Python dependencies
├── static              # Contains static files (CSS, JS)
│   ├── script.js
│   └── style.css
└── templates           # Contains HTML templates
    └── index.html
```

---

## 🛠️ Tech Stack

- **Backend**: Python, Flask
- **Data Science**: Pandas, NumPy, Scikit-learn
- **APIs**: Spotify Web API (via Spotipy)
- **Frontend**: HTML5, CSS3, JavaScript

---

## 🚀 Getting Started

Follow these instructions to get the project up and running on your local machine.

### Prerequisites

- [Python 3.7+](https://www.python.org/downloads/)
- `pip` (Python package installer)

### Installation & Setup

1.  **Clone the repository**
    *Note: Replace `your-username` with your actual GitHub username.*
    ```sh
    git clone https://github.com/your-username/music-recommendation-system.git
    cd music-recommendation-system
    ```

2.  **Set up your Spotify API Credentials**
    - Go to the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard/) and create an app.
    - Rename the `.env.example` file to `.env`.
    - Open the `.env` file and paste your Client ID and Client Secret.
      ```
      CLIENT_ID='your_spotify_client_id'
      CLIENT_SECRET='your_spotify_client_secret'
      ```

3.  **Install the required dependencies**
    ```sh
    pip install -r requirements.txt
    ```

4.  **Run the application**
    ```sh
    python main.py
    ```
    The application will automatically open in your default web browser at `http://127.0.0.1:5000`.

---

## Usage

1.  Once the application is running, you will see the web interface.
2.  Type the name of a song that is likely to be on a popular playlist (e.g., "I'm Good (Blue)", "Blinding Lights").
3.  Click the "Get Recommendations" button.
4.  A list of recommended songs will appear below.

---

## 🤝 Contributing

Contributions are welcome! If you have ideas for improvements or find a bug, please feel free to open an issue or submit a pull request.

1.  Fork the Project
2.  Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3.  Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4.  Push to the Branch (`git push origin feature/AmazingFeature`)
5.  Open a Pull Request

---


