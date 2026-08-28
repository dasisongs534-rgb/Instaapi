from flask import Flask, request, Response
import requests
import json

app = Flask(__name__)

@app.route('/api/instagram', methods=['GET'])
def get_instagram_info():
    username = request.args.get('username')
    
    if not username:
        error_msg = {"error": "Please provide a username in the URL (e.g., /api/instagram?username=therock)"}
        return Response(
            json.dumps(error_msg, ensure_ascii=False, indent=4),
            status=400,
            content_type='application/json; charset=utf-8'
        )

    url = "https://europe-west3-storyviewer-7a64d.cloudfunctions.net/getInstagramData"
    
    payload = {
        "data": {
            "endpoint": "/v1/info",
            "params": {
                "include_about": True,
                "username_or_id_or_url": username
            }
        }
    }
    
    headers = {
        'User-Agent': "okhttp/4.10.0",
        'content-type': "application/json; charset=utf-8"
    }
    
    try:
        response = requests.post(url, json=payload, headers=headers)
        
        # Check API status
        if response.status_code != 200:
            err = {"error": "API Error", "details": response.text}
            return Response(json.dumps(err, ensure_ascii=False, indent=4), status=response.status_code, content_type='application/json; charset=utf-8')
            
        try:
            data = response.json()
        except json.JSONDecodeError:
            err = {"error": "Invalid Data from Source", "details": "Response is not JSON"}
            return Response(json.dumps(err, ensure_ascii=False, indent=4), status=500, content_type='application/json; charset=utf-8')
            
        about = data.get('result', {}).get('data', {}).get('about', {})
        main = data.get('result', {}).get('data', {})
        
        user_data = {**about, **main}
        
        for field in ['fbid_v2', 'instagram_pk', 'id']:
            user_data.pop(field, None)
            
        if not user_data:
            not_found = {"error": "No user data found or account private/deleted."}
            return Response(json.dumps(not_found, ensure_ascii=False, indent=4), status=404, content_type='application/json; charset=utf-8')

        # N/A aur 0 defaults add kiye gaye hain taaki "undefined" na aaye
        api_response = {
            "status": "success",
            "result": {
                "🪪 Username": user_data.get('username', 'N/A'),
                "🧑 Full Name": user_data.get('full_name', 'N/A'), 
                "📝 Bio": user_data.get('biography', 'N/A'),
                "📅 Joined": user_data.get('date_joined', 'N/A'),
                "👥 Followers": user_data.get('follower_count', 0),
                "🤝 Following": user_data.get('following_count', 0),
                "📷 Posts": user_data.get('media_count', 0),
                "🔒 Private": "Yes" if user_data.get('is_private') else "No",
                "✅ Verified": "Yes" if user_data.get('is_verified') else "No",
                "🖼️ Profile Picture": user_data.get('profile_pic_url', 'N/A')
            },
            "🛒 Buy Premium API From": "@Aditya_dark0",
            "📢 Powered By": {
                "👑 Dev": "@Aditya_dark0",
                "🛠️ Support": "@Aditya_Elite",
                "📢 Channel": "https://t.me/AdityaXosint"
            }
        }
        
        # Native Response object ka use kiya hai taaki Emoji aur format perfect rahe
        return Response(
            json.dumps(api_response, ensure_ascii=False, indent=4),
            status=200,
            content_type='application/json; charset=utf-8'
        )

    except Exception as e:
        error_resp = {"error": "System Error", "details": str(e)}
        return Response(json.dumps(error_resp, ensure_ascii=False, indent=4), status=500, content_type='application/json; charset=utf-8')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)