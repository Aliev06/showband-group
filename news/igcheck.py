"""IG_TOKEN haqqında məlumat (log-a): kimin Facebook-u, hansı tətbiq, hansı səhifə/Instagram. Tokeni çap etmir."""
import json, os, urllib.request, urllib.parse, urllib.error
T = os.environ.get('IG_TOKEN', '')
def g(path, fields=None):
    q = {'access_token': T}
    if fields: q['fields'] = fields
    try:
        with urllib.request.urlopen(f'https://graph.facebook.com/v21.0/{path}?' + urllib.parse.urlencode(q), timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e: return {'error': json.loads(e.read() or b'{}').get('error', {}).get('message')}
print('ME', g('me', 'id,name'))
print('APP', g('app', 'id,name'))
print('PERMS', [p['permission'] for p in g('me/permissions').get('data', []) if p.get('status') == 'granted'])
for p in g('me/accounts', 'name,instagram_business_account{username}').get('data', []):
    print('PAGE', p.get('name'), (p.get('instagram_business_account') or {}).get('username'))
print('IGUSER', g(os.environ.get('IG_USER_ID', 'x'), 'username'))
