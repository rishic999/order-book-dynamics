"""Download the study inputs to ignored local storage using an Alpaca account.

Requires APCA_API_KEY_ID and APCA_API_SECRET_KEY as environment variables.
This script does not print credentials. Historical SIP access is required.
"""
from datetime import datetime, date, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import csv
import json
import os
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
EASTERN = ZoneInfo('America/New_York')
MEETINGS = [
    '2023-02-01','2023-03-22','2023-05-03','2023-06-14',
    '2023-07-26','2023-09-20','2023-11-01','2023-12-13',
    '2024-01-31','2024-03-20','2024-05-01','2024-06-12',
    '2024-07-31','2024-09-18','2024-11-07','2024-12-18',
    '2025-01-29','2025-03-19','2025-05-07','2025-06-18',
    '2025-07-30','2025-09-17','2025-10-29','2025-12-10',
]
BAR_FIELDS = ['symbol','timestamp_utc','open','high','low','close','volume','trade_count','vwap']


def api_bars(symbols, start, end, timeframe):
    params={'symbols':','.join(symbols),'start':start.isoformat(),'end':end.isoformat(),
            'timeframe':timeframe,'feed':'sip','adjustment':'raw','limit':10000,'sort':'asc'}
    headers={'APCA-API-KEY-ID':os.environ['APCA_API_KEY_ID'],
             'APCA-API-SECRET-KEY':os.environ['APCA_API_SECRET_KEY'],
             'Accept':'application/json','User-Agent':'fomc-event-study'}
    output=[]
    while True:
        request=Request('https://data.alpaca.markets/v2/stocks/bars?'+urlencode(params),headers=headers)
        with urlopen(request,timeout=60) as response: payload=json.load(response)
        for symbol,bars in (payload.get('bars') or {}).items():
            for b in bars:
                output.append({'symbol':symbol,'timestamp_utc':b['t'],'open':b['o'],
                    'high':b['h'],'low':b['l'],'close':b['c'],'volume':b['v'],
                    'trade_count':b.get('n'),'vwap':b.get('vw')})
        token=payload.get('next_page_token')
        if not token: break
        params['page_token']=token
    return output


def bounds(day, first, last):
    return (datetime.combine(day,first,tzinfo=EASTERN),datetime.combine(day,last,tzinfo=EASTERN))


def write_rows(path,rows,fields):
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader(); writer.writerows(rows)
    print(f'Saved {len(rows):,} rows to {path.name}')


def main():
    if not all(os.environ.get(k) for k in ('APCA_API_KEY_ID','APCA_API_SECRET_KEY')):
        raise SystemExit('Set APCA_API_KEY_ID and APCA_API_SECRET_KEY in the environment before downloading.')
    DATA.mkdir(parents=True,exist_ok=True)
    common=[]; iau=[]
    for meeting in MEETINGS:
        event=date.fromisoformat(meeting)
        for typ,day in [('FOMC',event),('PriorWeek',event-timedelta(days=7))]:
            symbols=['SPY','GLD'] + (['IAU'] if event.year>=2024 else [])
            start,end=bounds(day,time(13,20),time(15,0,1))
            for b in api_bars(symbols,start,end,'5Min'):
                row={'meeting_date':meeting,'session_date':day.isoformat(),'session_type':typ,**b}
                (iau if b['symbol']=='IAU' else common).append(row)
        print(f'Downloaded {meeting} and its comparison day')
    fields=['meeting_date','session_date','session_type',*BAR_FIELDS]
    write_rows(DATA/'spy_gld_sip_5min.csv',common,fields)
    write_rows(DATA/'iau_sip_5min_2024_2025.csv',iau,fields)
    for symbols,first,last,name in [
        (['SPY','GLD'],date(2018,1,1),date(2025,12,31),'spy_gld_sip_daily_2018_2025.csv'),
        (['IAU'],date(2022,1,1),date(2025,12,31),'iau_sip_daily_2022_2025.csv'),
        (['GLD','IAU'],date(2026,1,1),date(2026,2,28),'gld_iau_sip_daily_2026_01_02.csv')]:
        start,_=bounds(first,time(0),time(0)); _,end=bounds(last,time(0),time(23,59,59))
        write_rows(DATA/name,api_bars(symbols,start,end,'1Day'),BAR_FIELDS)


if __name__=='__main__': main()
