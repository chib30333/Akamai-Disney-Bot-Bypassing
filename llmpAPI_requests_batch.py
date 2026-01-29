

import requests
import datetime
from pytz import timezone
import json
from time import sleep
import random
import pymysql as MySQLdb
import argparse
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed

def GetAllSensorDataset():
    try:
        with open("wdw_sensors.json", "r", encoding="utf-8") as f:
            all_sensor_dataset = json.load(f)
        if all_sensor_dataset:
            return all_sensor_dataset
    except Exception as exc:
        print(f"Failed to get proxy data: {exc}")

def GetSensorData(nth=None, sensor_dataset=None):
    
    if nth is not None:
        print(f"Sensor nth: {nth % len(sensor_dataset)}")
        return sensor_dataset[nth % len(sensor_dataset)]
    else:
        return random.choice(sensor_dataset)
        
def GetAllProxies():
    try:
        with open("proxy_residential_sticky_north_america.json", "r", encoding="utf-8") as f:
            all_proxies = json.load(f)
        if all_proxies:
            return all_proxies
    except Exception as exc:
        print(f"Failed to get proxy data: {exc}")

def GetProxy(nth=None, proxy_list=None):

    if nth is not None:
        print(f"Proxy nth: {nth % len(proxy_list)}")
        proxy_choice = proxy_list[nth % len(proxy_list)]
    else:
        proxy_choice = random.choice(proxy_list)
        
    proxy = proxy_choice.get("proxy")
    
    return {
        "proxy": {
        "http": f"http://{proxy}",
        "https": f"http://{proxy}",
        },
        "time_zone": proxy_choice.get("time_zone")
    }

def GetToken(nth=None):

    try:
        with open("tokens.json", "r", encoding="utf-8") as f:
            token_list = json.load(f)
        if token_list:
            if nth is not None:
                print(f"Token nth: {nth % len(token_list)}")
                return token_list[nth % len(token_list)]
            else:
                return random.choice(token_list)
    except Exception as exc:
        print(f"Failed to get token data: {exc}")
        
        
def GetPark(nth=None):

    try:
        with open("parks.json", "r", encoding="utf-8") as f:
            park_list = json.load(f)
        if park_list:
            if nth is not None:
                print(f"Park nth: {nth % len(park_list)}")
                return park_list[nth % len(park_list)]
            else:
                return random.choice(park_list)
    except Exception as exc:
        print(f"Failed to get park data: {exc}")


def GetFacilityId(facilityIds):
    
    return random.choice(facilityIds)
        

def CorrID():

    return str(uuid.uuid4()).upper()

def ElgibleGuests(authCode, xUser, proxies, facilityId, dateIn, parkId, sensorItem, bNull = True):
    if bNull:
        params = '{"facilityId":' + "null" + ',"date":"' + dateIn + '","parkId":"' + parkId + '"}'
    else:
        params = '{"facilityId": "' + facilityId + '","date":"' + dateIn + '","parkId":"' + parkId + '"}'
    
    url = "https://disneyworld.disney.go.com/ea-vas/planning/api/v1/experiences/guest/guests"
    
    headers = {

        "Host": "disneyworld.disney.go.com",          
        "User-Agent": "WDW/20251202.1 CFNetwork/3826.600.41 Darwin/24.6.0",
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br",
        "Accept-Language": "en-US,en;q=0.9",
        "Cache-Control": "no-store",
        "Content-Type": "application/json",
        "Connection": "keep-alive",
        
        "X-App-Id": "WDW-MDX-IOS-8.16.1",             
        "X-Disney-Internal-MobileOrder-App-Version": "8.16.1",
        "X-Client-Id": "EA_IOS_UI",
        "X-Locale": "en_US",
        "X-Timezone": proxies.get("time_zone"),
        
        "Authorization": authCode,           
        "X-User-Id": xUser,
        
        "X-acf-sensor-data": sensorItem,          
        
        "X-Correlation-ID": CorrID(),              
        "X-Conversation-Id": CorrID(),
        
        "VNSession-Id": CorrID()
    }

    statusCode = None
    try:
        data = requests.post(url, data = params, headers=headers, timeout = 5, proxies = proxies.get("proxy"))
        statusCode = data.status_code
        
        line = f"{statusCode} -> xUser: {xUser[1:9]}, facilityId: {facilityId}, parkId: {parkId}, sensorItem: {sensorItem[4:12]}, proxies: {proxies.get('proxy').get('http')[-5:]}"
        print(line)
        with open("llmp_logs.txt", "a", encoding="utf-8") as f:
            f.write(f"{line}\n")
        
        return (data.json(), statusCode)
    except Exception as exc:
        
        return (None, statusCode)

def SingleRequest(idx, dateIn, proxy_list, sensor_dataset):
    
    sensorItem = GetSensorData(sensor_dataset=sensor_dataset)
    proxies = GetProxy(proxy_list=proxy_list)
    token = GetToken()
    park = GetPark()

    if not all([sensorItem, proxies, token, park]):
        return idx, None, False, "Missing data"

    access_token = token.get("access_token")
    xUser = token.get("xUser")
    parkId = park.get("parkId")
    facilityIds = park.get("facilityIds", [])
    facilityId = GetFacilityId(facilityIds) if facilityIds else None

    if not all([access_token, xUser, parkId, facilityId]):
        return idx, None, False, "Incomplete token or park info"

    authCode = f"BEARER {access_token}"

    guestData, statusCode = ElgibleGuests(
        authCode,
        xUser,
        proxies,
        facilityId,
        dateIn,
        parkId,
        sensorItem,
        bNull = False,
    )

    return idx, statusCode, bool(guestData), None


def RunBatchRequestsConcurrent(batch_min, batch_max):
    proxy_list = GetAllProxies()
    sensor_dataset = GetAllSensorDataset()
    
    while True:
        batch_size = random.randint(batch_min, batch_max)
        dateIn = "2025-12-03"
        print(f"Running {batch_size} requests...")
        with open("llmp_logs.txt", "a", encoding="utf-8") as f:
            f.write(f"Running {batch_size} requests...\n")

        status_codes = []

        with ThreadPoolExecutor(batch_size) as executor:
            future_map = {
                executor.submit(SingleRequest, idx, dateIn, proxy_list, sensor_dataset): idx for idx in range(batch_size)
            }

            for future in as_completed(future_map):
                try:
                    idx, status_code, success, err = future.result()
                    if status_code is not None:
                        status_codes.append(status_code)
                except Exception as exc:
                    print(f"Request {future_map[future]} raised exception: {exc}")

        total = len(status_codes)
        count_403 = sum(1 for code in status_codes if code == 403)
        if total:
            pct_403 = (count_403 / total) * 100
            print(f"Batch complete: {total} responses, 403 count {count_403} ({pct_403:.2f}%)")
            
            print(f"Sleeping for {batch_size * 10} seconds...")
            sleep(random.randint(3, 5))
        else:
            print("Batch complete with no responses recorded.")

if __name__ == "__main__":

    RunBatchRequestsConcurrent(6, 12)
