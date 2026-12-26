import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import altair as alt
import sqlite3
from contextlib import closing
from html import escape
from report21 import workbook
import pandas as pd
import streamlit as st
from src.database import TrafficDatabase
from video21 import process

st.set_page_config(page_title="Traffic | Crossing analytics",page_icon="🚦",layout="wide")
local = sys.platform == 'win32' and '--local' in sys.argv
s = st.session_state
if local:
    db = TrafficDatabase('data/traffic.db')
else:
    if 'folder' not in s:
        s.folder = TemporaryDirectory()
    db = TrafficDatabase(str(Path(s.folder.name)/'traffic.db'))

st.markdown("""<style>
.block-container {padding-top:3.8rem;max-width:1500px}
.hero {background:#102644;color:white;border-radius:16px;padding:24px;margin-bottom:20px;overflow-wrap:anywhere}
.hero small {color:#80e2d3;font-weight:bold;letter-spacing:2px}
.hero strong {display:block;font-size:1.7rem;margin:7px 0}
.tile {padding:16px;border-radius:12px;border:1px solid #d4dfea;background:#f5f9fe;color:#304963;font-size:14px}
.tile b {display:block;font-size:32px;color:#102644}
div.stButton>button[kind="primary"]{background:#09776f;border:0;width:100%}
</style>""",unsafe_allow_html=True)

def settings(k=None,axis=None):
    with closing(db.connect()) as con, con:
        con.execute("CREATE TABLE IF NOT EXISTS line_v21 (id INTEGER PRIMARY KEY, axis TEXT)")
        if k is not None:
            con.execute("INSERT OR REPLACE INTO line_v21 VALUES (?,?)",(int(k),axis))
        return dict(con.execute("SELECT id,axis FROM line_v21"))

def profiles(key=None, size=None):
    with closing(db.connect()) as con, con:
        con.execute('CREATE TABLE IF NOT EXISTS profile_v22 (id INTEGER PRIMARY KEY, size INTEGER)')
        if key is not None:
            con.execute('INSERT OR REPLACE INTO profile_v22 VALUES (?,?)',(int(key),int(size)))
        return {i:str(n)+' px' for i,n in con.execute('SELECT id,size FROM profile_v22')}

landing=st.empty()
with st.sidebar:
    st.title('Traffic Analytics')
    st.caption('V2.2  /  '+('LOCAL • SQLite' if local else 'SESSION ONLY • Download before leaving'))
    if local:
        import torch
        st.caption(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')
    else:
        st.caption('Cloud session · CPU')
    st.link_button('View source on GitHub','https://github.com/shon2515/smart-ai-traffic-analytics')
    st.subheader('New analysis')
    demo = Path('assets/demo_video.mp4')
    use_demo = demo.exists() and st.checkbox('Use demo video',value=True)
    limit = 150 if local else 30
    file = None if use_demo else st.file_uploader('Video',['mp4','avi','mov'],max_upload_size=limit)
    profile=st.radio('Processing profile',[416,640],index=1 if local else 0,
                     format_func=lambda n:'Fast · 416 px' if n==416 else 'Detail · 640 px')
    st.caption('Fast uses up to 854 px frame width. Detail uses up to 1280 px and can take longer.')
    st.caption(f'Up to {limit} MB · {180 if local else 30} seconds · authorized footage only')
    axis=st.radio('Line orientation',['Horizontal','Vertical'],horizontal=True).lower()
    pos = st.slider('Line position (%)',10,90,75 if axis=='horizontal' else 50,key=axis)/100
    st.caption('IN ↓    OUT ↑' if axis=='horizontal' else 'IN →    OUT ←')
    if use_demo or file is not None:
        if (demo.stat().st_size if use_demo else file.size)<=limit*1024**2:
            with st.expander('Source preview'):
                st.video(str(demo) if use_demo else file.getvalue())
    conf = st.slider('Minimum confidence (%)',10,90,35)/100
    if st.button('Analyze video',type='primary',disabled=not use_demo and file is None):
        try:
            size = demo.stat().st_size if use_demo else file.size
            if size > limit*1024**2:
                raise ValueError('File exceeds size limit.')
            name = demo.name if use_demo else Path(file.name).name
            bar = st.progress(0,text='Preparing tracker…')
            with TemporaryDirectory() as tmp:
                source = Path(tmp)/('input'+Path(name).suffix)
                source.write_bytes(demo.read_bytes() if use_demo else file.getbuffer())
                metadata,events,clip = process(source,name,pos,conf,not local,bar.progress,axis,profile)
                new_id = db.save_analysis(metadata,events)
                settings(new_id,axis)
                profiles(new_id,profile)
                s.video = (new_id,clip,source.read_bytes())
                s.pick = new_id
            bar.empty()
            st.success('Analysis saved')
        except Exception as error:
            st.error(str(error))
    st.divider()
    history = db.get_history()
    history['orientation']=history.id.map(settings()).fillna('horizontal')
    history['profile']=history.id.map(profiles()).fillna('Unrecorded')
    if history.empty:
        st.info('Analyze a clip to start.')
        with landing.container():
            st.markdown('<div class="hero"><small>TRAFFIC ANALYTICS   /   2.2</small><strong>Count people and vehicles</strong>Choose a video in the sidebar, set a line and select Analyze video.</div>',unsafe_allow_html=True)
            st.write('Each tracked center crossing the line creates an event. Compare the directions, review events and export a report.')
            st.subheader('Example report')
            st.caption('Recorded local model output · 21.54 s street clip · 640 px · horizontal line at 75% · confidence threshold 35%')
            for col,label,value,color in zip(st.columns(4),['Crossings','IN ↓','OUT ↑','Vehicles'],[44,30,14,26],['#17396a','#08958b','#de8333','#7561c9']):
                col.markdown(f'<div class="tile" style="border-top:4px solid {color}">{label}<b>{value}</b></div>',unsafe_allow_html=True)
            chart_col,guide=st.columns([3,2])
            with chart_col:
                sample=pd.DataFrame({'Class':['Car','Person','Bus','Truck','Motorcycle'],'IN':[14,13,1,1,1],'OUT':[6,5,2,1,0]})
                st.bar_chart(sample.set_index('Class'),color=['#0D9488','#4263B7'],height=255)
            with guide:
                st.markdown('#### How to use this report')
                st.write('1. Choose a fixed camera clip and position the line across the flow of traffic.')
                st.write('2. Review the tracked video and inspect the event log by class.')
                st.write('3. Compare counts with a manual review and download Excel, CSV or MP4.')
                st.caption('Supported classes · People, cars, buses, trucks, motorcycles and bicycles.')
            st.caption('Example only. Counts refer to crossings, including repeat crossings. Your results appear after analysis.')
            if use_demo and demo.stat().st_size <= limit*1024**2:
                st.video(str(demo))
        st.stop()
    rows = history.set_index('id')
    key = st.selectbox('Analysis history',list(rows.index),key='pick',
        format_func=lambda k:f"#{k}  ·  {rows.loc[k,'video_name']}")
row = rows.loc[key]
events = db.get_events(key)
summary = db.get_summary(key)
horizontal=row.orientation=='horizontal'
st.markdown(f"""<div class="hero"><small>TRAFFIC ANALYTICS &nbsp; / &nbsp; RUN {key:03}</small>
<strong>{escape(str(row.video_name))}</strong>{row.duration:.2f} s · {int(row.total_frames)} frames · {row.video_fps:g} source FPS · {row.processing_fps:g} processing FPS · {row.orientation.title()} line {row.line_position:.0%} · Threshold {row.confidence:.0%} · Profile {row.profile}</div>""",unsafe_allow_html=True)
people=int((events.object_type=='Person').sum())
for col,label,val,color in zip(st.columns(5),['Crossings','IN ↓' if horizontal else 'IN →','OUT ↑' if horizontal else 'OUT ←','People','Vehicles'],
    [len(events),row.total_in,row.total_out,people,len(events)-people],['#17396a','#08958b','#de8333','#7561c9','#477acf']):
    col.markdown(f'<div class="tile" style="border-top:4px solid {color}">{label}<b>{int(val)}</b></div>',unsafe_allow_html=True)
st.caption('Each crossing is counted separately. The arrows show movement on screen.')
a,b,c,d = st.tabs(['Overview','Event log','Count check','History'])
with a:
    if not events.empty:
        left,right = st.columns([3,2])
        with left:
            st.subheader('Crossings per second')
            timeline = pd.crosstab(events.timestamp.astype(int),events.direction).reindex(
                index=range(int(row.duration)+1),columns=['IN','OUT'],fill_value=0)
            timeline.index.name='Second'
            st.bar_chart(timeline,color=['#0D9488','#4263B7'],height=255)
            totals=timeline.sum(axis=1)
            st.caption(f'Peak interval starts at {totals.idxmax()} s · {totals.max()} crossings')
        with right:
            st.subheader('By object type')
            chart=alt.Chart(summary).mark_arc(innerRadius=62,cornerRadius=3).encode(
                theta='total_crossings:Q',color=alt.Color('object_type:N',title=None,scale=alt.Scale(range=['#264c82','#11998e','#eea04c','#8566cc','#51b3d3','#a4b54a'])),
                tooltip=['object_type','total_crossings','total_in','total_out']).properties(height=255)
            st.altair_chart(chart,width='stretch')
        st.dataframe(summary,hide_index=True)
        st.caption('avg_confidence is the mean detection score (%) at crossing time. Counting accuracy requires manual review.')
    else:
        st.info('No crossings. Check the line position and tracked centers.')
    if s.get('video',(None,))[0]==key:
        orig,marked=st.columns(2)
        orig.caption('Original · browser-compatible codecs only')
        orig.video(s.video[2])
        marked.caption('Tracked · silent MP4')
        marked.video(s.video[1])
        st.download_button('Download annotated MP4',s.video[1],f'crossings-{key}.mp4','video/mp4')
    else:
        st.caption('Annotated MP4 is available for the most recent video processed in this session.')
with b:
    labels = sorted(events.object_type.unique())
    chosen = st.multiselect('Object types',labels,default=labels,key=f'labels{key}')
    st.dataframe(events[events.object_type.isin(chosen)],hide_index=True)
with c:
    st.write('Watch the source and count each direction using the same line. Compare against all recorded crossings.')
    check = []
    for direction in ['IN','OUT']:
        manual = st.number_input(f'Manual {direction}',min_value=0,value=None,step=1,key=f'{direction}{key}')
        predicted = int((events.direction==direction).sum())
        if manual is not None:
            diff = abs(manual-predicted)
            check.append([direction,manual,predicted,diff,round(100*diff/manual,2) if manual else None])
    audit = pd.DataFrame(check,columns=['Direction','Manual','Model','Absolute error','Error (%)'])
    if audit.empty:
        st.info('Enter independent counts above. Zero is a valid count. Leave unreviewed directions blank.')
    else:
        st.dataframe(audit,hide_index=True)
    st.caption('Manual counts are temporary. Export the workbook before switching analyses.')
    st.caption('Percentage error is undefined when the manual count is zero. Matching totals can hide missed or duplicate events.')
with d:
    st.dataframe(history,hide_index=True)
    st.download_button('Download history',workbook([('History',history)]),'traffic-history.xlsx')
st.divider()
st.subheader('Export selected analysis')
output=workbook([('Summary',summary),('Analysis',history[history.id==key]),('Events',events),('Count check',audit)])
x,y=st.columns(2)
x.download_button('Excel workbook',output,f'analysis-{key}.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
y.download_button('All events CSV',events.to_csv(index=False).encode('utf-8-sig'),f'events-{key}.csv','text/csv')
