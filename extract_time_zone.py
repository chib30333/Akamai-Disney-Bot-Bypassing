import json
import requests

geo_ip_json_url = "https://maxmind.destinilocators.com/geoipjson.php"
time_zones = []

def GetAllProxies():

    try:
        with open("proxy_residential_sticky_north_america.json", "r", encoding="utf-8") as f:
            proxy_list = json.load(f)
        if proxy_list:
            return proxy_list
    except Exception as exc:
        print(f"Failed to get proxy data: {exc}")
        
        
if __name__ == "__main__":
    
    all_proxies = GetAllProxies()
    for proxy in all_proxies:
        proxies = {
                "http": f"http://{proxy}",
                "https": f"http://{proxy}",
            }
        response = requests.post(geo_ip_json_url, proxies = proxies)
        time_zone = response.json()["location"]["time_zone"]
        time_zones.append(time_zone)
        
    print("time_zones: ", time_zones)