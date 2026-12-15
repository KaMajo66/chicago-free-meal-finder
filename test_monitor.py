import unittest
from unittest.mock import patch
import monitor as m

def sample(url, hours='2 PM'):
    if url==m.county:
        rows=[('Example','555 W Example St'),('Duplicate','555 West Example Street'),
              ('Renamed','1458 S Canal Street'),('UBC','1011 West Wilson Avenue'),
              ('Some Pantry','888 S Example St')]
        return m.Page('<table>'+''.join('<tr><td>'+'</td><td>'.join(
            [n,a,'Chicago','IL','60640','','','Monday',hours])+'</td></tr>' for n,a in rows)+'</table>')
    return m.Page('<p>Community Meal</p><p>1011 W. Wilson Avenue, Chicago 60660</p><p>Meal Hours '+hours+'</p>')

class Tests(unittest.TestCase):
    def test_data(self):
        self.assertEqual(len({x['id'] for x in m.meals}),21)
        self.assertEqual(len(m.excluded),11)
        self.assertFalse({m.street(x['address']) for x in m.excluded} &
                         {m.street(x['address']) for x in m.meals})
        self.assertEqual([x['id'] for x in m.meals if 'Taste4Grace' in x['name']],['ubc'])
    def test_discovery(self):
        self.assertEqual(len(m.discover({u:sample(u) for u in (m.county,m.cassidy)})),1)
    def test_changes(self):
        with patch.object(m.Path,'exists',return_value=False):
            baseline=m.run(True,sample)
        self.assertEqual(len({i for v in baseline['sources'].values() for i in v['programs']}),21)
        with patch.object(m.Path,'exists',return_value=True),patch.object(m,'read',return_value=baseline):
            changed=m.run(False,lambda url:sample(url,'3 PM'))
            self.assertTrue(changed['sources'][m.county]['changed'])
            last=changed['sources'][m.county]['hash']
            def offline(url): raise TimeoutError('offline')
            failure=m.run(True,offline)
            self.assertEqual(failure['sources'][m.county]['hash'],last)
            self.assertEqual(len(failure['leads']),1)
            self.assertEqual(failure['sources'][m.county]['error'],'offline')
