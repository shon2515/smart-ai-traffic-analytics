from pathlib import Path
from time import perf_counter
from math import isfinite

def process(path, name, position, confidence, cloud, progress, axis='horizontal', profile=None):
    if profile is None:
        profile = 416 if cloud else 640
    width_limit = {416:854,640:1280}[profile]
    import cv2
    import imageio_ffmpeg as ff
    from src.tracker import ObjectTracker
    from src.counter import ObjectCounter

    cap = cv2.VideoCapture(str(path))
    output = Path(path).with_name('crossings.mp4')
    writer = None
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        if not cap.isOpened() or not isfinite(fps) or not 0 < fps <= 120:
            raise ValueError('Cannot read video or FPS. Try a standard MP4.')
        limit = 30 if cloud else 180
        if n > fps * limit + 1:
            raise ValueError(f'Use a clip up to {limit} seconds.')
        tracker = ObjectTracker()
        start = perf_counter()
        i = 0
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if i >= fps * limit + 1:
                raise ValueError('Clip exceeds the time limit.')
            if i == 0:
                h, w = frame.shape[:2]
                scale = min(1, width_limit / w, 1080 / h)
                W, H = int(w*scale)//2*2, int(h*scale)//2*2
                line = int((H if axis=='horizontal' else W)*position)
                counter = ObjectCounter(line_position=line, orientation=axis, margin=8)
                writer = ff.write_frames(str(output), (W,H), fps=fps, codec='libx264',
                    pix_fmt_in='bgr24', macro_block_size=1, output_params=['-movflags','+faststart'])
                writer.send(None)
            view = cv2.resize(frame,(W,H))
            result = tracker.track(view, confidence=confidence, image_size=profile)
            objects = tracker.extract_objects(result)
            counter.update(objects,i/fps)
            for obj in objects:
                x,y,r,b = obj['bbox']
                color = (238,175,65) if obj['class_name']=='Person' else (155,229,52)
                cv2.rectangle(view,(x,y),(r,b),color,2)
                cv2.circle(view,obj['center'],4,(0,0,255),-1)
                cv2.putText(view,f"{obj['class_name']} #{obj['track_id']}",(x,max(14,y-4)),0,.45,color,1,16)
            edges = ((0,line),(W-1,line)) if axis=='horizontal' else ((line,0),(line,H-1))
            cv2.line(view,*edges,(0,229,255),2)
            cv2.rectangle(view,(0,0),(220,38),(37,29,13),-1)
            cv2.putText(view,f'Crossings  {counter.get_total()}',(12,26),0,.7,(255,255,255),2,16)
            writer.send(view.tobytes())
            i += 1
            if i%10 == 0:
                progress(min(.99,i/max(n,i)),text=f'Frame {i} · {counter.get_total()} crossings')
        if not i or (n>0 and i<n-1):
            raise ValueError('Video empty or incomplete. Check the source file.')
    finally:
        cap.release()
        if writer is not None:
            writer.close()
    rate = i/max(.001,perf_counter()-start)
    if not output.exists() or output.stat().st_size < 100:
        raise RuntimeError('MP4 export failed.')
    meta = dict(video_name=name,duration=round(i/fps,2),video_fps=fps,processing_fps=round(rate,2),
                total_frames=i,line_position=position,confidence=confidence)
    return meta,counter.get_events(),output.read_bytes()
