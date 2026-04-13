#!/usr/bin/env python3
"""
Fetches and parses an XML event log from a URL.
Expects a <top> root element containing <event> child elements.
"""
 
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from time import sleep
 
@dataclass
class Event:
    event_id: int
    desc_id: int
    occurred: datetime
    ip_address: str
    description: str
    type: int
    event_class: int
 
    def __str__(self):
        return (
            f"Event id: {self.event_id:>4} Occurred: {self.occurred}  "
            f"IP: {self.ip_address:<15}  "
            f"Type: {self.type}  Class: {self.event_class}\n"
            f"        {self.description}"
        )
 
 
def fetch_xml(url: str) -> str:
    """Fetch raw XML content from a URL."""
    with urllib.request.urlopen(url, timeout=10) as response:
        return response.read().decode("utf-8")
 
 
def parse_events(xml_content: str) -> tuple[dict, list[Event], int, int]:
    """
    Parse the XML string and return:
      - metadata:      attributes from the <top> element (e.g. version, mysql)
      - events:        list of Event dataclass instances, sorted by event_id
      - max_event_id:  the highest eventid value found
    """
    root = ET.fromstring(xml_content)
 
    metadata = dict(root.attrib)
 
    events = []

    mevnode = root.find("maxeventid")
    mevent_txt = mevnode.get("maxeventid")

    for elem in root.findall("event"):
        occurred_str = elem.attrib.get("occurred", "")
        # Strip trailing ".0" if present, then parse
        occurred_str = occurred_str.rstrip("0").rstrip(".")
        try:
            occurred = datetime.strptime(occurred_str, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            occurred = None
 
        event = Event(
            event_id=int(elem.attrib.get("eventid", 0)),
            desc_id=int(elem.attrib.get("descid", 0)),
            occurred=occurred,
            ip_address=elem.attrib.get("ipaddress", ""),
            description=elem.attrib.get("description", ""),
            type=int(elem.attrib.get("type", 0)),
            event_class=int(elem.attrib.get("class", 0)),
        )
        events.append(event)
 
    events.sort(key=lambda e: e.event_id)
 
    max_event_id = events[-1].event_id if events else 0
    mevent = int(mevent_txt)
 
    return metadata, events, max_event_id, mevent
 
 
def main():
    ip = '10.2.0.116'

    # first find the current max eventid
    # use count=0 since not interested in any events yet

    url = f"http://{ip}:8765/iv2/event?count=0"

    try:
        xml_content = fetch_xml(url)
    except Exception as e:
        print(f"Failed to fetch URL: {e}")
        return
    metadata, events, max_event_id, mevent = parse_events(xml_content)

    # now repeatedly chckif any new events and report them
    # in this example we just print the event
    # in a more refined example we would filter the events for significance and 
    # generate a SMS report or similar if something needed attention

    eventid = mevent
    while True:
        url = f"http://{ip}:8765/iv2/event?count=1000&eventid={eventid}"
    
        try:
            xml_content = fetch_xml(url)
        except Exception as e:
            print(f"Failed to fetch URL: {e}")
            return
    
        metadata, events, max_event_id, mevent = parse_events(xml_content)

        for event in events:
            print(event)
            print()
    
        if len(events) == 0:
            sleep(30)
        else:
            eventid = max_event_id
 
 
if __name__ == "__main__":
    main()
 
