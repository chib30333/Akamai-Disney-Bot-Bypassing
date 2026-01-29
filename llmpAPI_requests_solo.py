

import requests
import datetime
from pytz import timezone
import json
from time import sleep
import random
import pymysql as MySQLdb
import argparse
import uuid

def GetAllSuccessGroup():

    try:
        with open("success_group.json", "r", encoding="utf-8") as f:
            all_success_group = json.load(f)
        if all_success_group:
            return all_success_group
    except Exception as exc:
        print(f"Failed to get proxy data: {exc}")

def GetProxy(proxy):

    proxies = {
        "http": f"http://{proxy}",
        "https": f"http://{proxy}"
    }

    return proxies

def CorrID():

    return str(uuid.uuid4()).upper()

def ElgibleGuests(authCode, xUser, proxies, facilityId, dateIn, parkId, sensorItem, time_zone, bNull = True):
    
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
        "X-Timezone": time_zone,
        
        "Authorization": authCode,              
        "X-User-Id": xUser,
        
        "X-acf-sensor-data": sensorItem,           
        
        "X-Correlation-ID": CorrID(),              
        "X-Conversation-Id": CorrID(),
        
        "VNSession-Id": CorrID()
    }
    
    statusCode = None
    try:
        data = requests.post(url, data = params, headers=headers, timeout = 5, proxies = proxies)
        statusCode = data.status_code
        
        line = f"{statusCode} -> xUser: {xUser[1:9]}, facilityId: {facilityId}, parkId: {parkId}, sensorItem: {sensorItem[4:12]}, proxies: {proxies.get('http')[-5:]}"
        print(line)
        with open("llmp_logs.txt", "a", encoding="utf-8") as f:
            f.write(f"{line}\n")
        
        return (data.json(), statusCode)
    except Exception as exc:
        return (None, statusCode)


if __name__ == "__main__":

    success_group = GetAllSuccessGroup()
    
    for success_item in success_group:
        
        sensorItem = success_item.get("sensorData")
        proxies = GetProxy(success_item.get("proxy"))

        authCode = f"BEARER {success_item.get('access_token')}"
        xUser = success_item.get("xUser")
        facilityId = success_item.get("facilityId")
        dateIn = "2025-12-03"
        parkId = success_item.get("parkId")
        time_zone = success_item.get("time_zone")

        ElgibleGuests(authCode, xUser, proxies, facilityId, dateIn, parkId, sensorItem, time_zone, bNull = False)
        
        sleep(random.randint(2, 5))