import urllib.request

#URL of Nysse GTFS-RT vehicle positions
URL='http://data.itsfactory.fi/journeys/api/1/gtfs-rt/vehicle-positions'

# Custom User-Agent since otherwise 'HTTP Error 403: Forbidden'
request = urllib.request.Request(URL, headers={'User-Agent': 'nysse-aws-pipeline/0.1'})

# Get Data from URL, timeout if no response in 10 seconds
with urllib.request.urlopen(request, timeout=10) as response:
    busdata = response.read()
print(busdata)
print("length of busdata:", len(busdata))