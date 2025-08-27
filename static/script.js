document.getElementById('recommend-btn').addEventListener('click', () => {
    const songName = document.getElementById('song-input').value;
    if (!songName) {
        alert('Please enter a song name.');
        return;
    }

    fetch('http://127.0.0.1:5000/recommend', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ song_name: songName })
    })
    .then(response => response.json())
    .then(data => {
        const recommendationsContainer = document.getElementById('recommendations-container');
        recommendationsContainer.innerHTML = ''; // Clear previous recommendations

        if (data.error && data.error.includes("Music data not loaded")) {
            recommendationsContainer.innerHTML = `<p style="color: #ffc107;">The initial music data from Spotify hasn't loaded yet. Please check the backend terminal for any errors (like invalid API keys) and try again in a moment.</p>`;
            return;
        } else if (data.error) {
            recommendationsContainer.innerHTML = `<p style="color: red;">${data.error}</p>`;
            return;
        }

        if (data.length === 0) {
            recommendationsContainer.innerHTML = '<p>No recommendations found.</p>';
            return;
        }

        data.forEach(song => {
            const songElement = document.createElement('div');
            songElement.classList.add('recommendation');
            songElement.innerHTML = `
                <h3>${song['Track Name']}</h3>
                <p><strong>Artists:</strong> ${song['Artists']}</p>
                <p><strong>Album:</strong> ${song['Album Name']}</p>
                <p><strong>Release Date:</strong> ${song['Release Date']}</p>
            `;
            recommendationsContainer.appendChild(songElement);
        });
    })
    .catch(error => {
        console.error('Error:', error);
        const recommendationsContainer = document.getElementById('recommendations-container');
        recommendationsContainer.innerHTML = '<p style="color: red;">An error occurred while fetching recommendations.</p>';
    });
});
