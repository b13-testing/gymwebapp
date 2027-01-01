import unittest,tempfile,os
from server import app as module
class API(unittest.TestCase):
 def test_lifecycle(self):
  with tempfile.TemporaryDirectory() as d:
   module.DB=os.path.join(d,'test.db'); c=module.app.test_client()
   self.assertEqual(c.get('/').status_code,200)
   self.assertEqual(c.get('/api/records/food').status_code,401)
   def register(email):
    r=c.post('/api/auth/register',json={'email':email,'password':'test-password-123'});self.assertEqual(r.status_code,200);return {'Authorization':'Bearer '+r.json['token']}
   a=register('a@example.com');b=register('b@example.com')
   self.assertEqual(c.post('/api/records/food',headers=a,json={'day':'2026-01-01','data':{'kcal':100}}).status_code,200)
   self.assertEqual(len(c.get('/api/records/food',headers=a).json),1)
   self.assertEqual(c.get('/api/records/food',headers=b).json,[])
   self.assertEqual(c.delete('/api/account',headers=a).status_code,200)
   self.assertEqual(c.get('/api/records/food',headers=a).status_code,401)
if __name__=='__main__':unittest.main()
