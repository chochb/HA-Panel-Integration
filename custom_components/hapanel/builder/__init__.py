"""Dashboard builder (from 0.60.0): generates a Lovelace dashboard from floors, areas and devices.

Pure Python (no Home Assistant imports) so it can be tested without HA:
- model.py: snapshot of registries/states -> house model (floors, rooms, grouped entities)
- render.py: house model + settings -> Lovelace config (standard, Mushroom or Bubble cards)
- settings.py: builder settings with defaults

The layout rules (rooms by floor, order heating/lights/sockets/rest, status counters, notices for "window open while
heating" and "time to air") follow the ideas of HausPanel by Alpaca Labs (MIT, https://github.com/alpacalabs-de/hauspanel).
The HA glue lives in ../builder_ha.py, the derived entities in ../builder_entities.py.
"""
