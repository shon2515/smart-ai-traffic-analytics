# Smart AI Traffic Analytics

**Count people and vehicles crossing a virtual line in a recorded video.** Review the tracked video next to the original, inspect each crossing by timestamp, and export a report for a client or analyst.

Built with Python, Ultralytics YOLO11n, ByteTrack, OpenCV, SQLite and Streamlit.

## Example run

A 21.54-second street clip contained 517 frames at 24 FPS. With a horizontal line at 75% of the frame height and a detection threshold of 0.35, the application recorded **44 crossings**.

| Class | IN | OUT | Total |
| --- | ---: | ---: | ---: |
| Car | 14 | 6 | 20 |
| Person | 13 | 5 | 18 |
| Bus | 1 | 2 | 3 |
| Truck | 1 | 1 | 2 |
| Motorcycle | 1 | 0 | 1 |
| **Total** | **30** | **14** | **44** |

The busiest one-second interval began at 3 seconds with 7 crossings. These figures describe one model run. Independently verified ground truth is unavailable for this clip.

## Try it

1. Upload an authorized MP4, MOV or AVI. H.264 MP4 is recommended for browser playback. The repository excludes the original demo video.
2. Choose a horizontal or vertical line and set its position. Place it across the path of moving objects.
3. Select **Analyze video**. Review the time chart, class breakdown and event log.
4. Use **Count check** to compare independent manual totals in each direction. Leave unchecked fields blank.
5. Export the Excel workbook, CSV or annotated silent MP4. Download the video before starting the next run.

## How the counter works

YOLO detects people, bicycles, cars, motorcycles, buses and trucks. ByteTrack associates detections across frames. For each track, the counter remembers the last side on which the center of the bounding box was observed outside an 8-pixel margin.

| Line | IN | OUT |
| --- | --- | --- |
| Horizontal | Down | Up |
| Vertical | Right | Left |

A transition to the opposite side creates one event. The same track can cross multiple times. Occlusion, ID changes, camera movement and missed detections can affect totals. A detection confidence score measures the model's confidence at a crossing. To assess counting quality, review events against manual observations.

## Windows setup

Use Python 3.12. Run these commands in PowerShell from the repository root.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard21.py --server.address localhost -- --local
```

An existing CUDA environment can use the last command directly. For GPU acceleration, install a compatible PyTorch and torchvision pair using the [PyTorch installer](https://pytorch.org/get-started/locally/). The first inference may download the pretrained weights. Internet access is required if the weights are missing.

## Deployment profiles

| Setting | Windows with `--local` | Session mode |
| --- | --- | --- |
| Input limits | 150 MB, 180 seconds | 30 MB, 30 seconds |
| Inference size | 640 | 416 |
| History | Local SQLite | Temporary session database |

For Streamlit Community Cloud, choose `dashboard21.py` as the entry point and Python 3.12. Keep `requirements.txt` and `packages.txt` at the repository root. Run without `--local`. Try a short clip first. Resource limits and CPU speed affect processing time.

To enable a local sample, place an authorized video at `assets/demo_video.mp4`. Keep footage, local databases, credentials and model weights out of Git. Use only footage you are authorized to process and upload.

## Tests

```powershell
python -m unittest discover -s tests -p "test_crossings_v21.py" -v
```

The tests exercise the counting logic using simulated tracks. Video inference and real-world accuracy require separate evaluation.

## License

Project source is distributed under the [GNU AGPL v3.0](LICENSE). See [Ultralytics licensing](https://www.ultralytics.com/license) for the model and framework. Third-party media remains subject to its own terms.
