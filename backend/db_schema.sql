CREATE DATABASE IF NOT EXISTS song_db;
USE song_db;

-- Module 2: Database Design

CREATE TABLE IF NOT EXISTS songs (
    song_id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    movie VARCHAR(255),
    singer VARCHAR(255),
    genre VARCHAR(100),
    language VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lyrics (
    lyric_id INT AUTO_INCREMENT PRIMARY KEY,
    song_id INT,
    original_lyrics TEXT,
    romanized_lyrics TEXT,
    FOREIGN KEY (song_id) REFERENCES songs(song_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS song_context (
    context_id INT AUTO_INCREMENT PRIMARY KEY,
    song_id INT,
    context_tag VARCHAR(100),
    confidence FLOAT,
    FOREIGN KEY (song_id) REFERENCES songs(song_id) ON DELETE CASCADE
);

-- Storing embeddings as JSON (or BLOB) for simplicity in MySQL
-- In production, we might use a vector database or specific vector extension
CREATE TABLE IF NOT EXISTS embeddings (
    embedding_id INT AUTO_INCREMENT PRIMARY KEY,
    song_id INT,
    vector_data JSON, 
    FOREIGN KEY (song_id) REFERENCES songs(song_id) ON DELETE CASCADE
);
