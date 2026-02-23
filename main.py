import serial
import serial.tools.list_ports
import requests
import json
import time

API_URL = "https://smart-ev-monitor.onrender.com/api/data"
BAUD_RATE = 9600

def find_arduino_port():
    ports = list(serial.tools.list_ports.comports())
    for p in ports:
        if "Arduino" in p.description or "CH340" in p.description or "USB Serial" in p.description:
            print(f"✅ Found device: {p.description} on {p.device}")
            return p.device
    
    if ports:
        print(f"⚠️ No explicit Arduino found. Defaulting to first available: {ports[0].device}")
        return ports[0].device
    
    return None

def start_bridge():
    port = find_arduino_port()
    
    if not port:
        print("❌ No serial ports detected. Please connect your Arduino.")
        return

    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=1)
        time.sleep(2) 

        while True:
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                
                if line and line.startswith('{'):
                    try:
                        arduino_data = json.loads(line)
                        
                        payload = {
                            "temperature1": arduino_data.get("temp1"),
                            "voltage1": arduino_data.get("voltage"),
                            "current1": arduino_data.get("current1"),
                            "temperature2": arduino_data.get("temp2"),
                            "voltage2": arduino_data.get("voltage"),
                            "current2": arduino_data.get("current2"),
                            
                        }
                        
                        response = requests.post(API_URL, json=payload)
                        
                        if response.status_code == 200:
                            print(f"🚀 Data Sent: {payload}")
                        else:
                            print(f"❌ API Error {response.status_code}")
                            
                    except json.JSONDecodeError:
                        continue
                    except Exception as e:
                        print(f"❌ Post Error: {e}")

    except serial.SerialException as e:
        print(f"❌ Connection lost: {e}")
    except KeyboardInterrupt:
        print("\nStopping Bridge...")
    finally:
        if 'ser' in locals():
            ser.close()

if __name__ == "__main__":
    start_bridge()