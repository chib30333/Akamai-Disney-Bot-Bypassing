import json
import requests

def GetProxy():

    try:
        with open("proxy_residential_sticky_north_america.json", "r", encoding="utf-8") as f:
            proxy_list = json.load(f)
        if proxy_list:
            return proxy_list
    except Exception as exc:
        print(f"Failed to get proxy data: {exc}")
        
        
def test_proxy(proxy_list):
    try:
        for proxy in proxy_list:
            proxies = {
                "http": f"http://{proxy}",
                "https": f"http://{proxy}",
            }
            response = requests.get("https://api.ipify.org?format=json", proxies=proxies)
            
            print("response: ", response.json())
    except Exception as exc:
        print(f"Failed to test proxy data: {exc}")
        
        
if __name__ == "__main__":
    proxy_list = GetProxy()
    test_proxy(proxy_list)
    
    