"""UI package for the Song Vault application."""

from .vault_view import VaultView  # re-export for convenience
from .search_view import SearchView
from .add_song_view import AddSongView
from .welcome_view import WelcomeView

__all__ = ["VaultView", "SearchView", "AddSongView", "WelcomeView"]
