# Peperbus – toren Sint-Gertrudiskerk, Bergen op Zoom (FreeCAD)

<a href="https://nelleke-3d-modelleke.github.io/peperbus/"><img src="https://raw.githubusercontent.com/nelleke-3d-modelleke/.github/main/profile/beeld/logo.png" align="right" width="130" alt="Nelleke 3D Modelleke"></a>

**[Vlieg rond dit model in je browser](https://nelleke-3d-modelleke.github.io/peperbus/)**

![peperbus](renders/zuidwest.png)


- `model/Peperbus.FCStd` – model (mm, x = oost, y = noord, z = 0 maaiveld, oorsprong = torenas). `model/archief/` = versies van voor het opruimen.
- `scripts/bouw.sh` – bouwt het model opnieuw uit `bouw_toren.py` (ca. 20 s; FreeCAD-AppImage moet draaien). OVERSCHRIJFT het FCStd; sluit het document dus eerst in FreeCAD (of bouw elders met `UIT=/pad/x.FCStd`). Daarna `scripts/inkleuren.py` draaien (zie kop van dat bestand): opent, kleurt volgens `kleuren.json` en slaat op. FreeCAD reageert dan ca. 1,5 minuut niet.
- `scripts/render.sh --camera markt|zuidwest|zuidoost|noordwest|achtkant|portaal|steunbeer|top|galm` – Blender-render.
- `referentie/` – foto's en tekeningen: Wikimedia Commons (herkomst in `commons.json`; licentie per foto daar nakijken) en `dbnl/` (Haakma Wagenaar 1991).

## Opbouw van het model
- Hoofdgroepen `1 Romp` t/m `6 Koepel en lantaarn`, met subgroepen (Metselwerk, Lijstwerk, Galmgaten, Uurwerk, Carillon ...).
- Wat vaker voorkomt is EEN keer getekend in de verborgen groep `0 Onderdelen` (objectnaam `Def_...`) en wordt geplaatst met een App::Link-reeks, label eindigt op `(52x)`. Vorm of kleur van het onderdeel wijzigen = overal gewijzigd. In het script: `reeks(...)`; unieke delen: `zet(...)`.
- Stenen: vlakken die na een kwartslag om de torenas gelijk zijn, delen een mesh (`Stenen gevels Z+O+N+W` enz.); de rest zit in `Stenen overig`.

## Herkomst maten
- Gepubliceerd: totale hoogte 62,10 m.
- Tekening D. van Stolk 1750 (voet = 314 mm, Rijnlands aangenomen): romp 33 3/4 voet, muren 5 voet 9 duim, achtkant 26 1/2, lantaarn 10 1/2 voet.
- Hoogten en vensters: teruggerekend uit de marktfoto (Gertrudiskerk1), schatting +-0,3 m.
- Aangenomen: portaaldiepte, deuren, onderste geleding noord/oost/zuid (zit achter de kerk), carillonopstelling, steenindeling. Kerk zelf niet gemodelleerd.
- Traag in beeld? Verberg de groepen 'Stenen ...'; de romp eronder is een gewoon solid.

## Hele kerk (`model/Sint-Gertrudiskerk.FCStd`)
- Toren + kerk in een document; `Peperbus.FCStd` blijft het losse torenmodel. Bouwen: `KERK=1 scripts/bouw.sh` (ca. 35 s), daarna in FreeCAD `NAAM='Sint-Gertrudiskerk'` zetten en `inkleuren.py` draaien (ca. 3 min).
- Ontwerp in `scripts/kerk.py`: travee, steunbeer, topgevel, oosttravee en venster zijn elk een keer getekend. Groep `7 Kerk` (schip, dwarsschip, koor, zijbeuk Nieuwe Werck, daken) en `8 Omgeving`.
- Renders: `scripts/render.sh --camera kerk_foto2014|kerk_zuid|kerk_oost|kerk_oostwand|kerk_portaal|kerk_lucht_zo|kerk_lucht_nw`.
- Maten: AHN-laserhoogte + BAG-omtrek (z = NAP - 9,2 m; `scripts/controle_hoogte.py`: mediaan 0,00-0,14 m per dak); vensters en lijsten uit foto's (+-0,3 m).
- Aangenomen: noordzijde (vensters gelijk aan de zuidzijde, foto's 1972), sacristieramen, portaaltje oostzijde. Plaats van de dakkapellen: luchtfoto 2026; vorm van dakkapellen, dakruiter en kruis: foto's. Schip vereenvoudigd tot een rechthoek (westgevel loopt in het echt tot ca. 1,5 m scheef). Belendende huizen en interieur niet gemodelleerd.

## Licentie
[CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/deed.nl): vrij te gebruiken en aan te passen met naamsvermelding (*nelleke-3d-modelleke*), niet commercieel. Gemaakt met hulp van Claude.

Uitgezonderd zijn gegevens van anderen, die hun eigen voorwaarden houden: hoogtekaart AHN en BAG (open data), luchtfoto's PDOK (CC BY 4.0) en buurpanden 3DBAG (CC BY 4.0, 3D geoinformation / 3DGI).

De foto's in `referentie/` zijn niet opgenomen, omdat de rechten bij de makers liggen. Herkomst en licentie van de Commons-foto's staan in `referentie/commons.json`.

## Bijwerken
Het FreeCAD-bestand in `model/` is de bron. Na een push leest GitHub het opnieuw in en werkt het de [pagina op de site](https://nelleke-3d-modelleke.github.io/peperbus/) bij, met de 3D-weergave. De beelden in `renders/` maak je zelf opnieuw met de [tooling](https://github.com/nelleke-3d-modelleke/tooling) (`scene`, daarna `render` of `renders`); FreeCAD en Blender zitten daarin. Let op: `bouw` maakt het model opnieuw uit de scripts en overschrijft wijzigingen die met de hand in FreeCAD zijn gedaan.
