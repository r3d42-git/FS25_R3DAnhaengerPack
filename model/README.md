# Blender-Modellstudie

Die Python-Quellen erzeugen die Modelle von TK 15, DK 15, DK 20 und TK 20 auf Basis der Fahrprobe 0.1.0.3. Blender 5.3.1 wurde zur Prüfung verwendet. Vom Repository-Stamm aus starten.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P model/generate.py
```

Blender schreibt die Studie nach `build/R3D-AnhaengerPack.blend`. Jede Variante liegt in einer eigenen Sammlung mit getrennten Baugruppen für Fahrgestell und Pritsche. Die Sammlung **Bordwanderhöhung** lässt sich im Outliner einblenden. Die Szene verwendet Meter. Die Anhänger stehen für den Vergleich nebeneinander.

Die Modellteile haben Drehpunkte für die drei Kipprichtungen, die Bordwände und die Verschlüsse. Der Hydraulikzylinder und seine fünf Stufen sind einzeln bearbeitbar. Bei den DK liegen der Drehkranz und das Deichselgelenk an den Originalpositionen. Bei den TK lässt sich der Stützfuß verschieben. Im 3D-Viewport lassen sich die Drehpunkte über **Overlays → Extras** einblenden.

Die Räder sind prozedurale Platzhalter mit den Nennmaßen der Studie. Sie liegen in der eigenen Sammlung **Platzhalterräder**. Das Skript benötigt keine Spieldateien und keine Texturen. Spielanimationen, Kollisionen und die LS25-Materialeffekte gehören zur separat ausgelieferten Mod-ZIP.

`trailer_model.py` setzt die Varianten zusammen. Die Geometrie in `drawbar.py`, `turntable.py` und `trailer_hitch.py` stammt aus dem Anhänger-Pack. Die gemeinsamen R3D-Quellen für Pritsche, Hydraulik, Gusskupplung und Lampen wurden auf die Modellfunktionen der Studie zugeschnitten.
