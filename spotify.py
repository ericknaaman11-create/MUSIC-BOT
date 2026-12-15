import os
import re
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials


def get_spotify():
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    if not client_id or not client_secret:
        raise ValueError("Configure SPOTIFY_CLIENT_ID e SPOTIFY_CLIENT_SECRET no .env.")
    auth = SpotifyClientCredentials(client_id=client_id, client_secret=client_secret)
    return spotipy.Spotify(auth_manager=auth)


def search_music(query):
    spotify = get_spotify()
    results = spotify.search(q=query, type="track", limit=5)
    tracks = []
    for item in results["tracks"]["items"]:
        artists = ", ".join(artist["name"] for artist in item["artists"])
        tracks.append({
            "name": item["name"],
            "artist": artists,
            "url": item["external_urls"]["spotify"],
        })
    return tracks


def get_playlist(playlist_url):
    match = re.search(r"playlist/([a-zA-Z0-9]+)", playlist_url)
    if not match:
        raise ValueError("Link de playlist inválido.")
    playlist_id = match.group(1)
    spotify = get_spotify()
    playlist = spotify.playlist(playlist_id, fields="name")
    results = spotify.playlist_items(playlist_id, limit=20)
    tracks = []
    for item in results["items"]:
        track = item.get("track")
        if not track:
            continue
        artists = ", ".join(artist["name"] for artist in track["artists"])
        tracks.append({
            "name": track["name"],
            "artist": artists,
            "url": track["external_urls"]["spotify"],
        })
    return playlist["name"], tracks
