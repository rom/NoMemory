"""Writes web/assets/cards.json: decks and cards with their names, shared by the server and the browser."""
import json, os, sys
sys.path.insert(0, __file__.rsplit('/', 1)[0])
import cards

out = sys.argv[1] if len(sys.argv) > 1 else 'web/assets/cards.json'
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, 'w') as f:
    json.dump(dict(
        decks=[dict(id=k, series='grownup' if k in cards.GROWN else 'kids', name=dict(en=d[0], sv=d[1]), light=d[2], dark=d[3]) for k, d in cards.DECKS.items()],
        cards=[dict(id=k, deck=c['deck'], name=dict(en=c['en'], sv=c['sv'])) for k, c in cards.CARDS.items()]), f, ensure_ascii=False, indent=1)
