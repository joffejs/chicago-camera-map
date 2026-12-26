# Chicago traffic camera map

Every speed camera and red-light camera in Chicago on one map, plus a drive mode that warns you before each camera that watches your direction of travel.

![Map of Chicago's speed and red-light cameras](docs/map.png)

## What it does

- **Map.** All of the city's speed cameras (amber squares) and red-light cameras (red circles), drawn on Chicago's street grid. Pan, pinch or scroll to zoom. Zoom in to see arrows showing which direction of traffic each camera watches.
- **Street search.** Type a street ("Western", "79th") to highlight and list its cameras.
- **Camera details.** Tap a camera to see its cross street, the direction it watches, when it went live and a link to open it in Apple Maps.
- **Drive mode.** When a camera is about 1,000 feet ahead and it watches your direction of travel, the page shows a banner and gives a spoken alert. Cameras that only watch the other direction, or cross traffic, stay quiet. A built-in demo drive runs up Western Ave from 55th St to Lawrence.

![Drive mode alert on Western Ave](docs/drive-demo.png)

## How the alert logic works

Each camera in the city's data lists the directions of travel it monitors (NB, SB, EB, WB, and diagonals like NWB). As you drive, the page:

1. reads your position and heading from GPS (or works out your heading from successive fixes);
2. keeps the cameras whose monitored direction is within 45° of your heading;
3. alerts when one of those is within 320 m (about 1,000 ft), within 35° of straight ahead and within 150 m of your line of travel;
4. alerts once per camera, re-arming after you've passed it.

When no camera is close, the banner shows the next one on your line of travel and how far away it is.

## Data

- [Speed Camera Locations](https://data.cityofchicago.org/d/4i42-qv3h) and [Red Light Camera Locations](https://data.cityofchicago.org/d/thvf-6diy), City of Chicago Data Portal
- [Boundaries - City](https://data.cityofchicago.org/d/qqq8-j68g), simplified for the basemap

There are no map tiles and no API keys. The basemap is the city boundary plus major streets. `scripts/derive_streets.py` fits each street's line through the camera addresses on it, and falls back to Chicago's address grid where a street has no cameras. The page is one self-contained HTML file of about 70 KB.

A GitHub Action (`.github/workflows/refresh-data.yml`) pulls the camera lists every Monday, rebuilds the page and commits it if anything changed.

## Run it locally

```sh
pip install numpy
python scripts/fetch_data.py   # download the latest camera lists
python build.py                # inline the data into index.html
open index.html
```

`src/index.template.html` is the page source; `build.py` fills in the data.

To use drive mode on a phone, the page has to be served over HTTPS so the browser can share your location. GitHub Pages works for this on a public repo, or on a private repo with a paid GitHub plan.

## Limits

- Browsers on iPhone pause web pages in the background, so keep the page open on screen (on a dash mount) while you drive. Turn on location for Safari websites in iOS Settings.
- The city's lists can lag behind new installs, and street lines on the map are approximate.
- This is a heads-up, not a substitute for watching the road and the speed limit.
