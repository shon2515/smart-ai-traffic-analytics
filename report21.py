import pandas as pd
from io import BytesIO

def workbook(tables):
    out=BytesIO()
    with pd.ExcelWriter(out,engine='xlsxwriter',engine_kwargs={'options':{'strings_to_formulas':False,'strings_to_urls':False}}) as writer:
        book=writer.book
        banner=book.add_format(dict(bg_color='#102644',font_color='white',font_size=16,bold=True,valign='vcenter',indent=1))
        for title,table in tables:
            data=table.rename(columns={'avg_confidence':'Mean score (%)','timestamp':'Time (s)','confidence':'Confidence (0–1)'})
            data.to_excel(writer,sheet_name=title,index=False,header=False,startrow=4)
            ws=writer.sheets[title]
            ws.hide_gridlines(2)
            ws.set_tab_color('#16837B')
            ws.freeze_panes(4,1)
            ws.set_row(0,36)
            ws.merge_range(0,0,0,max(4,len(data.columns)-1),'TRAFFIC   /   '+title.upper(),banner)
            note={'Summary':'Crossing events by class. Mean score measures detection confidence.',
                  'Count check':'Only reviewed directions are listed. Percentage error is undefined for zero manual counts.',
                  'Events':'Video timestamps in seconds. A track can cross more than once.'}
            ws.write(1,0,note.get(title,'Times are UTC. Line position and threshold are fractions.'))
            headings=[{'header':str(h).replace('_',' ').capitalize()} for h in data.columns]
            for j,h in enumerate(data.columns):
                ws.set_column(j,j,min(48,max(20,len(h)+6,0 if data.empty else data[h].astype(str).str.len().max()+3)))
            if len(data):
                ws.add_table(3,0,len(data)+3,len(headings)-1,{'columns':headings,'style':'Table Style Medium 2'})
            else:
                ws.write_row(3,0,[h['header'] for h in headings])
                ws.write(4,0,'No records')
            if title=='Summary' and len(data):
                ws.write_row(4+len(data),0,['Total']+[int(data[k].sum()) for k in ['total_in','total_out','total_crossings']])
                chart=book.add_chart({'type':'column'})
                for j,color in [(1,'#16837B'),(2,'#4263B7')]:
                    chart.add_series({'name':['Summary',3,j],'categories':['Summary',4,0,len(data)+3,0],
                                      'values':['Summary',4,j,len(data)+3,j],'fill':{'color':color}})
                chart.set_title({'name':'Crossings by direction'})
                chart.set_legend({'position':'bottom'})
                ws.insert_chart(len(data)+7,0,chart)
    return out.getvalue()
