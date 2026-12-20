"""Read-only platform adapters. Tokens stay in environment variables, never in the browser."""
import os, json
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError

PLATFORMS={
    'youtube': ('YOUTUBE_ACCESS_TOKEN','https://www.googleapis.com/youtube/v3/channels',{'part':'snippet,statistics','mine':'true'}),
    'instagram': ('INSTAGRAM_ACCESS_TOKEN','https://graph.instagram.com/me',{'fields':'user_id,username,account_type,followers_count,media_count'}),
}

def connection_status(platform, opener=urlopen):
    if platform not in PLATFORMS: raise ValueError('Unsupported platform')
    key,url,params=PLATFORMS[platform]; token=os.environ.get(key)
    if not token: return {'platform':platform,'status':'not_configured','message':f'Set {key} in your local environment with an authorized access token.'}
    req=Request(url+'?'+urlencode(params),headers={'Authorization':'Bearer '+token,'Accept':'application/json','User-Agent':'ChintuSocialStudio/0.2'})
    try:
        with opener(req,timeout=12) as res: data=json.load(res)
    except HTTPError as exc: return {'platform':platform,'status':'error','message':f'Platform API returned HTTP {exc.code}; check token and scopes.'}
    except (URLError,TimeoutError,ValueError): return {'platform':platform,'status':'error','message':'API connection failed; check connectivity and token configuration.'}
    if platform=='youtube':
        items=data.get('items',[])
        if not items: return {'platform':platform,'status':'no_channel','message':'No matching authorized channel.'}
        item=items[0]; stats=item.get('statistics',{}); return {'platform':platform,'status':'connected','account':item.get('snippet',{}).get('title'),'account_id':item.get('id'),'followers':stats.get('subscriberCount'),'views':stats.get('viewCount'),'posts':stats.get('videoCount')}
    if data.get('error') or not data.get('username'): return {'platform':platform,'status':'error','message':'Unexpected API response; verify Instagram professional account and token.'}
    return {'platform':platform,'status':'connected','account':data.get('username'),'account_id':data.get('user_id',data.get('id')),'followers':data.get('followers_count'),'posts':data.get('media_count')}
