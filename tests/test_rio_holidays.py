import unittest,runpy,sys
sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[1]/"scripts"))
from datetime import date
from pathlib import Path
m=runpy.run_path(str(Path(__file__).resolve().parents[1]/'scripts/sync-rio-holidays.py'))
class Holidays(unittest.TestCase):
 def test_year_rollover(self):
  d=m['build'](date(2026,12,25));self.assertEqual(d['prepared_for'],['2026-12','2027-01']);self.assertEqual([h['date'] for h in d['holidays']],['2026-12-24','2026-12-25','2026-12-31','2027-01-01','2027-01-20'])
 def test_optional_hours_and_no_guesses(self):
  d=m['build'](date(2026,12,7));optional=[h for h in d['holidays'] if h.get('kind')=='optional'];self.assertEqual([h['hours'] for h in optional],['after13','after13']);self.assertNotIn('2027',d['optional_verified_years'])
 def test_municipal_dates(self):
  entries={h['date']:h for h in m['holidays'](2027)}
  for day in ['2027-01-20','2027-03-26','2027-05-27']:self.assertEqual(entries[day]['scope'],'municipal')
 def test_carnival(self):
  self.assertIn('2027-02-09',[h['date'] for h in m['holidays'](2027)])
 def test_state_and_national_deduplication(self):
  h=m['holidays'](2026);self.assertEqual(len(h),len({e['date'] for e in h}));self.assertIn('2026-04-23',[e['date'] for e in h]);self.assertIn('2026-11-20',[e['date'] for e in h])
if __name__=='__main__':unittest.main()
