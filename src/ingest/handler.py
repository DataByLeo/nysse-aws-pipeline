import urllib.request #Needed to fetch data from URL
from google.transit import gtfs_realtime_pb2 #Needed to parse GTFS-RT data from Protobuf format

#URL of Nysse GTFS-RT vehicle positions
#URL='http://data.itsfactory.fi/journeys/api/1/gtfs-rt/vehicle-positions'
URL='http://data.itsfactory.fi/journeys/api/1/gtfs-rt/vehicle-positions'


# Custom User-Agent since otherwise 'HTTP Error 403: Forbidden'
request = urllib.request.Request(URL, headers={'User-Agent': 'nysse-aws-pipeline/0.1'})

# Get Data from URL, timeout if no response in 10 seconds
try:
    with urllib.request.urlopen(request, timeout=10) as response:
        busdata = response.read()
except urllib.error.URLError as e:
    print("Error fetching data from URL:", URL)
    print("Error details:", e)
    busdata = None


if busdata:
    #print(busdata)
    #print("length of busdata:", len(busdata))
    # Decode the GTFS-RT Protobuf data into a FeedMessage object
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(busdata)

    print("Amount of buses:", len(feed.entity))
    if feed.entity:
        print("first Bus position:", feed.entity[0].vehicle.position)
        print("first Bus vehicle ID:", feed.entity[0].vehicle.vehicle)
        print("first Bus trip:", feed.entity[0].vehicle.trip)