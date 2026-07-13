from flask import Flask, request
import requests as yt

CORS_ALLOWED_HEADERS = 'Origin, X-Requested-With, Content-Type, Accept, Authorization, x-goog-visitor-id, x-goog-api-key, x-origin, x-youtube-client-version, x-youtube-client-name, x-goog-api-format-version, x-user-agent, Accept-Language, Range, Referer, user-agent';
PASSTHROUGH_RESPONSE_HEADERS = ['Content-Length', 'Content-Type', 'Content-Disposition', 'Accept-Ranges', 'Content-Range']

app = Flask(__name__)

# Based off of Innertube proxy implemenation found here: https://github.com/LuanRT/YouTube.js/blob/main/examples/browser/proxy/deno.ts
@app.route('/youtube/<path:innertube_url>', methods=['POST', 'OPTIONS'])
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

    print(innertube_url)
    print(request.method)
    print(request.headers)
    print(request.get_data(as_text=True))
    print(request.get_json())

    wrapped_request = request.get_json()
    method = wrapped_request.get('method', 'GET')
    original_headers = request.headers
    headers = wrapped_request.get('headers', {})
    body = wrapped_request.get('body')

    # Make request to provided innertube_url using body and headers from original request
    url = f'https://www.youtube.com/{innertube_url}'

    print('Making request...')
    print(url)
    print(method)
    print(headers)
    print(body)

    if method == 'GET':
        resp = yt.get(url + '?' + request.query_string.decode(), headers=headers)
    else:
        resp = yt.post(url, data=body, headers=headers)

    print('\nRequest data...')
    print(resp.status_code)
    print(resp.headers)
    print(resp.text)

    # Add CORS headers to response
    # Only a subset of headers from the response are passed through. The browser gets confused otherwise
    response_headers = {k: v for k, v in resp.headers.items() if k in PASSTHROUGH_RESPONSE_HEADERS}
    response_headers['Access-Control-Allow-Origin'] = '*' # TODO: limit this to haystack FE only
    response_headers['Access-Control-Allow-Methods'] = '*'
    response_headers['Access-Control-Allow-Headers'] = '*'
    response_headers['Access-Control-Allow-Credentials'] = 'true'

    print(response_headers)

    return resp.text, response_headers#resp.status_code#, response_headers
