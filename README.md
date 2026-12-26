# Smart AI Traffic Analytics

# Smart AI Traffic Analytics

[![Open Web Application](https://img.shields.io/badge/Open_Web_Application-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://smart-ai-traffic-analytics-dmrgelyozubtikphbaw2pe.streamlit.app/)

Smart AI Traffic Analytics counts people and vehicles as they cross a user-defined line in recorded video. Each crossing has a timestamp, direction, object class and tracking ID, so reviewers can trace a reported count back to the footage.

The application supports pedestrian flow studies, parking entrance reviews and traffic surveys using fixed-camera recordings.

## Analyze a recording

1. Upload an MP4, MOV or AVI file that you have permission to process. H.264 MP4 is recommended for browser playback.
2. Choose a processing profile. **Fast** uses a 416 px model input and caps frame width at 854 px. **Detail** uses a 640 px input and caps frame width at 1,280 px.
3. Select a horizontal or vertical line, adjust its position and set the minimum detection confidence. Place the line where objects are visible on both sides.
4. Select **Analyze video**. Compare the original and annotated footage, then use the event log to inspect crossings by object class and timestamp.
5. Enter independent counts in **Count check** to review errors by direction. Export the workbook before switching analyses to retain the manual comparison.

## Reports and downloads

| Output | Contents |
| --- | --- |
| Excel workbook | Counts by class and direction, analysis settings, event records and manual comparisons |
| CSV event log | One row per crossing with a video timestamp, track ID, class, direction and detection confidence |
| Annotated MP4 | Silent video with tracked objects, the counting line and a running total |

Download the annotated video before starting another analysis. Only the most recent video is available in the current session.

## How counting works

YOLO11n detects people, bicycles, cars, motorcycles, buses and trucks. ByteTrack associates detections across frames. The counter follows the center of each tracked bounding box and records a crossing when the center moves from beyond an 8-pixel margin on one side of the line to beyond the margin on the other side. The margin reduces repeated counts caused by small position changes near the line.

| Line orientation | IN | OUT |
| --- | --- | --- |
| Horizontal | Top to bottom | Bottom to top |
| Vertical | Left to right | Right to left |

**Counts represent crossing events.** A vehicle that enters and later exits contributes one event in each direction. The direction labels follow the image coordinates, so check the camera orientation before interpreting them as physical entries and exits.

Camera movement, occlusion and tracking ID changes can lead to missed or duplicate events. Detection confidence describes the model’s prediction at the crossing frame. To assess counting accuracy, compare event timestamps and directions with an independent review of the footage.

## Run locally on Windows

Install Python 3.12 and Git, then run these commands in PowerShell.

```powershell
git clone https://github.com/shon2515/smart-ai-traffic-analytics.git
cd smart-ai-traffic-analytics
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard21.py --server.address localhost -- --local
```

If the repository and environment are already set up, run the last command from the project root. The first analysis may download the pretrained YOLO11n weights. For GPU acceleration, install a CUDA-compatible build of PyTorch and torchvision.

## Processing and storage

| Setting | Windows local mode | Session mode |
| --- | --- | --- |
| File size limit | 150 MB | 30 MB |
| Duration limit | 180 seconds | 30 seconds |
| Default profile | Detail | Fast |
| Analysis history | SQLite in `data/traffic.db` | Temporary SQLite database for the current session |

Both modes support both processing profiles. Omit the final `-- --local` arguments to use session mode. Export results before leaving a temporary session. Keep private recordings, database files and credentials out of version control.

## Code structure

| Module | Responsibility |
| --- | --- |
| [dashboard21.py](dashboard21.py) | Streamlit interface, analysis history and manual review |
| [video21.py](video21.py) | OpenCV frame processing and FFmpeg video encoding |
| [src/detector.py](src/detector.py) | YOLO11n model loading and object detection |
| [src/tracker.py](src/tracker.py) | ByteTrack integration and track coordinates |
| [src/counter.py](src/counter.py) | Directional crossing logic |
| [src/database.py](src/database.py) | SQLite storage and summary queries |
| [report21.py](report21.py) | Excel workbook generation |

## Tests

Run the crossing tests from the project root.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_crossings_v21.py" -v
```

The tests cover first observations, movement within the line margin, return trips, independent track IDs and vertical crossings. They use simulated tracks to check the counting logic. Evaluating detection and tracking quality requires labeled footage.

## License

The project uses the [GNU Affero General Public License v3.0](LICENSE). See [Ultralytics licensing](https://www.ultralytics.com/license) for terms covering the framework and model.
