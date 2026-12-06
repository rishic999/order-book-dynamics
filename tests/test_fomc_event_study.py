"""Boundary and pagination tests for the FOMC historical-data downloader."""
from datetime import date, time
from io import BytesIO
from pathlib import Path
import json
import os
import sys
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

STUDY=Path(__file__).resolve().parents[1]/'workspace'/'research'/'fomc_event_study'
sys.path.insert(0,str(STUDY))
import download_alpaca as download


class DownloaderTests(TestCase):
    def test_event_dates_and_daylight_saving_bounds(self):
        self.assertEqual(len(download.MEETINGS),24)
        self.assertEqual(len(set(download.MEETINGS)),24)
        self.assertIn('2024-11-07',download.MEETINGS)
        winter,_=download.bounds(date(2024,1,31),time(13,20),time(15,0,1))
        summer,_=download.bounds(date(2024,6,12),time(13,20),time(15,0,1))
        self.assertEqual(winter.utcoffset().total_seconds(),-5*3600)
        self.assertEqual(summer.utcoffset().total_seconds(),-4*3600)

    def test_pagination_keeps_all_bars_and_requests_sip(self):
        calls=[]
        def response(request,timeout):
            calls.append(parse_qs(urlparse(request.full_url).query))
            number=len(calls)
            body={'bars':{'GLD':[{'t':f'2024-01-31T19:0{number}:00Z','o':1,'h':2,'l':1,'c':2,'v':3}]},
                  'next_page_token':'next' if number==1 else None}
            return BytesIO(json.dumps(body).encode())
        start,end=download.bounds(date(2024,1,31),time(13,20),time(15,0,1))
        with patch.dict(os.environ,{'APCA_API_KEY_ID':'dummy','APCA_API_SECRET_KEY':'dummy'}), patch.object(download,'urlopen',response):
            bars=download.api_bars(['GLD'],start,end,'5Min')
        self.assertEqual(len(bars),2)
        self.assertEqual(calls[0]['feed'],['sip'])
        self.assertEqual(calls[0]['adjustment'],['raw'])
        self.assertEqual(calls[1]['page_token'],['next'])
