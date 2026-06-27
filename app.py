from flask import Flask, request
import requests as yt

CORS_ALLOWED_HEADERS = 'Origin, X-Requested-With, Content-Type, Accept, Authorization, x-goog-visitor-id, x-goog-api-key, x-origin, x-youtube-client-version, x-youtube-client-name, x-goog-api-format-version, x-user-agent, Accept-Language, Range, Referer';

app = Flask(__name__)

# Based off of Innertube proxy implemenation found here: https://github.com/LuanRT/YouTube.js/blob/main/examples/browser/proxy/deno.ts
@app.route('/youtube/<path:innertube_url>', methods=['GET', 'POST', 'OPTIONS'])
def youtube_proxy(innertube_url):
    if request.method == 'OPTIONS':
        # CORS pre-flight
        cors_pre_flight_headers = {
            'Access-Control-Allow-Origin': '*', # TODO: limit this to haystack FE only
            'Access-Control-Allow-Methods': '*',
            'Access-Control-Allow-Headers': CORS_ALLOWED_HEADERS,
            'Access-Control-Max-Age': 86400,
            'Access-Control-Allow-Credentials': 'true'
        }
        return '', 200, cors_pre_flight_headers

    # Make request to provided innertube_url using body and headers from original request
    original_headers = request.headers
    url = f'https://www.youtube.com/{innertube_url}'
    if request.method == 'GET':
        resp = yt.get(url + '?' + request.query_string.decode(), headers=request.headers)
    else:
        resp = yt.post(url, data=request.get_json(), headers=request.headers)

    # Add CORS headers to response
    response_headers = resp.headers
    response_headers['Access-Control-Allow-Origin'] = '*' # TODO: limit this to haystack FE only
    response_headers['Access-Control-Allow-Methods'] = '*'
    response_headers['Access-Control-Allow-Headers'] = '*'
    response_headers['Access-Control-Allow-Credentials'] = 'true'

    return resp.text, resp.status_code, response_headers
