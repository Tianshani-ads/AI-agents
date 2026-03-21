import requests
from urllib.parse import urlparse

def extract_username(url):
    return urlparse(url).path.strip('/').split('/')[0]

def scrape_ig_with_proxy(page_url):
    username = extract_username(page_url)
    api_url = f"https://www.instagram.com/api/v1/users/web_profile_info/?username={username}"
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
        "accept": "*/*",
        "x-ig-app-id": "936619743392459", 
    }
    
    # 1. Define your proxy details here
    # Format: http://USERNAME:PASSWORD@PROXY_IP:PORT
    proxy_url = "http://your_proxy_user:your_proxy_pass@us.proxyprovider.com:8000"
    
    proxies = {
        "http": proxy_url,
        "https": proxy_url
    }

    try:
        # 2. Pass the proxies dictionary to the request
        # We also add a timeout so it doesn't hang forever if the proxy is slow
        response = requests.get(
            api_url, 
            headers=headers, 
            proxies=proxies, 
            timeout=10 
        )
        
        if response.status_code == 429:
            return {"error": "Proxy IP is also blocked. The proxy provider needs to rotate to a new IP."}
        elif response.status_code != 200:
            return {"error": f"HTTP Status: {response.status_code}"}
            
        data = response.json()
        user_data = data.get("data", {}).get("user", {})
        
        if not user_data:
            return {"error": "User not found."}
            
        return {
            "username": user_data.get("username"),
            "followers": user_data.get("edge_followed_by", {}).get("count"),
            "success": True
        }

    except requests.exceptions.ProxyError:
        return {"error": "Failed to connect to the proxy."}
    except requests.exceptions.Timeout:
        return {"error": "The proxy connection timed out."}

# --- Testing ---
if __name__ == "__main__":
    target_url = "https://www.instagram.com/natgeo/"
    print("Attempting to scrape via proxy...")
    result = scrape_ig_with_proxy(target_url)
    print(result)