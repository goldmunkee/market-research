import json, urllib.request, urllib.parse, datetime, pathlib
root=pathlib.Path(__file__).parent
p=root/'data/history.json'
def get(url):
    req=urllib.request.Request(url,headers={'User-Agent':'PublicMarketMonitor/1.0'})
    with urllib.request.urlopen(req,timeout=60) as r: return json.load(r)
q=urllib.parse.urlencode({'sheets':'Item','query':'Name~"Courtly Lover"','fields':'Name','limit':100})
items=get('https://v2.xivapi.com/api/search?'+q)['results']
names={str(i['row_id']):i['fields']['Name'] for i in items}
if not names: raise RuntimeError('No items discovered')
h=json.loads(p.read_text()) if p.exists() else {'events':[],'latest':{},'lastRun':None}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
for start in range(0,len(names),20):
    ids=list(names)[start:start+20]
    d=get('https://universalis.app/api/v2/Sargatanas/'+','.join(ids))
    for iid, item in d.get('items',{ids[0]:d} if len(ids)==1 else {}).items():
        for l in item.get('listings',[]):
            name=l.get('retainerName','')
            if not name.lower().startswith('luvi-'): continue
            key=str(iid)+':'+str(l.get('listingID') or (name+':'+str(l.get('hq'))+':'+str(l.get('quantity'))))
            row={'item':names.get(str(iid),str(iid)),'retainer':name,'price':l['pricePerUnit'],'review':l.get('lastReviewTime'),'observed':now}
            old=h['latest'].get(key)
            if old and old['price']!=row['price'] and (row['review'] or 0)>=(old['review'] or 0):
                h['events'].append(dict(row,old=old['price'],previousObserved=old['observed'],previousReview=old.get('review')))
            if not old or (row['review'] or 0)>=(old['review'] or 0): h['latest'][key]=row
h['lastRun']=now
p.write_text(json.dumps(h,indent=2))
