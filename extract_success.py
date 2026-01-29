import json


SENSORS_FILE = "wdw_sensors.json"
PROXIES_FILE = "proxy_residential_sticky_north_america.json"
SUCCESS_LOGS_FILE = "success_logs.json"
TOKENS_FILE = "tokens.json"
PARKS_FILE = "parks.json"
OUTPUT_FILE = "success_group.json"



def load_json(filename):
    
    try:
        with open(filename, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        print(f"Failed to load {filename}: {exc}")
        return []



def build_token_index(tokens):
    
    index = {}
    for token in tokens:
        xuser_full = token.get("xUser", "")
        
        if len(xuser_full) >= 9:
            short = xuser_full[1:9]
            index[short] = token
    return index


def build_proxy_index(proxies):
    
    index = {}
    for p in proxies:
        proxy_str = p.get("proxy", "")
        if len(proxy_str) >= 5:
            key = proxy_str[-5:]
            index[key] = p
    return index


def build_sensor_index(sensors):
    
    index = {}
    for sensor in sensors:
        if len(sensor) >= 12:
            key = sensor[4:12]
            index[key] = sensor
    return index


def build_park_index(parks):
    
    return {park.get("parkId"): park for park in parks}



def build_success_record(log, token_index, proxy_index, sensor_index, park_index):

    
    token = token_index.get(log.get("xUser"))
    access_token = token.get("access_token") if token else None
    xuser_full = token.get("xUser") if token else None

    
    proxy = proxy_index.get(log.get("proxies"))
    proxy_str = proxy.get("proxy") if proxy else None
    time_zone = proxy.get("time_zone") if proxy else None

    
    sensor = sensor_index.get(log.get("sensorItem"))
    sensor_data = sensor if sensor else None

    
    park = park_index.get(log.get("parkId"))
    park_id = park.get("parkId") if park else None

    facility_id = None
    if park:
        facility_ids = park.get("facilityIds", [])
        if log.get("facilityId") in facility_ids:
            facility_id = log.get("facilityId")

    return {
        "access_token": access_token,
        "xUser": xuser_full,
        "time_zone": time_zone,
        "proxy": proxy_str,
        "sensorData": sensor_data,
        "parkId": park_id,
        "facilityId": facility_id,
    }

def main():
    
    tokens = load_json(TOKENS_FILE)
    parks = load_json(PARKS_FILE)
    sensors = load_json(SENSORS_FILE)
    proxies = load_json(PROXIES_FILE)
    success_logs = load_json(SUCCESS_LOGS_FILE)

    
    token_index = build_token_index(tokens)
    proxy_index = build_proxy_index(proxies)
    sensor_index = build_sensor_index(sensors)
    park_index = build_park_index(parks)

    
    success_group = []

    for log in success_logs:
        record = build_success_record(
            log,
            token_index=token_index,
            proxy_index=proxy_index,
            sensor_index=sensor_index,
            park_index=park_index,
        )
        success_group.append(record)

    
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(success_group, f, indent=4)

    print(f"Saved {len(success_group)} records to {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
