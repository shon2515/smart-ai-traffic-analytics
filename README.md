# Smart AI Traffic Analytics

**[Try the live demo](https://smart-ai-traffic-analytics-dmrgelyozubtikphbaw2pe.streamlit.app/)** · [Example results](#example-results) · [Run locally](#run-locally)

Count pedestrians and vehicles moving in each direction across a line in recorded footage. Inspect individual crossings by timestamp, compare the original and annotated videos side by side, and export a report.

For example, a parking manager can place a line across a driveway, review the busiest seconds of a clip and check whether a car that reversed across the line generated two events.

## Try it in the browser

1. Open the demo to see a sample report. Upload an authorized MP4, MOV or AVI file up to **30 MB and 30 seconds**. H.264 MP4 works best for playback.
2. Choose **Fast** or **Detail**. Place a horizontal or vertical line across the path of travel and set the minimum detection confidence.
3. Select **Analyze video**. Check the direction chart, object breakdown and event log against the footage.
4. Compare independent manual totals in **Count check**. Download the Excel report, CSV event log and silent annotated MP4 before leaving the session. Only the latest processed video is available.

## Example results

Two runs used the same 21.54-second street clip, a horizontal line at 75% of frame height and a 35% detection threshold.

| Run | Model input | Frame width cap | IN | OUT | People | Vehicles | Crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Local GPU · Detail settings | 640 px | 1,280 px | 30 | 14 | 18 | 26 | 44 |
| Cloud CPU · Fast settings | 416 px | 854 px | 12 | 4 | 7 | 9 | 16 |

The local run recorded 20 car, 18 pedestrian, 3 bus, 2 truck and 1 motorcycle crossings. Seven occurred between seconds 3 and 4.

**How to interpret the difference.** Both the processing settings and hardware changed. These runs cannot isolate the cause of the difference or establish which count was closer to reality. To compare profiles, keep the device and footage fixed, change only the profile, and review the event timestamps against independently labeled crossings. Matching totals can hide missed or duplicate events.

## Counting logic

YOLO11n detects people, bicycles, cars, motorcycles, buses and trucks. ByteTrack links detections across frames. The counter records an event when a track's bounding-box center moves from one side of the line to the other, beyond an 8-pixel margin on each side.

| Line | IN | OUT |
| --- | --- | --- |
| Horizontal | Down | Up |
| Vertical | Right | Left |

A return trip counts again. Track IDs can change during occlusion. Camera motion, small objects and crowded scenes can also affect results. The confidence score describes a detection at crossing time. It does not measure counting accuracy.

## Run locally

From the repository root, use Python 3.12 and Windows PowerShell.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard21.py --server.address localhost -- --local
```

For an existing environment with CUDA support, run just the last command. See the [PyTorch installer](https://pytorch.org/get-started/locally/) for GPU packages. The first analysis requires internet access to download any missing YOLO11n weights.

## Deployment and storage

| Setting | Windows with `--local` | Streamlit Community Cloud |
| --- | --- | --- |
| Clip limits | 150 MB, 180 seconds | 30 MB, 30 seconds |
| Default profile | Detail | Fast |
| Available profiles | Fast and Detail | Fast and Detail |
| History | Local SQLite | Temporary session database |

For cloud deployment, use `dashboard21.py` with Python 3.12 and no `--local` flag. Keep `requirements.txt` and `packages.txt` in the repository root. Detail can take longer on CPU.

The original clip is excluded from Git. To enable a sample locally, place an authorized clip at `assets/demo_video.mp4`. Keep private footage, databases and credentials out of the repository.

## Implementation and tests

| Component | Responsibility |
| --- | --- |
| [dashboard21.py](dashboard21.py) | Streamlit controls, Altair charts, history and count review |
| [video21.py](video21.py) | OpenCV frame processing and FFmpeg video encoding |
| [src](src) | Detection, tracking, crossing logic and SQLite storage |
| [report21.py](report21.py) | Formatted Excel workbooks and charts |

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_crossings_v21.py" -v
```

Five tests use simulated tracks to check the first observation, line jitter, return crossings, separate track IDs and vertical counting.

## License

Project source is available under the [GNU AGPL v3.0](LICENSE). See [Ultralytics licensing](https://www.ultralytics.com/license) for model and framework terms. Third-party media retains its own license.
