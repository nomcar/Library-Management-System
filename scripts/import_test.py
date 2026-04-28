import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import main
import database
import ui.vault_view
import ui.add_song_view
import ui.search_view
import ui.welcome_view

print('Imported modules OK')
print('predefined count:', len(database.get_predefined_songs()))
print('search for artist "Mitski":', database.search_songs('artist', 'Mitski'))
