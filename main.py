import db
import tile38
import asyncio
from datetime import datetime, timedelta
import telegram

report_time = datetime.now()
yesterday = report_time - timedelta(days = 1)

def write_out_park_events(park_events):
    result = ""
    total = 0
    for index, park_event in enumerate(park_events, 1):
        system_id = park_event["system_id"]
        number_of_open_park_events = park_event["number_of_park_events"]
        total += park_event["number_of_park_events"]
        result += "{}. {} - {}\n".format(index, system_id, number_of_open_park_events)
    return result, total

def write_out_rentals(rentals):
    result = ""
    total = 0
    for index, park_event in enumerate(rentals, 1):
        system_id = park_event["system_id"]
        number_of_open_park_events = park_event["number_of_trips"]
        total += park_event["number_of_trips"]
        result += "{}. {} - {}\n".format(index, system_id, number_of_open_park_events)
    return result, total

def write_out_stats_tile38(counts):
    data = {k: v for k, v in sorted(counts.items(), key=lambda item: item[1], reverse=True)}
    result = ""
    index = 1
    for operator_id, number_of_vehicles in data.items():
        result += "{}. {} - {}\n".format(index, operator_id, number_of_vehicles)
        index += 1
    return result

def count_vehicles_per_operator_tile38(vehicle_ids):
    result = {}
    total = 0
    for vehicle_id in vehicle_ids:
        operator_id = vehicle_id.split(":")[0]
        if operator_id not in result:
            result[operator_id] = 0
        result[operator_id] += 1
        total += 1
    return result, total

def get_missing_feeds_from_import(tile38_result, feeds_that_should_be_active):
    missing_feeds = [] 
    for row in feeds_that_should_be_active:
        system_id = row["system_id"]
        if system_id not in tile38_result:
            missing_feeds.append(system_id) 
    return missing_feeds
        

number_of_open_park_events = db.get_park_events()
tile38_result = asyncio.run(tile38.get_vehicles())
counts, total_vehicles_tile38 = count_vehicles_per_operator_tile38(vehicle_ids=tile38_result)
number_of_finished_trips = db.get_trips(yesterday)
active_feeds = db.get_feeds_that_should_be_active()
missing_data = get_missing_feeds_from_import(counts, active_feeds)

written_out_rentals, total_finished_trips = write_out_rentals(number_of_finished_trips)
written_out_park_events, total_open_park_events = write_out_park_events(park_events=number_of_open_park_events) 

result = ""
result += "* Dagelijkse rapportage {} * \n\n".format(report_time.strftime("%d-%m-%Y %H:%M"))

if len(missing_data) > 0:
    result += "*Let op\\!* geen data van de volgende feeds: " + ", ".join(missing_data) + "\n"

result += "Totaal:\n"
result += "Verhuringen - {}\n".format(total_finished_trips)
result += "Openstaande park_events - {}\n".format(total_open_park_events)
result += "Voertuigen in tile38 - {}\n\n".format(total_vehicles_tile38)

result += "Aantal verhuringen {}:".format(yesterday.strftime("%d-%m-%Y")) + "\n"
result += written_out_rentals + "\n\n"

result += "Openstaande park_events: \n"
result += written_out_park_events + "\n\n"

result += "Aantal voertuigen in openbare ruimte tile38: \n"
result += write_out_stats_tile38(counts) + "\n\n"

telegram.send_telegram_msg(result, -716168993)

print(result)
