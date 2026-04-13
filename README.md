# event_reader.py - Event Sync API for Intravue

This is an example program demonstrating how to use the 'intravue event log sync' facility for other purposes

It relies on the mature '/iv2/event' API developed back in 2005 as part of the then current 'Supervisor' capability

The API is as follows

## Request

GET http://{IP}:8765/iv2/event?count={count}&eventid={eventid}

- IP = IP address of Intravue being queried
- count = number of events to report
- eventid = highest eventid that is already known to the client

## Response

```
<top {attributes}>
<maxeventid maxeventid={max eventid known to Intravue}/>
<event
  eventid={eventid}
  descid={descid}
  occurred={timestamp}
  ipaddress={ipaddress
  description={description}
  type={type}
  class={class}
/>
... (any more event response records)
</top>
```

where

- maxeventid = the highest eventid number known to Intravue right now

and for each event record if any:

- eventid = event number in sequence
- descid = internal numeric identifier for discovered device as known to Intravue
- occurred = time event was generated
- ipaddress = IP address reported in event
- decription = event report as logged in database
- type, class = internal classification numbers used to group events of similar cause and relationship

## example

```
<top version="0.4" mysql="mysql">
<maxeventid maxeventid="9018023"/>
<event eventid="9018016" descid="4251" occurred="2026-04-13 18:47:31.0" ipaddress="10.0.0.219" description="Device 10.0.0.219 reconnected" type="2" class="103"/>
<event eventid="9018017" descid="4431" occurred="2026-04-13 18:47:45.0" ipaddress="10.0.0.161" description="Device 10.0.0.161 disconnected" type="2" class="103"/>
<event eventid="9018018" descid="4810" occurred="2026-04-13 18:48:26.0" ipaddress="10.0.0.118" description="Device 10.0.0.118 disconnected" type="2" class="103"/>
<event eventid="9018019" descid="4810" occurred="2026-04-13 18:48:39.0" ipaddress="10.0.0.118" description="Device 10.0.0.118 reconnected" type="2" class="103"/>
<event eventid="9018020" descid="4810" occurred="2026-04-13 18:49:27.0" ipaddress="10.0.0.118" description="Device 10.0.0.118 disconnected" type="2" class="103"/>
<event eventid="9018021" descid="4810" occurred="2026-04-13 18:49:41.0" ipaddress="10.0.0.118" description="Device 10.0.0.118 reconnected" type="2" class="103"/>
<event eventid="9018022" descid="4251" occurred="2026-04-13 18:50:02.0" ipaddress="10.0.0.219" description="Device 10.0.0.219 disconnected" type="2" class="103"/>
<event eventid="9018023" descid="4251" occurred="2026-04-13 18:50:07.0" ipaddress="10.0.0.219" description="Device 10.0.0.219 reconnected" type="2" class="103"/>
</top>
```

## Usage

The normal way to monitor the events in order to generate some sort of notification or alert would be as follows:

- perform the query with count = 0 so as to determine the current value of maxeventid
- perform the query again with a valid count (eg 1000) and eventid={maxeventid} in order to check if there have been any new records
- repeat the query with eventid set to the larget (actually the last in the report) eventid value
- repeat until the returned number of events is zero
- delay repeating the request for a reasonable poll interval (eg 30 seconds)

Now with the data received (see associated program event_reader.py as an example) 

- Parse into individual events

For each such event:

- match the descid or ipaddress value with a list of 'important' devices to monitor
- match the event description for example 'disconnected' or 'reconnected'
- if an important device and a noteworthy event, queue up an appropriate notification (email, SMS, etc)

Note that you can also use the facility for its original purpose, which was to generate a remote 'mirror' of the event log. 

In that case, start the process with eventid=0 and keep repeating using the highest (last) eventid returned
and as a result the list of events will match the full event log as reported by the Intravue
